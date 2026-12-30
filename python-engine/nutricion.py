"""Nutricion: metas del dia y ajuste ADAPTATIVO de calorias.

Lo que pide la evidencia, sin pedirle al usuario que pese su comida:

- Proteina: el rango de su enfoque (enfoques.py, g/kg de peso corporal). El
  punto donde la ganancia de masa magra casi deja de crecer es ~1.6 g/kg
  (Morton et al. 2018); en deficit conviene mas, 2.3-3.1 g/kg (ISSN, Jager et
  al. 2017). La app registra la proteina por porciones y la compara con la meta.
- Calorias: un punto de partida con los macros del enfoque y despues se ajusta
  con la TENDENCIA DEL PESO, como hacen las apps "adaptativas" (MacroFactor):
  si la bascula no se mueve al ritmo del objetivo, se sugiere +/- kcal.
  Un deficit > ~500 kcal/dia frena la ganancia de masa magra (Murphy & Koehler
  2022) y un superavit grande solo suma grasa (Helms et al. 2023: 5 % ~ 15 % en
  musculo); por eso el ajuste es chico (100-300 kcal) y se reevalua cada 2
  semanas, que es lo que tarda en verse en la tendencia.

La meta se sube a la API de nutricion (planificar.nutri_api_config: la app de
nutricion, o GymTracker si no hay otra) con guardar_meta_nutricion.php para que la app la
muestre; la proteina registrada se baja a nutricion.csv para el dashboard.
"""
from __future__ import annotations

import pathlib
from datetime import date, timedelta

import pandas as pd

import cuidados
from enfoques import ENFOQUES

AQUI = pathlib.Path(__file__).resolve().parent
CSV_NUTRICION = "nutricion.csv"     # copia local para el dashboard (la escribe exportar_local)
KCAL_POR_KG = 7700                  # energia aproximada de 1 kg de tejido corporal
AJUSTE_MAX = 300                    # kcal/dia por ajuste: cambios chicos, reevaluables
DIAS_REEVALUAR = 14                 # tras aplicar un ajuste, esperar a que se vea en el peso
ALFA_PESO_EWMA = 0.25               # suavizado exponencial de peso (filtra retencion de agua/sodio de 1-2 dias)
KCAL_DIA_COMPLETO_MIN = 1000        # umbral para considerar que ese dia se anotaron comidas completas y no 1 snack
COMIDAS_DIA_COMPLETO = 3            # ...y con al menos 3 comidas: anotar solo 2 parece que comes de menos
DIAS_TDEE_MIN = 5                   # dias completos minimos en 14 dias para estimar TDEE real con confianza
DESVIO_ADHERENCIA_KCAL = 300        # diferencia ingesta real vs meta a partir de la cual el freno es adherencia

# Espejo exacto de PORCIONES en app/src/app/nutricion.ts (kcal aproximadas por porcion)
KCAL_PORCIONES: dict[str, int] = {
    "huevo": 72, "frijol": 225, "lentejas": 230, "soya": 85, "atun": 130, "sardina": 190,
    "pollo": 165, "res": 250, "pescado": 130, "leche": 150, "yogur_griego": 150, "queso": 150,
    "tortilla": 160, "avena": 150, "cacahuate": 170, "scoop": 120, "otro": 50,
    "f_pastor": 560, "f_asada": 540, "f_canasta": 620, "f_quesadilla": 600, "f_torta": 750,
    "f_corrida": 900, "f_pozole": 550, "f_enchiladas": 650, "f_chilaquiles": 700, "f_tamal": 300,
    "f_rostizado": 550, "f_hamburguesa": 550, "f_pizza": 560, "f_sushi": 650, "f_burrito": 700,
    "f_gorditas": 650, "f_caldo": 400, "f_coctel": 250, "f_esquite": 350, "f_licuado": 350,
}
_PREFIJOS_COMIDA = {"de": "desayuno", "co": "comida", "cl": "colacion", "ce": "cena"}


def kcal_de_porciones(porciones: dict | None) -> tuple[int, int]:
    """(kcal_anotadas, comidas_distintas) a partir del JSON `porciones` de Nutri."""
    if not isinstance(porciones, dict) or not porciones:
        return 0, 0
    kcal = 0.0
    tiempos: set[str] = set()
    for clave, valor in porciones.items():
        try:
            n = float(valor or 0)
        except (TypeError, ValueError):
            continue
        if n <= 0:
            continue
        k = str(clave)
        if k.startswith("menu_"):
            t = k[5:]
            tiempos.add(t)
            try:
                kcal += float(porciones.get(f"mk_{t}") or 0)
            except (TypeError, ValueError):
                pass
        elif len(k) > 3 and k[:2] in _PREFIJOS_COMIDA and k[2] == "_":
            pid = k[3:]
            if pid in KCAL_PORCIONES:
                tiempos.add(_PREFIJOS_COMIDA[k[:2]])
                kcal += KCAL_PORCIONES[pid] * n
        elif k in KCAL_PORCIONES:
            kcal += KCAL_PORCIONES[k] * n
    return int(round(kcal)), len(tiempos)


def _enfoque(cfg: dict):
    return ENFOQUES.get(cfg.get("enfoque"), ENFOQUES["recomposicion"])


def _peso(cfg: dict) -> float:
    try:
        p = float(cfg.get("peso_corporal") or 75)
    except (TypeError, ValueError):
        p = 75.0
    return p if 30 <= p <= 250 else 75.0


def peso_proteina(cfg: dict) -> float:
    """El peso con el que se cuenta la proteina: el tuyo, o el ajustado si el perfil trae
    estatura, edad y sexo y el IMC pasa de 25 (cuidados.py)."""
    return cuidados.peso_referencia(cfg, _peso(cfg))


def kcal_base(cfg: dict) -> int:
    """Punto de partida: los macros del enfoque (punto medio de cada rango) en kcal.
    Con estatura, edad y sexo, tu gasto estimado (cuidados.py)."""
    enf, peso = _enfoque(cfg), _peso(cfg)
    if cuidados.persona(cfg):
        return cuidados.kcal_meta(cfg, peso)
    medio = lambda r: (r[0] + r[1]) / 2  # noqa: E731
    return int(round((medio(enf.prot_g_kg) * 4 + medio(enf.carb_g_kg) * 4
                      + medio(enf.grasa_g_kg) * 9) * peso / 10) * 10)


def metas(cfg: dict) -> dict:
    """Rango de proteina (g/dia) y kcal objetivo (base + ajustes aplicados)."""
    enf, peso = _enfoque(cfg), _peso(cfg)
    ajuste = int(cfg.get("kcal_ajuste") or 0)
    p_min, p_max = cuidados.PROT_G_KG if cuidados.de(cfg) else enf.prot_g_kg
    kcal = kcal_base(cfg) + ajuste
    if cuidados.persona(cfg):
        kcal = max(kcal, cuidados.kcal_piso(cfg, peso))
    return {
        "proteina_min": int(round(p_min * peso_proteina(cfg))),
        "proteina_max": int(round(p_max * peso_proteina(cfg))),
        "kcal": kcal,
        "kcal_base": kcal_base(cfg),
        "kcal_ajuste": ajuste,
        "peso": round(peso, 1),
        "enfoque": enf.clave,
    }


# ── calorias por tipo de dia ─────────────────────────────────────────────────
# Mismo total SEMANAL (es lo que decide si subes o bajas), repartido segun lo que
# gasta cada dia. Gasto neto de la actividad = (MET - 1) x kg x horas, con METs
# del Compendium of Physical Activities (Ainsworth 2011; Herrmann 2024):
#   pesas 4.5 (entre "moderado" 3.5 y "vigoroso" 6.0: la sesion incluye
#   descansos), basquetbol "general" 6.5, cardio LISS / caminata rapida 4.0.
# El descanso activo (caminar) ya es parte del gasto de todos los dias.
MET = {"pesas": 4.5, "deporte": 6.5, "cardio": 4.0, "descanso": 1.0}
MET_CARRERA = 7.0              # dias de cardio con carrera / HIIT / cuerda
MIN_CARDIO = 40                 # el LISS del plan dura 35-45 min
TOPE_REPARTO = 0.20             # ningun dia se aleja mas de +/-20 % del promedio
NOMBRE_TIPO = {"pesas": "pesas", "deporte": "deporte", "cardio": "cardio", "descanso": "descanso"}


def tipos_de_dia(cfg: dict) -> dict[int, str]:
    """1..7 -> 'pesas' | 'deporte' | 'cardio' | 'descanso', segun el plan de tu split."""
    from config_usuario import DEFAULT_CONFIG
    from generador import generar_plan
    bloques: dict[int, set[str]] = {d: set() for d in range(1, 8)}
    for f in generar_plan({**DEFAULT_CONFIG, **cfg}):      # cfg parcial (demo, pruebas): defaults
        bloques.setdefault(f.dia, set()).add((f.bloque or "").lower())
    tipos = {}
    for d in range(1, 8):
        b = bloques.get(d, set())
        if any("deporte" in x for x in b):
            tipos[d] = "deporte"
        elif any(x.startswith(("a -", "b -", "c -")) for x in b):
            tipos[d] = "pesas"
        elif any("cardio" in x for x in b):
            tipos[d] = "cardio"
        else:
            tipos[d] = "descanso"
    return tipos


def gasto_actividad(cfg: dict, tipo: str) -> float:
    """kcal NETAS de la actividad del dia (sobre estar en reposo)."""
    if cuidados.de(cfg):          # sesiones suaves: las mismas calorias todos los dias, mas facil de seguir
        return 0.0
    peso = _peso(cfg)
    if tipo == "pesas":
        horas = float(cfg.get("duracion_min") or 75) / 60
    elif tipo == "deporte":
        horas = float((cfg.get("deporte") or {}).get("minutos") or 60) / 60
    elif tipo == "cardio":
        from cardio import minutos_dia
        from config_usuario import cardio_de_carrera
        horas = (minutos_dia(cfg) if cardio_de_carrera(cfg) else MIN_CARDIO) / 60
        # trote/intervalos/cuerda ~7 MET (Compendio de Ainsworth: "jogging, general")
        met_c = MET_CARRERA if cardio_de_carrera(cfg) else MET["cardio"]
        return (met_c - 1) * peso * horas
    else:
        return 0.0
    return (MET[tipo] - 1) * peso * horas


def kcal_por_dia(cfg: dict) -> dict[int, dict]:
    """{dia: {"tipo", "kcal"}}: el promedio de la semana es exactamente tu meta.
    Va por dia del PLAN; si moviste dias en la app, Nutri le da a cada dia las kcal
    de la sesion que le toca (nutricion.ts, menuConHorario)."""
    K = metas(cfg)["kcal"]
    tipos = tipos_de_dia(cfg)
    extra = {d: gasto_actividad(cfg, t) for d, t in tipos.items()}
    media = sum(extra.values()) / 7
    lo, hi = K * (1 - TOPE_REPARTO), K * (1 + TOPE_REPARTO)
    valor = {d: K + extra[d] - media for d in tipos}
    # topar y repartir lo recortado entre los dias que no tocan el tope, hasta
    # que la semana sume exactamente 7 x K sin que ningun dia pase del +/-20 %
    for _ in range(10):
        valor = {d: min(hi, max(lo, v)) for d, v in valor.items()}
        falta = 7 * K - sum(valor.values())
        libres = [d for d, v in valor.items() if (falta > 0 and v < hi) or (falta < 0 and v > lo)]
        if abs(falta) < 1 or not libres:
            break
        for d in libres:
            valor[d] += falta / len(libres)
    return {d: {"tipo": tipos[d], "kcal": int(round(valor[d] / 10) * 10)} for d in tipos}


def resumen_por_tipo(cfg: dict) -> dict[str, int]:
    """{'pesas': 2330, 'deporte': 2610, ...} para mostrar."""
    out: dict[str, int] = {}
    for v in kcal_por_dia(cfg).values():
        out.setdefault(v["tipo"], v["kcal"])
    return out


def serie_peso_ewma(dfp: pd.DataFrame, alfa: float = ALFA_PESO_EWMA) -> pd.DataFrame:
    """Devuelve dfp ordenado con columna `peso_ewma` (media movil exponencial consciente
    de los dias entre pesajes: amortigua picos de 1-2 kg de agua/sodio tras cenas pesadas)."""
    if dfp is None or dfp.empty:
        return pd.DataFrame(columns=["fecha", "peso", "cintura", "peso_ewma"])
    d = _limpiar_peso(dfp)
    if d.empty:
        return d.assign(peso_ewma=pd.Series(dtype=float))
    ewma: list[float] = []
    prev_f = None
    prev_v = 0.0
    for f in d.itertuples():
        val = float(f.peso)
        if prev_f is None:
            cur = val
        else:
            dt = max(1, (f.fecha - prev_f).days)
            a_ef = 1.0 - (1.0 - alfa) ** min(dt, 7)
            cur = a_ef * val + (1.0 - a_ef) * prev_v
        ewma.append(round(cur, 3))
        prev_f, prev_v = f.fecha, cur
    return d.assign(peso_ewma=ewma)


def tendencia_ewma_pct_sem(dfp: pd.DataFrame, hoy: date | None = None, ventana: int = 21) -> float | None:
    """Cambio de peso en %/semana sobre la curva EWMA: resiste picos aislados de fin
    de semana (agua/glucogeno/sodio) mejor que una recta cruda."""
    if dfp is None or dfp.empty:
        return None
    hoy = hoy or date.today()
    s = serie_peso_ewma(dfp)
    s = s[(s["fecha"] >= pd.Timestamp(hoy - timedelta(days=ventana))) & (s["fecha"] <= pd.Timestamp(hoy))]
    if len(s) < 8:
        return None
    x = (s["fecha"] - s["fecha"].min()).dt.days.astype(float)
    if x.max() < 10:
        return None
    import numpy as np
    pendiente = float(np.polyfit(x, s["peso_ewma"].astype(float), 1)[0])
    return pendiente * 7 / float(s["peso_ewma"].mean()) * 100


def tendencia_pct_sem(dfp: pd.DataFrame, hoy: date | None = None, ventana: int = 21) -> float | None:
    """Cambio de peso en %/semana: pendiente de una recta sobre los pesajes de
    las ultimas `ventana` dias. Mas estable que comparar dos medias semanales
    (el agua y la comida mueven la bascula 1-2 kg de un dia a otro)."""
    if dfp is None or dfp.empty:
        return None
    hoy = hoy or date.today()
    d = dfp.dropna(subset=["fecha", "peso"])
    d = d[(d["fecha"] >= pd.Timestamp(hoy - timedelta(days=ventana))) & (d["fecha"] <= pd.Timestamp(hoy))]
    if len(d) < 8:
        return None
    x = (d["fecha"] - d["fecha"].min()).dt.days.astype(float)
    if x.max() < 10:            # menos de ~10 dias de rango: la recta no dice nada
        return None
    import numpy as np
    pendiente = float(np.polyfit(x, d["peso"].astype(float), 1)[0])    # kg/dia
    return pendiente * 7 / float(d["peso"].mean()) * 100


def estimar_tdee(cfg: dict, dfp: pd.DataFrame, dfn: pd.DataFrame | None,
                 hoy: date | None = None, dias: int = 14) -> dict | None:
    """TDEE real hibrido (estilo MacroFactor V3): cruza la ingesta calorica realmente
    registrada en Nutri contra el cambio de peso suavizado por EWMA. Solo cuentan los
    dias YA TERMINADOS con registro completo (3+ comidas y >= 1,000 kcal): hoy va a la
    mitad, y un dia con una sola comida anotada diria que comes de menos.

    Permite distinguir si el peso no se movio por ADAPTACION METABOLICA (comiste tu
    meta y aun asi no bajas -> ajustar meta) o por ADHERENCIA (comiste fuera +450 kcal
    sobre la meta -> mantener la meta sin recortar tu comida de entre semana)."""
    if dfn is None or dfn.empty or "kcal_anotadas" not in dfn:
        return None
    hoy = hoy or date.today()
    t_ewma = tendencia_ewma_pct_sem(dfp, hoy)
    t_pct = t_ewma if t_ewma is not None else tendencia_pct_sem(dfp, hoy)
    if t_pct is None:
        return None
    vent = dfn[(dfn["fecha"] >= pd.Timestamp(hoy - timedelta(days=dias)))
               & (dfn["fecha"] < pd.Timestamp(hoy))].copy()
    vent["kcal_anotadas"] = pd.to_numeric(vent["kcal_anotadas"], errors="coerce").fillna(0)
    completos = vent[vent["kcal_anotadas"] >= KCAL_DIA_COMPLETO_MIN]
    if "comidas_anotadas" in completos:
        completos = completos[pd.to_numeric(completos["comidas_anotadas"], errors="coerce").fillna(0)
                              >= COMIDAS_DIA_COMPLETO]
    if len(completos) < DIAS_TDEE_MIN:
        return None
    ingesta = float(completos["kcal_anotadas"].mean())
    peso_ref = _peso(cfg)
    if dfp is not None and not dfp.empty:
        s_ew = serie_peso_ewma(dfp)
        if not s_ew.empty:
            peso_ref = float(s_ew["peso_ewma"].iloc[-1])
    kg_sem = t_pct / 100.0 * peso_ref
    balance_dia = kg_sem * KCAL_POR_KG / 7.0
    tdee = int(round(max(1100.0, min(5500.0, ingesta - balance_dia)) / 10) * 10)
    meta_k = metas(cfg)["kcal"]
    desvio = int(round(ingesta - meta_k))
    if desvio >= DESVIO_ADHERENCIA_KCAL:
        diag = "adherencia_alta"
    elif desvio <= -DESVIO_ADHERENCIA_KCAL:
        diag = "adherencia_baja"
    else:
        diag = "metabolismo"
    return {
        "tdee": tdee,
        "ingesta_media": int(round(ingesta)),
        "meta_kcal": meta_k,
        "desvio_meta": desvio,
        "dias_completos": int(len(completos)),
        "ventana_dias": dias,
        "diagnostico": diag,
    }


# Pasos del reloj (reloj.pasos_semana): si la bascula se frena y te moviste 15 %+
# menos que las 3 semanas previas, el gasto que bajo es el NEAT (la actividad
# fuera del gym), que en deficit cae sin que te des cuenta (Rosenbaum & Leibel
# 2010; Pontzer 2016). Primero se recuperan los pasos y no se bajan calorias:
# 3-4 mil pasos son ~100-150 kcal, lo mismo que el ajuste minimo.
PASOS_CAIDA_CHECKIN = 0.15


def evaluar(cfg: dict, dfp: pd.DataFrame, cintura_sem: float | None = None,
            hoy: date | None = None, pasos: dict | None = None,
            dfn: pd.DataFrame | None = None) -> dict:
    """Que hacer con las calorias esta semana.

    estado: 'pocos_datos' | 'esperando' | 'en_rango' | 'recomposicion' | 'subir' | 'bajar' | 'pasos' | 'adherencia'
    kcal_delta: ajuste sugerido (kcal/dia), 0 si no hay que cambiar nada.
    pasos: reloj.pasos_semana() ({'semana', 'antes', 'cambio'}) o None sin reloj.
    dfn: registros diarios de Nutri; si hay >= 5 dias completos con kcal_anotadas, calcula TDEE real
    y evita recortar la meta cuando el freno en realidad fue comer por encima de la meta."""
    hoy = hoy or date.today()
    enf = _enfoque(cfg)
    lo, hi = cuidados.TENDENCIA_SEM if cuidados.de(cfg) else enf.tendencia_sem
    base = {"objetivo": (lo, hi), "kcal_delta": 0, "tendencia": None, "tendencia_ewma": None,
            "peso_ewma": None, "tdee": None, "dias_restantes": 0,
            **({"cuidado": True} if cuidados.de(cfg) else {})}
    t = tendencia_pct_sem(dfp, hoy)
    if t is None:
        return {**base, "estado": "pocos_datos"}
    t_ewma = tendencia_ewma_pct_sem(dfp, hoy)
    s_ew = serie_peso_ewma(dfp)
    tdee_info = estimar_tdee(cfg, dfp, dfn, hoy)
    base["tendencia"] = t
    base["tendencia_ewma"] = round(t_ewma, 3) if t_ewma is not None else round(t, 3)
    base["peso_ewma"] = round(float(s_ew["peso_ewma"].iloc[-1]), 2) if not s_ew.empty else None
    base["tdee"] = tdee_info

    fecha_ajuste = cfg.get("kcal_ajuste_fecha")
    if fecha_ajuste:
        try:
            pasados = (hoy - date.fromisoformat(str(fecha_ajuste))).days
        except ValueError:
            pasados = DIAS_REEVALUAR
        if pasados < DIAS_REEVALUAR:
            return {**base, "estado": "esperando", "dias_restantes": DIAS_REEVALUAR - pasados}

    # Si un pico aislado en los ultimos 2 dias disparo la recta cruda pero la EWMA sigue en rango,
    # usamos la tendencia suavizada cuando difieren por mas de 0.25 %/sem.
    t_uso = t_ewma if (t_ewma is not None and abs(t - t_ewma) > 0.25) else t

    # bascula plana + cintura bajando = recomposicion: no tocar nada
    if (cintura_sem is not None and cintura_sem <= -0.2 and abs(t_uso) <= 0.3
            and enf.clave in ("recomposicion", "powerbuilding", "fuerza")):
        return {**base, "estado": "recomposicion"}
    if lo <= t_uso <= hi:
        return {**base, "estado": "en_rango"}

    objetivo = (lo + hi) / 2
    kg_sem = (objetivo - t_uso) / 100 * _peso(cfg)
    delta = kg_sem * KCAL_POR_KG / 7
    delta = max(-AJUSTE_MAX, min(AJUSTE_MAX, round(delta / 50) * 50))
    if abs(delta) < 100:        # menos de 100 kcal no se nota ni se puede medir
        delta = 100 if delta > 0 else -100
    if delta < 0 and cuidados.persona(cfg) and metas(cfg)["kcal"] <= cuidados.kcal_piso(cfg, _peso(cfg)):
        return {**base, "estado": "en_rango"}          # ya esta en su minimo: no se baja mas
    if delta < 0 and pasos and pasos.get("cambio", 0) <= -PASOS_CAIDA_CHECKIN:
        return {**base, "estado": "pasos", "kcal_delta": 0, "pasos": pasos}
    if tdee_info:
        if delta < 0 and tdee_info["diagnostico"] == "adherencia_alta":
            return {**base, "estado": "adherencia", "kcal_delta": 0}
        if delta > 0 and tdee_info["diagnostico"] == "adherencia_baja":
            return {**base, "estado": "adherencia", "kcal_delta": 0}
    return {**base, "estado": "subir" if delta > 0 else "bajar", "kcal_delta": int(delta)}


def adherencia(dfn: pd.DataFrame, meta_min: int, hoy: date | None = None, dias: int = 7) -> dict:
    """Proteina registrada en los ultimos `dias`: promedio de los dias con registro."""
    hoy = hoy or date.today()
    vacio = {"dias_registrados": 0, "promedio": None, "dias_en_meta": 0, "dias": dias, "creatina_dias": 0}
    if dfn is None or dfn.empty:
        return vacio
    semana = dfn[(dfn["fecha"] > pd.Timestamp(hoy - timedelta(days=dias))) & (dfn["fecha"] <= pd.Timestamp(hoy))]
    creatina = int((semana["creatina"] > 0).sum()) if "creatina" in semana else 0
    d = semana[semana["proteina_g"] > 0]
    if d.empty:
        return {**vacio, "creatina_dias": creatina}
    return {"dias_registrados": int(len(d)), "promedio": float(d["proteina_g"].mean()),
            "dias_en_meta": int((d["proteina_g"] >= meta_min).sum()), "dias": dias, "creatina_dias": creatina}


def consejo_calorias(ev: dict) -> str:
    """Que hacer con las calorias, en una frase (aviso del domingo y check-in de la app)."""
    if ev["estado"] == "pasos":
        p = ev["pasos"]
        return (f"tus pasos bajaron de {p['antes']:,} a {p['semana']:,} al día: "
                "recupéralos antes de bajar calorías")
    if ev["estado"] == "adherencia":
        td = ev.get("tdee") or {}
        if td.get("diagnostico") == "adherencia_alta":
            return (f"tu gasto real es ~{td['tdee']:,} kcal/día, pero anotaste ~{td['ingesta_media']:,} kcal "
                    f"(meta {td['meta_kcal']:,}): cumple tu meta actual antes de recortarla")
        return (f"tu gasto real es ~{td.get('tdee', 0):,} kcal/día, pero anotaste ~{td.get('ingesta_media', 0):,} kcal "
                f"(meta {td.get('meta_kcal', 0):,}): llega primero a tu meta actual antes de subirla")
    if ev.get("cuidado") and ev["estado"] == "subir":
        return (f"vas bajando más de 1 % por semana: come primero la proteína y cuéntaselo a tu médico. "
                f"Sugerencia: {ev['kcal_delta']:+d} kcal/día")
    return {"subir": f"sugerencia: {ev['kcal_delta']:+d} kcal/día (aplícalo en el check-in de Nutri)",
            "bajar": f"sugerencia: {ev['kcal_delta']:+d} kcal/día (aplícalo en el check-in de Nutri)",
            "en_rango": "calorías bien: no cambies nada",
            "recomposicion": "recomposición en marcha: no cambies nada",
            "esperando": f"espera {ev['dias_restantes']} día(s) para ver tu último ajuste",
            "pocos_datos": "pésate más seguido para ajustar tus calorías"}[ev["estado"]]


def resumen_semanal(cfg: dict, dfp: pd.DataFrame, dfn: pd.DataFrame, cintura_sem: float | None = None,
                    hoy: date | None = None, pasos: dict | None = None) -> tuple[str, str]:
    """El aviso del domingo (como el check-in semanal de MacroFactor): proteina,
    tendencia del peso y que hacer con las calorias, en una notificacion."""
    m = metas(cfg)
    a = adherencia(dfn, m["proteina_min"], hoy)
    ev = evaluar(cfg, dfp, cintura_sem, hoy, pasos, dfn=dfn)
    partes = []
    if a["dias_registrados"]:
        partes.append(f"Proteína {a['promedio']:.0f} g/día (meta {m['proteina_min']}) en {a['dias_registrados']} día(s)")
    else:
        partes.append("Sin proteína registrada esta semana")
    if ev["tendencia"] is not None:
        partes.append(f"peso {round(ev['tendencia'], 2) + 0.0:+.2f} %/sem")      # + 0.0: nunca "-0.00"
    if ev.get("tdee"):
        partes.append(f"gasto real ~{ev['tdee']['tdee']:,} kcal")
    consejo = consejo_calorias(ev)
    if a["creatina_dias"]:
        partes.append(f"creatina {a['creatina_dias']}/7")
    return "🥗 Tu semana de nutrición", " · ".join(partes) + ". " + consejo[0].upper() + consejo[1:] + "."


def checkin(cfg: dict, dfp: pd.DataFrame, dfn: pd.DataFrame, cintura_sem: float | None = None,
            hoy: date | None = None, pasos: dict | None = None) -> dict:
    """El check-in semanal para la app (como MacroFactor): tendencia del peso contra
    el objetivo de tu enfoque, TDEE real estimado, la sugerencia de kcal y tu adherencia de 7 dias."""
    hoy = hoy or date.today()
    m = metas(cfg)
    ev = evaluar(cfg, dfp, cintura_sem, hoy, pasos, dfn=dfn)
    a = adherencia(dfn, m["proteina_min"], hoy)
    lo, hi = ev["objetivo"]
    return {
        "fecha": hoy.isoformat(), "estado": ev["estado"], "kcal_delta": int(ev["kcal_delta"]),
        "tendencia": None if ev["tendencia"] is None else round(float(ev["tendencia"]), 3),
        "tendencia_ewma": ev.get("tendencia_ewma"),
        "peso_ewma": ev.get("peso_ewma"),
        "tdee": ev.get("tdee"),
        "objetivo": [lo, hi], "dias_restantes": int(ev["dias_restantes"]), "enfoque": m["enfoque"],
        "kcal": m["kcal"], "kcal_base": m["kcal_base"], "kcal_ajuste": m["kcal_ajuste"], "peso": m["peso"],
        "cintura_sem": None if cintura_sem is None else round(float(cintura_sem), 2),
        "proteina": {"promedio": None if a["promedio"] is None else round(a["promedio"], 1),
                     "dias": a["dias_registrados"], "en_meta": a["dias_en_meta"], "meta": m["proteina_min"]},
        "creatina_dias": a["creatina_dias"],
        "pasos": pasos,                      # del reloj (None sin reloj): la app los muestra
        "consejo": consejo_calorias(ev),
    }


def aplicar_ajuste_kcal(delta: int, hoy: date | None = None) -> int:
    """Acepta el ajuste sugerido (dashboard o check-in de la app): queda en tu
    config y se reevalua en 2 semanas. Devuelve el ajuste total."""
    from config_usuario import cargar_config, guardar_config
    total = max(-1000, min(1000, int(cargar_config().get("kcal_ajuste") or 0) + int(delta)))
    guardar_config({"kcal_ajuste": total, "kcal_ajuste_fecha": (hoy or date.today()).isoformat()})
    return total


def pasos_reloj(carpeta=AQUI, hoy: date | None = None) -> dict | None:
    """Pasos de la semana contra las 3 previas, del CSV local del reloj (reloj.py)."""
    try:
        import reloj
        return reloj.pasos_semana(reloj.leer_csv(carpeta)[0], hoy or date.today())
    except Exception:  # noqa: BLE001
        return None


def regenerar_menu_activo() -> bool:
    """Rehace y sube el menu de la semana tras un cambio de calorias. Conserva tus
    recetas siempre que se pueda y cambia las porciones: el super ya esta comprado y
    quiza la comida de manana ya esta cocinada."""
    try:
        import menu as mnu
        import planificar as pl
        lunes = pl.lunes_objetivo()
        ya = mnu.descargar_menu(lunes)
        mnu.generar_y_publicar(semana_inicio=lunes, conservar=mnu.recetas_de(ya), ofrecidas=mnu.opciones_de(ya))
        return True
    except Exception as e:  # noqa: BLE001
        print(f"Menu tras ajuste de kcal no regenerado ({e.__class__.__name__}).")
        return False


def sincronizar_checkin(sesion, base_url: str, token: str, carpeta=AQUI,
                        hoy: date | None = None, regenerar_menu: bool = False) -> dict | None:
    """Lo corre exportar_local (cada hora en la nube): si en la app tocaste "Aplicar" y la
    sugerencia sigue siendo esa, pasa el ajuste a tu config, resube la meta y
    (si `regenerar_menu`) regenera el menu semanal con las nuevas calorias; luego
    sube la evaluacion de hoy. Un pedido viejo (la sugerencia ya cambio) se descarta.
    None si el servidor no respondio."""
    from config_usuario import cargar_config
    hoy = hoy or date.today()
    try:
        r = sesion.get(f"{base_url}/get_checkin.php", headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
        j = r.json()
        if not j.get("ok"):
            return None
    except Exception as e:  # noqa: BLE001
        print(f"Check-in no disponible ({e.__class__.__name__}).")
        return None
    carpeta = pathlib.Path(carpeta)
    dfp, dfn = leer_peso_csv(carpeta / CSV_PESO), leer_nutricion_csv(carpeta)
    pasos = pasos_reloj(carpeta, hoy)
    ev = checkin(cargar_config(), dfp, dfn, tendencia_cintura(dfp), hoy, pasos)
    pend = j.get("pendiente") or {}
    limpiar = bool(pend.get("delta"))
    if limpiar:
        delta = int(pend["delta"])
        if ev["estado"] in ("subir", "bajar") and delta == ev["kcal_delta"]:
            aplicar_ajuste_kcal(delta, hoy)
            subir_meta()
            menu_ok = regenerar_menu_activo() if regenerar_menu else False
            ev = checkin(cargar_config(), dfp, dfn, tendencia_cintura(dfp), hoy, pasos)     # ahora "esperando"
            ev["aplicado"] = {"delta": delta, "fecha": hoy.isoformat(),
                              **({"menu_regenerado": True} if menu_ok else {})}
        else:
            ev["descartado"] = delta
    try:
        r = sesion.post(f"{base_url}/guardar_checkin.php", json={"evaluacion": ev, "aplicado": limpiar},
                        headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        print(f"Check-in no subido ({e.__class__.__name__}).")
    return ev


# ── servidor ─────────────────────────────────────────────────────────────────
def subir_meta(cfg: dict | None = None) -> bool:
    """Sube la meta a InfinityFree para la app. Nunca lanza: si falla, la app
    sigue con la ultima meta que tenga."""
    try:
        from dotenv import load_dotenv
        load_dotenv(AQUI / ".env")
        import planificar as pl
        from config_usuario import cargar_config
        m = metas(cfg or cargar_config())
        base, token = pl.nutri_api_config()      # la app de nutricion (o GymTracker sin ella)
        sesion = pl.sesion_infinityfree(base)
        r = sesion.post(f"{base}/guardar_meta_nutricion.php", headers={"X-API-Token": token}, timeout=40,
                        json={k: m[k] for k in ("proteina_min", "proteina_max", "kcal", "peso", "enfoque")})
        r.raise_for_status()
        return bool(r.json().get("ok"))
    except Exception as e:  # noqa: BLE001
        print(f"Meta de nutricion no subida ({e.__class__.__name__}): la app usa la anterior.")
        return False


def subir_meta_en_segundo_plano(cfg: dict | None = None) -> None:
    """Para el dashboard: InfinityFree puede tardar; la pagina no espera."""
    import threading
    threading.Thread(target=subir_meta, args=(cfg,), daemon=True).start()


def descargar_nutricion(sesion, base_url: str, token: str, dias: int = 120) -> pd.DataFrame:
    """Proteina y kcal aproximadas registradas por dia. Sin endpoint o sin red: tabla vacia."""
    try:
        r = sesion.get(f"{base_url}/get_nutricion.php", params={"dias": dias},
                       headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
        filas = r.json().get("dias") or []
    except Exception as e:  # noqa: BLE001
        print(f"Nutricion no disponible ({e.__class__.__name__}).")
        filas = []
    out = []
    for f in filas:
        porc = f.get("porciones") or {}
        kc, n_com = kcal_de_porciones(porc)
        out.append({
            "fecha": f["fecha"],
            "proteina_g": float(f["proteina_g"]),
            "creatina": 1 if porc.get("creatina") else 0,
            "kcal_anotadas": kc,
            "comidas_anotadas": n_com,
        })
    return pd.DataFrame(out, columns=["fecha", "proteina_g", "creatina", "kcal_anotadas", "comidas_anotadas"])


def leer_nutricion_csv(carpeta=AQUI) -> pd.DataFrame:
    ruta = pathlib.Path(carpeta) / CSV_NUTRICION
    if not ruta.exists():
        return pd.DataFrame(columns=["fecha", "proteina_g"])
    try:
        d = pd.read_csv(ruta)
        d["fecha"] = pd.to_datetime(d["fecha"], errors="coerce")
        d["proteina_g"] = pd.to_numeric(d["proteina_g"], errors="coerce").fillna(0)
        d["creatina"] = pd.to_numeric(d["creatina"], errors="coerce").fillna(0) if "creatina" in d else 0
        if "kcal_anotadas" in d:
            d["kcal_anotadas"] = pd.to_numeric(d["kcal_anotadas"], errors="coerce").fillna(0)
        if "comidas_anotadas" in d:
            d["comidas_anotadas"] = pd.to_numeric(d["comidas_anotadas"], errors="coerce").fillna(0)
        return d.dropna(subset=["fecha"])
    except Exception:  # noqa: BLE001
        return pd.DataFrame(columns=["fecha", "proteina_g"])


# ── peso corporal ────────────────────────────────────────────────────────────
# La FUENTE es MySQL (tabla peso_corporal: lo registran la app y el dashboard).
# peso_corporal.csv es la copia local que leen el dashboard y la revision del
# domingo; la reescribe exportar_local.py (con backup fechado).
CSV_PESO = "peso_corporal.csv"
COLUMNAS_PESO = ["fecha", "peso", "cintura"]


def _limpiar_peso(df: pd.DataFrame) -> pd.DataFrame:
    """fecha (datetime), peso y cintura numericos; un pesaje por dia (el ultimo), ordenado."""
    df = df.copy()
    for c in COLUMNAS_PESO:
        if c not in df:
            df[c] = pd.NA
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["peso"] = pd.to_numeric(df["peso"], errors="coerce")
    df["cintura"] = pd.to_numeric(df["cintura"], errors="coerce")
    return (df.dropna(subset=["fecha", "peso"]).sort_values("fecha")
              .drop_duplicates("fecha", keep="last")[COLUMNAS_PESO].reset_index(drop=True))


def leer_peso_csv(ruta=AQUI / CSV_PESO) -> pd.DataFrame:
    ruta = pathlib.Path(ruta)
    if not ruta.exists():
        return pd.DataFrame(columns=COLUMNAS_PESO)
    try:
        return _limpiar_peso(pd.read_csv(ruta))
    except Exception:  # noqa: BLE001
        return pd.DataFrame(columns=COLUMNAS_PESO)


def tendencia_cintura(dfp: pd.DataFrame) -> float | None:
    """Cambio de cintura (cm/semana) sobre los registros de los ultimos 21 dias."""
    cin = dfp.dropna(subset=["cintura"]) if "cintura" in dfp else dfp.iloc[0:0]
    if len(cin) < 3:
        return None
    cin = cin[cin["fecha"] >= cin["fecha"].max() - pd.Timedelta(days=21)]
    if len(cin) < 3:
        return None
    dias = (cin["fecha"].max() - cin["fecha"].min()).days
    if dias < 7:
        return None
    return float((cin["cintura"].iloc[-1] - cin["cintura"].iloc[0]) / dias * 7)


# ── ¿Grasa o musculo? Cruza la bascula (Nutri) con la fuerza (GymTracker) ──────
# Bajar de peso sin perder fuerza = se va grasa; si la fuerza cae mientras bajas,
# probablemente se esta yendo musculo (deficit muy grande, poca proteina o poco
# sueno). La fuerza se mide con el mejor e1RM (Epley) de las series principales
# (Top Set y back-off del Bloque A) y se comparan BLOQUES de 3 semanas: asi una
# semana de descarga del mesociclo no se confunde con una caida.
BLOQUE_SEMANAS = 3
CAIDA_FUERZA = -5.0     # % en 3 semanas: senal de perder musculo
BAJA_FUERZA = -2.0      # % en 3 semanas: atencion
BAJANDO = -0.2          # %/semana: la bascula va hacia abajo de verdad


def _series_principales(dfh: pd.DataFrame) -> pd.DataFrame:
    """Series con peso del Bloque A (Top Set / back-off) con su e1RM; si no hay, todas las que tienen peso."""
    if dfh is None or dfh.empty or "peso_kg" not in dfh:
        return pd.DataFrame(columns=["semana", "ejercicio", "e1rm"])
    d = dfh.copy()
    d["fecha_entreno"] = pd.to_datetime(d["fecha_entreno"], errors="coerce")
    d["peso_kg"] = pd.to_numeric(d["peso_kg"], errors="coerce")
    d["reps_hechas"] = pd.to_numeric(d["reps_hechas"], errors="coerce")
    d = d.dropna(subset=["fecha_entreno", "peso_kg", "reps_hechas"])
    d = d[(d["peso_kg"] > 0) & (d["reps_hechas"] > 0)]
    tec = d["tecnica"].astype(str) if "tecnica" in d else pd.Series("", index=d.index)
    blo = d["bloque"].astype(str) if "bloque" in d else pd.Series("", index=d.index)
    principales = d[tec.isin(["Top Set", "Back-off"]) | blo.str.startswith("A")]
    d = principales if not principales.empty else d
    d = d.assign(e1rm=d["peso_kg"] * (1 + d["reps_hechas"].clip(upper=15) / 30),
                 semana=d["fecha_entreno"].dt.to_period("W").dt.start_time)
    return d.groupby(["semana", "ejercicio"], as_index=False)["e1rm"].max()


def indice_fuerza(dfh: pd.DataFrame, hoy: date | None = None, semanas: int = 10) -> pd.DataFrame:
    """Fuerza por semana (100 = tu mejor marca de cada ejercicio en sus primeras 3 semanas
    de la ventana; la mediana de los ejercicios de esa semana)."""
    hoy = hoy or date.today()
    s = _series_principales(dfh)
    s = s[s["semana"] >= pd.Timestamp(hoy - timedelta(weeks=semanas))]
    if s.empty:
        return pd.DataFrame(columns=["semana", "indice", "ejercicios"])
    primera = s.groupby("ejercicio")["semana"].transform("min")
    ref = s[s["semana"] < primera + pd.Timedelta(weeks=BLOQUE_SEMANAS)].groupby("ejercicio")["e1rm"].max()
    s = s.assign(rel=s["e1rm"] / s["ejercicio"].map(ref) * 100)
    out = s.groupby("semana").agg(indice=("rel", "median"), ejercicios=("ejercicio", "nunique")).reset_index()
    return out.sort_values("semana")


def cambio_fuerza(dfh: pd.DataFrame, hoy: date | None = None) -> tuple[float | None, int]:
    """% de cambio del mejor e1RM de cada ejercicio principal: ultimas 3 semanas contra las
    3 anteriores (mediana). (None, n) si hay menos de 2 ejercicios para comparar."""
    hoy = hoy or date.today()
    s = _series_principales(dfh)
    lunes = pd.Timestamp(hoy - timedelta(days=hoy.weekday()))
    corte = lunes - pd.Timedelta(weeks=BLOQUE_SEMANAS - 1)
    ahora = s[(s["semana"] >= corte) & (s["semana"] <= lunes)].groupby("ejercicio")["e1rm"].max()
    antes = s[(s["semana"] < corte) & (s["semana"] >= corte - pd.Timedelta(weeks=BLOQUE_SEMANAS))] \
        .groupby("ejercicio")["e1rm"].max()
    comunes = ahora.index.intersection(antes.index)
    if len(comunes) < 2:
        return None, len(comunes)
    return float(((ahora[comunes] / antes[comunes] - 1) * 100).median()), len(comunes)


def grasa_o_musculo(cfg: dict, dfh: pd.DataFrame, dfp: pd.DataFrame, dfn: pd.DataFrame | None = None,
                    hoy: date | None = None) -> dict:
    """¿Lo que bajas es grasa o musculo? Cruza la tendencia del peso y la cintura con la
    fuerza de las ultimas 3 semanas y la proteina de las ultimas 2.

    estado: 'pocos_datos' | 'solo_fuerza' | 'grasa' | 'recomposicion' | 'sin_cambio' |
            'subiendo' | 'atencion' | 'musculo' | 'fatiga'"""
    hoy = hoy or date.today()
    enf = _enfoque(cfg)
    m = metas(cfg)
    fuerza, n_ej = cambio_fuerza(dfh, hoy)
    peso = tendencia_pct_sem(dfp, hoy)
    cintura = tendencia_cintura(dfp) if dfp is not None and not dfp.empty else None
    prot = adherencia(dfn, m["proteina_min"], hoy, dias=14)
    poca_prot = prot["promedio"] is not None and prot["promedio"] < m["proteina_min"] * 0.95
    base = {"fuerza": fuerza, "ejercicios": n_ej, "peso": peso, "cintura": cintura, "proteina": prot["promedio"],
            "proteina_dias": prot["dias_registrados"], "proteina_meta": m["proteina_min"], "enfoque": enf.nombre}
    txt_prot = (f" Tu proteína de 2 semanas va en {prot['promedio']:.0f} g y tu meta es {m['proteina_min']} g: "
                "súbela primero." if poca_prot else f" Llega a tus {m['proteina_min']} g de proteína diarios.")

    if fuerza is None and peso is None:
        return {**base, "estado": "pocos_datos", "titulo": "Faltan datos para saberlo",
                "texto": "Necesito 2 bloques de 3 semanas con tus series principales y al menos 8 pesajes en "
                         "3 semanas. Pésate en ayunas casi a diario en Nutri y sigue registrando tus series."}
    if fuerza is not None and fuerza <= CAIDA_FUERZA:
        if peso is not None and peso <= BAJANDO:
            return {**base, "estado": "musculo", "titulo": "Cuidado: puede que estés perdiendo músculo",
                    "texto": f"Tu fuerza bajó {abs(fuerza):.0f} % en 3 semanas mientras bajas {abs(peso):.2f} % de "
                             "peso por semana. Suele ser un déficit muy grande: sube 150-200 kcal (mejor en "
                             "carbohidratos antes de entrenar) y duerme 7-9 h." + txt_prot}
        return {**base, "estado": "fatiga", "titulo": "La fuerza bajó, pero no por la dieta",
                "texto": f"Tu fuerza bajó {abs(fuerza):.0f} % en 3 semanas sin que bajes de peso: suele ser "
                         "cansancio, poco sueño o estrés. Si sigue así 2 semanas más, toca una semana de descarga."}
    if fuerza is not None and fuerza <= BAJA_FUERZA:
        return {**base, "estado": "atencion", "titulo": "La fuerza baja un poco",
                "texto": f"−{abs(fuerza):.1f} % en 3 semanas. En déficit puede pasar unos días; para que no siga, "
                         "mantén el peso de tus Top Sets y no bajes más de 1 % por semana." + txt_prot}
    f_txt = (f"tu fuerza {'sube' if fuerza > 0.5 else 'se mantiene'} ({fuerza:+.1f} % en 3 semanas)"
             if fuerza is not None else "aún no hay 6 semanas de series para medir tu fuerza")
    if peso is None:
        return {**base, "estado": "solo_fuerza", "titulo": "La fuerza va bien; falta la báscula",
                "texto": f"Bien: {f_txt}. Pésate en ayunas casi a diario en Nutri para saber si lo que bajas "
                         "es grasa (8 pesajes en 3 semanas)."}
    if peso <= BAJANDO:
        return {**base, "estado": "grasa", "titulo": "Pierdes grasa y conservas músculo",
                "texto": f"Bajas {abs(peso):.2f} % de tu peso por semana y {f_txt}: lo que se va es grasa. "
                         "Sigue así."}
    if peso < 0.2:
        if cintura is not None and cintura <= -0.2:
            return {**base, "estado": "recomposicion", "titulo": "Recomposición: menos cintura, misma fuerza",
                    "texto": f"La báscula casi no se mueve, pero la cintura baja {abs(cintura):.1f} cm por semana y "
                             f"{f_txt}: cambias grasa por músculo."}
        return {**base, "estado": "sin_cambio", "titulo": "Tu peso no se mueve",
                "texto": f"Peso estable y {f_txt}. Si quieres bajar, revisa el check-in de Nutri: te dice cuántas "
                         "calorías quitar."}
    if enf.tendencia_sem[1] > 0:       # volumen: subir es lo que buscas
        return {**base, "estado": "subiendo", "titulo": "Subes de peso con buena fuerza",
                "texto": f"Subes {peso:.2f} % por semana y {f_txt}: va bien para ganar músculo."}
    return {**base, "estado": "subiendo", "titulo": "Estás subiendo de peso",
            "texto": f"Subes {peso:.2f} % por semana y {f_txt}. Para bajar, anota todo lo que comes en Nutri y "
                     "aplica el ajuste del check-in."}


def descargar_peso(sesion, base_url: str, token: str, dias: int = 3650) -> pd.DataFrame | None:
    """Todos los pesajes de MySQL. None si no se pudo (sin red, sin endpoint o el
    antibot de InfinityFree): entonces NO se toca la copia local."""
    try:
        r = sesion.get(f"{base_url}/get_peso.php", params={"dias": dias},
                       headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
        j = r.json()
        if not j.get("ok"):
            return None
        filas = j.get("pesos") or []
    except Exception as e:  # noqa: BLE001
        print(f"Peso corporal no disponible ({e.__class__.__name__}).")
        return None
    return _limpiar_peso(pd.DataFrame(filas, columns=COLUMNAS_PESO))


def subir_peso(sesion, base_url: str, token: str, fecha: str, peso: float,
               cintura: float | None = None) -> bool:
    """Upsert del pesaje del dia en MySQL (sin cintura, el servidor conserva la que tenga)."""
    cuerpo = {"fecha": fecha, "peso": round(float(peso), 1)}
    if cintura is not None and not pd.isna(cintura):
        cuerpo["cintura"] = round(float(cintura), 1)
    try:
        r = sesion.post(f"{base_url}/guardar_peso.php", json=cuerpo,
                        headers={"X-API-Token": token}, timeout=40)
        r.raise_for_status()
        return bool(r.json().get("ok"))
    except Exception as e:  # noqa: BLE001
        print(f"Peso no subido ({e.__class__.__name__}): exportar_local lo reintenta.")
        return False


def subir_peso_en_segundo_plano(fecha: str, peso: float, cintura: float | None = None) -> None:
    """Para el dashboard: el CSV local ya quedo escrito; MySQL se actualiza sin
    hacer esperar a la pagina. Si falla, exportar_local.py lo sube despues
    (las fechas que solo estan en el CSV se suben antes de reescribirlo)."""
    import threading

    def _subir():
        try:
            from dotenv import load_dotenv
            load_dotenv(AQUI / ".env")
            import planificar as pl
            base, token = pl.nutri_api_config()
            subir_peso(pl.sesion_infinityfree(base), base, token, fecha, peso, cintura)
        except Exception as e:  # noqa: BLE001
            print(f"Peso no subido ({e.__class__.__name__}): exportar_local lo reintenta.")

    threading.Thread(target=_subir, daemon=True).start()


def sincronizar_peso(sesion, base_url: str, token: str, ruta=AQUI / CSV_PESO) -> tuple[pd.DataFrame | None, int]:
    """MySQL -> peso_corporal.csv, sin perder nada:
    1. las fechas que solo estan en el CSV local (pesajes viejos del dashboard,
       o uno cuyo envio fallo) se suben a MySQL: asi se migra el CSV la primera vez;
    2. el CSV se reescribe con MySQL (gana el servidor si una fecha esta en los
       dos) + lo local que no se pudo subir (se reintenta la proxima vez).
    Devuelve (pesajes, cuantos se subieron); (None, 0) si el servidor no respondio."""
    servidor = descargar_peso(sesion, base_url, token)
    if servidor is None:
        return None, 0
    local = leer_peso_csv(ruta)
    solo_local = local[~local["fecha"].isin(set(servidor["fecha"]))]
    subidos = sum(subir_peso(sesion, base_url, token, f.fecha.date().isoformat(), f.peso,
                             None if pd.isna(f.cintura) else f.cintura)
                  for f in solo_local.itertuples())
    todo = _limpiar_peso(pd.concat([solo_local, servidor], ignore_index=True)) if len(solo_local) else servidor
    todo.to_csv(ruta, index=False, date_format="%Y-%m-%d")
    return todo, int(subidos)


def alinear_peso_config(dfp: pd.DataFrame, cfg: dict | None = None) -> bool:
    """El ultimo pesaje manda: si cambio, va a tu config (macros, maquinas
    asistidas) y la meta de proteina/kcal se vuelve a subir para la app."""
    if dfp is None or dfp.empty:
        return False
    from config_usuario import cargar_config, guardar_config
    ultimo = round(float(dfp["peso"].iloc[-1]), 1)
    cfg = cfg or cargar_config()
    try:
        actual = float(cfg.get("peso_corporal") or 0)
    except (TypeError, ValueError):
        actual = 0.0
    if abs(actual - ultimo) < 0.05 or not 30 <= ultimo <= 250:
        return False
    guardar_config({"peso_corporal": ultimo})
    subir_meta()
    return True
