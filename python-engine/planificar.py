"""Motor de planificacion (metodologia del informe v3).

Genera el plan de la semana objetivo a partir de la plantilla (plan_template),
el historial real y la posicion en el mesociclo de 4 semanas:
  S1 = establecer base, S2-S3 = sobrecarga progresiva, S4 = semana pico.
Aplica progresion distinta por bloque (Top Set / Back-off / Volumen / Aislamiento)
y deload reactivo por estancamiento. Empuja el plan completo al servidor.

Reglas de progresion (ajustadas a evidencia 2022-2025, ver docs/CAMBIOS_EVIDENCIA.md):
  - Doble progresion estricta: primero llenar el rango de reps, luego subir carga.
  - El RPE que gobierna la progresion es el de las series de trabajo; la serie
    final prescrita al fallo (AMRAP/Rest-Pause/Drop) se excluye del promedio.
  - El PR de la S4 se intenta solo si la ultima sesion completo el rango con
    RPE <= 8 (progresion ganada, no forzada por calendario).
  - S5 deload: misma intensidad, 50% de volumen, cero series al fallo.
"""
from __future__ import annotations

import functools
import io
import os
import sys
import re
from datetime import date, timedelta
from urllib.parse import urlparse

import pandas as pd
import requests
from Crypto.Cipher import AES
from dotenv import load_dotenv

import cuidados as _cuid
from plan_template import Fila
from generador import obtener_plan

# ---- Antibot InfinityFree (reto __test / aes.js) ----
_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)
_RETO = re.compile(
    r'toNumbers\("([0-9a-f]+)"\),b=toNumbers\("([0-9a-f]+)"\),c=toNumbers\("([0-9a-f]+)"\)'
)

MICROCARGAS_MULTI = {"press", "remo", "sentadilla", "prensa", "peso muerto", "hip thrust"}


def api_config() -> tuple[str, str]:
    load_dotenv()
    base_url = os.environ["API_BASE_URL"].rstrip("/")
    token = os.environ["API_TOKEN"]
    return base_url, token


def nutri_api_config() -> tuple[str, str]:
    """API de la app de NUTRICION (crisrodrigo.infinityfree.io): ahi viven la
    proteina, el peso, la meta, el menu y los "no me gusta". Con NUTRI_API_BASE_URL
    y NUTRI_API_TOKEN en el .env; sin ellos (otras personas) es la misma de GymTracker."""
    load_dotenv()
    base = os.environ.get("NUTRI_API_BASE_URL", "").strip().rstrip("/")
    token = os.environ.get("NUTRI_API_TOKEN", "").strip()
    return (base, token) if base and token else api_config()


def sesion_infinityfree(base_url: str) -> requests.Session:
    sesion = requests.Session()
    sesion.headers.update({"User-Agent": _UA})
    host = urlparse(base_url).hostname or ""
    primera = sesion.get(f"{base_url}/get_rutina_hoy.php", timeout=30)
    reto = _RETO.search(primera.text)
    if reto:
        a, b, c = (bytes.fromhex(x) for x in reto.groups())
        cookie = AES.new(a, AES.MODE_CBC, b).decrypt(c).hex()
        sesion.cookies.set("__test", cookie, domain=host)
    return sesion


def descargar_historial(sesion: requests.Session, base_url: str, token: str) -> pd.DataFrame:
    r = sesion.get(f"{base_url}/exportar_csv.php", headers={"X-API-Token": token}, timeout=30)
    r.raise_for_status()
    if not r.text.strip():
        return pd.DataFrame()
    df = pd.read_csv(io.StringIO(r.text))
    if df.empty:
        return df
    df["fecha_entreno"] = pd.to_datetime(df["fecha_entreno"], errors="coerce")
    for col in ("peso_kg", "reps_hechas", "rpe", "tonelaje_serie", "numero_serie"):
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# ---- Fechas y mesociclo ----
def lunes_objetivo() -> date:
    hoy = date.today()
    if hoy.weekday() == 6:  # domingo -> proxima semana
        return hoy + timedelta(days=1)
    return hoy - timedelta(days=hoy.weekday())  # lunes de esta semana


def semana_mesociclo(objetivo: date, inicio: date) -> int:
    """Ciclo de 5 semanas: S1 base, S2 rotacion, S3 superar S1, S4 pico, S5 deload."""
    delta = (objetivo - inicio).days
    return (max(0, delta) // 7) % 5 + 1


# Una semana "cuenta" para avanzar el ciclo si hiciste al menos la mitad de las
# sesiones de gym del plan (minimo 2). La sobrecarga progresiva se gana con
# entrenos hechos, no con el calendario: sin esto, tras 3 semanas de examenes
# con 1 sesion cada una, el motor pedia la S4 "pico: supera tus Top Sets".
FRACCION_SEMANA_HECHA = 0.5
DIAS_ENCUESTA = 730                  # tus ciclos se repasan completos cada semana: hace falta la encuesta de todos


def dias_gym_plan(cfg: dict | None = None) -> int:
    """Sesiones de pesas por semana del split de la config."""
    from enfoques import SPLITS
    if cfg is None:
        from config_usuario import cargar_config
        cfg = cargar_config()
    split = SPLITS.get(cfg.get("split", ""))
    return len(split.dias_pesas) if split else 4


def _recorrer_ciclo(historial: pd.DataFrame | None, objetivo: date, inicio: date,
                    dias_gym: int) -> tuple[int, int, date, list[tuple[date, int]]]:
    """Recorre las semanas desde `inicio` hasta `objetivo` contando solo las entrenadas.
    Devuelve (semana 1..5, ciclo_entrenado 0.., lunes_inicio_mesociclo_actual, no_contaron)."""
    fin = objetivo - timedelta(days=objetivo.weekday())
    if historial is None or historial.empty or objetivo <= inicio:
        delta = max(0, (objetivo - inicio).days)
        sem = (delta // 7) % 5 + 1
        ciclo = max(0, delta // 35)
        return sem, ciclo, fin - timedelta(weeks=sem - 1), []
    fechas = {d.date() for d in pd.to_datetime(historial["fecha_entreno"]).dropna()}
    import math
    minimo = max(2, math.ceil(dias_gym * FRACCION_SEMANA_HECHA))
    lunes = inicio - timedelta(days=inicio.weekday())
    inicio_meso = lunes
    pos, no_contaron = 0, []
    while lunes < fin:
        n = sum(1 for f in fechas if lunes <= f < lunes + timedelta(days=7))
        if pos % 5 == 4 or n >= minimo:
            pos += 1
            if pos % 5 == 0:
                inicio_meso = lunes + timedelta(days=7)
        else:
            no_contaron.append((lunes, n))
        lunes += timedelta(days=7)
    return pos % 5 + 1, pos // 5, inicio_meso, no_contaron


def semana_por_entrenos(historial: pd.DataFrame, objetivo: date, inicio: date,
                        dias_gym: int) -> tuple[int, list[tuple[date, int]]]:
    """Semana del ciclo (1-5) contando solo las semanas que de verdad entrenaste.

    Recorre las semanas desde `inicio` hasta la anterior a `objetivo`: el ciclo
    avanza si esa semana hubo >= max(2, mitad de dias_gym) dias de gym; si no, se
    repite la misma semana. La descarga (S5) avanza siempre: descansar ES su
    objetivo. Devuelve (semana, [(lunes, sesiones) de las semanas que no contaron])."""
    sem, _, _, no_contaron = _recorrer_ciclo(historial, objetivo, inicio, dias_gym)
    return sem, no_contaron


def estado_ciclo(historial: pd.DataFrame | None, objetivo: date, inicio: date,
                 dias_gym: int | None = None) -> tuple[int, int, date, list[tuple[date, int]]]:
    """Reloj UNICO del mesociclo: (semana 1..5, ciclo_entrenado, inicio_meso_actual, no_contaron).

    Aplica primero `inicio_tras_pausa` (una pausa >10 dias reinicia en S1) y cuenta
    semanas realmente entrenadas. Lo comparten `decidir_semana`, `ciclo_mesociclo`
    (rotacion de ejercicios) y `feedback.ajustes_para` (ventana de series acumuladas)."""
    h = sanear_historial(historial) if historial is not None and not historial.empty else historial
    if dias_gym is None:
        dias_gym = dias_gym_plan()
    ini_ef = inicio_tras_pausa(h, objetivo, inicio)
    return _recorrer_ciclo(h, objetivo, ini_ef, dias_gym)


# ---- Utilidades de historial ----
def _norm(s: str) -> str:
    return str(s).strip().lower()


def _familia(tec) -> str:
    """Familia de progresion de una tecnica.

    El historial se agrupa por familia (no por el texto exacto de la tecnica)
    para que la progresion no se corte cuando la tecnica del mismo ejercicio
    rota entre semanas (Tradicional <-> AMRAP <-> Drop Set <-> Rest-Pause)."""
    t = _norm(tec)
    if "top set" in t:
        return "top set"
    if "back" in t:
        return "back-off"
    return "volumen"


# Una serie de mas de TYPO_FACTOR x la mediana de su ejercicio se descarta como
# error de tecleo. Ninguna progresion real multiplica la carga por 2.5 de una
# sesion a otra (se sube de 1.25 en 1.25 kg); un cero de mas en el movil, si.
TYPO_FACTOR = 2.5


def sanear_historial(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra del historial lo que no puede ser un registro real.

    El historial lo escribe el usuario desde el movil y ni la app ni el servidor
    validan rangos (guardar_entreno.php acepta la fecha del cliente y cualquier
    peso), asi que el motor es la red de seguridad. Sin esto:
      - un peso NEGATIVO producia un Top Set negativo (-20 -> -17.5 kg)
      - un typo (300 en vez de 30) prescribia 302.5 kg la semana siguiente, y
        al quedar como record del mes, la S4 intentaba superarlo hasta 28 dias
        despues
      - un historial entero sin fecha valida tumbaba fatiga_global (NaT)
      - un RPE fuera de 1-10 se tomaba como dato real
    Idempotente: se puede aplicar mas de una vez sin efecto."""
    if df is None or df.empty:
        return df
    # indice limpio: con etiquetas repetidas (p. ej. tras un pd.concat sin
    # ignore_index) la deteccion de typos fallaba al alinear por indice y tumbaba
    # todo el planificador
    df = df.reset_index(drop=True)
    if "fecha_entreno" in df:
        df = df[df["fecha_entreno"].notna()]
    # Pseudo-ejercicios que la app dejaba "guardar" en dias sin pesas (hasta que
    # se bloqueo el boton): "Descanso Activo" y el deporte configurado. No son
    # sesiones de gym y contaban como dias entrenados para la deteccion de pausas.
    if "ejercicio" in df:
        pseudo = {"descanso activo"}
        try:
            from config_usuario import cargar_config
            dep = cargar_config().get("deporte") or {}
            if dep.get("nombre"):
                pseudo.add(str(dep["nombre"]).strip().lower())
        except Exception:
            pass
        df = df[~df["ejercicio"].astype(str).str.strip().str.lower().isin(pseudo)]
        # y cualquier fila del bloque "Deporte" (el CSV lo trae), aunque la config ya no tenga ese deporte
        if "bloque" in df:
            df = df[~df["bloque"].astype(str).str.strip().str.lower().eq("deporte")]
    if "peso_kg" in df:
        df = df[~(pd.to_numeric(df["peso_kg"], errors="coerce") < 0)]
    if "rpe" in df:
        rpe = pd.to_numeric(df["rpe"], errors="coerce")
        df["rpe"] = rpe.where(rpe.between(1, 10))   # fuera de rango -> sin dato
    if "peso_kg" in df and "ejercicio" in df and not df.empty:
        from ejercicios_db import nombre_canonico
        peso = pd.to_numeric(df["peso_kg"], errors="coerce")
        ej = df["ejercicio"].map(lambda x: _norm(nombre_canonico(x)))
        con_carga = peso > 0
        mediana = peso[con_carga].groupby(ej[con_carga]).transform("median")
        cuenta = peso[con_carga].groupby(ej[con_carga]).transform("size")
        typo = pd.Series(False, index=df.index)
        typo.loc[mediana.index] = (cuenta >= 3) & (peso[con_carga] > TYPO_FACTOR * mediana)
        df = df[~typo]
    return df


def ultimas_y_records(df: pd.DataFrame, hoy: date | None = None) -> tuple[dict, dict, set]:
    """Devuelve (ultima, record_mes, estancados) por (ejercicio, familia_tecnica).
    hoy = referencia del "ultimo mes" (la semana que se planifica; por defecto hoy)."""
    df = sanear_historial(df)
    if df is None or df.empty or "ejercicio" not in df:
        return {}, {}, set()
    df = df.copy()
    # nombre canonico ANTES de normalizar: el historial registrado con un nombre
    # antiguo sigue alimentando al ejercicio actual (ver ALIAS_HISTORICOS)
    from ejercicios_db import nombre_canonico
    df["k"] = list(zip(df["ejercicio"].map(lambda x: _norm(nombre_canonico(x))),
                       df["tecnica"].map(_familia)))
    ultima: dict = {}
    record: dict = {}
    estancados: set = set()
    hace_mes = pd.Timestamp((hoy or date.today()) - timedelta(days=28))

    for k, g in df.groupby("k"):
        g = g.sort_values("fecha_entreno")
        ult_fecha = g["fecha_entreno"].max()
        sesion = g[g["fecha_entreno"] == ult_fecha]
        # descartar series con datos numericos invalidos (historial corrupto:
        # peso_kg o reps no numericos -> NaN). Si no queda ninguna, se omite.
        sesion = sesion[sesion["peso_kg"].notna() & sesion["reps_hechas"].notna()]
        if sesion.empty:
            continue
        peso = float(sesion["peso_kg"].max())
        reps = int(sesion.loc[sesion["peso_kg"] == peso, "reps_hechas"].max())
        # RPE de trabajo: si la ultima serie fue prescrita al fallo (AMRAP,
        # Rest-Pause o Drop Set), se excluye del promedio. Ese RPE 10 es
        # intencional y no debe bloquear la condicion de progresion (RPE <= 8).
        trabajo = sesion
        if len(sesion) > 1 and "numero_serie" in sesion:
            ult_serie = sesion["numero_serie"].max()
            tec_ult = _norm(sesion.loc[sesion["numero_serie"] == ult_serie, "tecnica"].iloc[0])
            if any(x in tec_ult for x in ("amrap", "rest", "drop")):
                trabajo = sesion[sesion["numero_serie"] < ult_serie]
        rpe = float(trabajo["rpe"].mean()) if trabajo["rpe"].notna().any() else 8.0
        ultima[k] = (peso, reps, rpe)
        mes = g[g["fecha_entreno"] >= hace_mes]["peso_kg"].max()
        record[k] = float(mes) if pd.notna(mes) else peso

        # estancamiento: 3 semanas sin subir tonelaje
        sem = g.set_index("fecha_entreno").resample("W-MON")["tonelaje_serie"].sum().tail(3)
        if len(sem) >= 3 and sem.iloc[2] <= sem.iloc[1] <= sem.iloc[0]:
            estancados.add(k)
    return ultima, record, estancados


def dias_desde_ultimo(df: pd.DataFrame, objetivo: date) -> int | None:
    """Días entre el último entreno registrado y el lunes de la semana objetivo.
    None si no hay historial."""
    if df.empty or "fecha_entreno" not in df or df["fecha_entreno"].notna().sum() == 0:
        return None
    ultimo = df["fecha_entreno"].max().date()
    return (objetivo - ultimo).days


def fase_reingreso(df: pd.DataFrame, objetivo: date, umbral: int = 10) -> int:
    """En que semana de la vuelta estamos tras una pausa larga.

    0 = sin reingreso en curso (entrenamiento normal)
    1 = primera semana de vuelta  -> todas las series, carga -10%, sin fallo
    2 = segunda semana de vuelta  -> todas las series, carga -5%, sin fallo

    Por que no es un deload: el deload llega tras semanas duras y sirve para
    DISIPAR fatiga acumulada, asi que cortar el volumen es el objetivo. Tras una
    pausa no hay fatiga que disipar: estas descansado. Lo que se readapta es el
    tejido conectivo (y vuelven las agujetas), y eso se cuida con carga mas baja
    y reps en reserva. Primero fue un deload (1 serie por ejercicio), luego una
    rampa de volumen (1/3 -> 2/3 -> 100%); ahora el volumen se queda entero y la
    rampa es solo de carga: la vuelta con 1 serie por ejercicio se sentia vacia
    y no hace falta para cuidar las articulaciones."""
    if df.empty or "fecha_entreno" not in df or df["fecha_entreno"].notna().sum() == 0:
        return 0
    fechas = sorted({d.date() for d in df["fecha_entreno"].dropna()})
    # Pausa todavia abierta: la semana objetivo es la primera de vuelta
    if (objetivo - fechas[-1]).days > umbral:
        return 1
    # Ultima pausa larga DENTRO del historial: cuando se retomo
    reinicio = next((b for a, b in reversed(list(zip(fechas, fechas[1:])))
                     if (b - a).days > umbral), None)
    if reinicio is None:
        return 0
    lunes_reinicio = reinicio - timedelta(days=reinicio.weekday())
    fase = (objetivo - lunes_reinicio).days // 7 + 1
    return fase if fase in (1, 2) else 0


def inicio_tras_pausa(df: pd.DataFrame, objetivo: date, inicio: date, umbral: int = 10) -> date:
    """Lunes desde el que cuenta el ciclo: tras una pausa larga se vuelve a la S1.

    Volver de 2 semanas sin entrenar directo a la S4 (pico: "supera tus Top
    Sets") o a una descarga no tiene sentido: la pausa ya fue el descanso y lo
    que toca es reconstruir la base. Asi que la semana en que regresas es una
    S1 nueva y el ciclo sigue contando desde ahi. Si MES_INICIO es posterior
    (lo reiniciaste a mano), manda MES_INICIO."""
    if df is None or df.empty or "fecha_entreno" not in df or df["fecha_entreno"].notna().sum() == 0:
        return inicio
    lunes_obj = objetivo - timedelta(days=objetivo.weekday())
    # solo hasta la semana objetivo: lo de despues no existia al planearla
    fechas = sorted(d for d in {x.date() for x in df["fecha_entreno"].dropna()}
                    if d < lunes_obj + timedelta(days=7))
    antes = [d for d in fechas if d < lunes_obj]
    if antes and (lunes_obj - antes[-1]).days > umbral:
        return max(inicio, lunes_obj)        # la pausa sigue abierta: esta semana es la S1
    reinicio = next((b for a, b in reversed(list(zip(fechas, fechas[1:])))
                     if (b - a).days > umbral), None)
    if reinicio is None:
        return inicio
    return max(inicio, reinicio - timedelta(days=reinicio.weekday()))


def fatiga_global(df: pd.DataFrame) -> bool:
    """Deload reactivo global: RPE promedio semanal >= 9 en las ultimas 2
    semanas con datos. Es la misma senal que muestra el dashboard en la
    pestana de fatiga; ahora el motor tambien actua sobre ella."""
    df = sanear_historial(df)
    if df is None or df.empty or "rpe" not in df or df["rpe"].notna().sum() == 0:
        return False
    if "ejercicio" in df:
        from ejercicios_db import nombre_canonico
        from entrenador import ejercicios_sin_rpe
        sin_rpe, _ = ejercicios_sin_rpe()
        ks = df["ejercicio"].map(lambda x: _norm(nombre_canonico(x)))
        df = df[~ks.isin(sin_rpe)]
        if df.empty or df["rpe"].notna().sum() == 0:
            return False
    sem = df.set_index("fecha_entreno")["rpe"].resample("W-MON").mean().dropna().tail(2)
    return len(sem) >= 2 and bool((sem >= 9).all())


def marca_anterior(lp) -> str:
    """Texto 'a superar' para la tarjeta de la app (doble progresion visible)."""
    if not lp:
        return ""
    peso, reps, rpe = lp
    if peso and peso > 0:
        return f"Anterior: {peso:g} kg x {reps} @RPE {rpe:.0f}."
    return f"Anterior: {reps} reps @RPE {rpe:.0f}."


@functools.lru_cache(maxsize=1)
def _catalogo() -> dict:
    """Catalogo por nombre normalizado (se construia en CADA llamada: el barrido
    de 13.440 semanas paso de ~15 s a minutos)."""
    import ejercicios_db as _db
    return {_norm(e.nombre): e for e in _db.EJERCICIOS}


_CFG: tuple[float, dict] | None = None   # (mtime de la config, config)
_CFG_VISTO = 0.0                         # ultima vez que se miro el archivo


_LOCAL = __import__("threading").local()


@__import__("contextlib").contextmanager
def config_fija(cfg: dict):
    """Durante el bloque, los helpers que leen la config (mancuernas, asistidas,
    peso corporal) usan ESTA y no la del usuario. Por hilo: la demo del dashboard
    calcula sin que una peticion real a la vez vea la config de la demo."""
    previa = getattr(_LOCAL, "cfg", None)
    _LOCAL.cfg = cfg
    try:
        yield
    finally:
        _LOCAL.cfg = previa


def _cfg() -> dict:
    """La config, releida solo si el archivo cambio (y mirado como mucho una vez
    por segundo: en OneDrive un stat es lento y el barrido llama miles de veces)."""
    global _CFG, _CFG_VISTO
    fija = getattr(_LOCAL, "cfg", None)
    if fija is not None:
        return fija
    import time
    if _CFG is not None and time.monotonic() - _CFG_VISTO < 1.0:
        return _CFG[1]
    _CFG_VISTO = time.monotonic()
    try:
        from config_usuario import CONFIG_PATH, cargar_config
        mtime = CONFIG_PATH.stat().st_mtime if CONFIG_PATH.exists() else 0.0
        if _CFG is None or _CFG[0] != mtime:
            _CFG = (mtime, cargar_config())
        return _CFG[1]
    except Exception:  # noqa: BLE001
        return {}


def _mancuernas() -> list[float] | None:
    """Mancuernas disponibles (kg de UNA), ordenadas; None si no se configuraron."""
    lista = _cfg().get("mancuernas_kg")
    try:
        return sorted({float(x) for x in lista if float(x) > 0}) if lista else None
    except (TypeError, ValueError):
        return None


def _manos(ejercicio: str) -> int:
    return 1 if "1 mano" in _norm(ejercicio) else 2


LB_A_KG = 0.45  # 10 lb = 4.5 kg exactos: 10..150 lb mapean limpio a 4.5..67.5 kg


def _es_liga(ejercicio: str) -> bool:
    import ejercicios_db as _db
    ej = _catalogo().get(_norm(_db.nombre_canonico(ejercicio)))
    return ej is not None and ej.equipo == "liga"


def _ligas_lb() -> list[int] | None:
    """Tubos de liga disponibles en lb (ej. [10, 20, 30, 40, 50]); None si no estan en config."""
    lista = _cfg().get("ligas_lb")
    try:
        vals = sorted({int(round(float(x))) for x in lista if float(x) > 0}) if lista else None
        return vals or None
    except (TypeError, ValueError):
        return None


def combinaciones_ligas_kg(tubos_lb: list[int] | None = None) -> list[float]:
    """Todas las cargas totales en kg logrables combinando tubos en paralelo en los mosquetones."""
    tubos = tubos_lb if tubos_lb is not None else _ligas_lb()
    if not tubos:
        return []
    sumas_lb: set[int] = {0}
    for t in tubos:
        sumas_lb |= {s + int(t) for s in list(sumas_lb)}
    sumas_lb.discard(0)
    return sorted(round(lb * LB_A_KG, 2) for lb in sumas_lb)


def desglosar_tubos_lb(peso_kg: float, tubos_lb: list[int] | None = None) -> tuple[list[int], int]:
    """Devuelve ([tubos_en_lb_de_mayor_a_menor], total_lb) cuya suma se acerca mas a `peso_kg`.
    A igual suma prefiere menos tubos (ej. [50] antes que [30, 20])."""
    tubos = sorted((tubos_lb if tubos_lb is not None else (_ligas_lb() or [10, 20, 30, 40, 50])), reverse=True)
    if not peso_kg or peso_kg <= 0 or not tubos:
        return [], 0
    obj_lb = peso_kg / LB_A_KG
    mejor_sub: list[int] = []
    mejor_key: tuple[float, int, tuple[int, ...]] | None = None
    n = len(tubos)
    for mask in range(1, 1 << n):
        sub = [tubos[i] for i in range(n) if mask & (1 << i)]
        tot = sum(sub)
        # menor diferencia -> menos tubos -> tubos mas grandes primero
        key = (round(abs(tot - obj_lb), 4), len(sub), tuple(-x for x in sub))
        if mejor_key is None or key < mejor_key:
            mejor_key = key
            mejor_sub = sub
    return mejor_sub, sum(mejor_sub)


def texto_tubos(peso_kg: float, tubos_lb: list[int] | None = None) -> str:
    """Ej: 22.5 kg -> '50 lb'; 27.0 kg -> '50 + 10 lb (60 lb)'."""
    sub, tot = desglosar_tubos_lb(peso_kg, tubos_lb)
    if not sub:
        return ""
    if len(sub) == 1:
        return f"{tot} lb"
    return f"{' + '.join(str(x) for x in sub)} lb ({tot} lb)"


def _es_mancuerna(ejercicio: str) -> bool:
    return "mancuerna" in _norm(ejercicio) and not barra_de(ejercicio)


def barra_de(ejercicio: str) -> float | None:
    """Peso de la barra (kg) si el ejercicio se carga con discos en una barra.

    Con discos de 1.25 como los mas chicos, una barra solo sube de 2.5 en 2.5
    (1.25 por lado): 41.25 kg en un press militar NO se puede cargar. El landmine
    (T-Bar) lleva discos en un solo extremo, asi que ahi 1.25 si es real."""
    import ejercicios_db as _db
    ej = _catalogo().get(_norm(_db.nombre_canonico(ejercicio)))
    if ej is None or ej.equipo != "barra" or "t-bar" in ej.nombre.lower():
        return None
    # curls de muneca: barra ligera o mancuerna, nunca "minimo 20 kg". Los
    # extensores son debiles y son el ejercicio de la epicondilitis (Tyler 2010:
    # cargas ligeras); con el suelo de la barra olimpica un principiante quedaba
    # atascado en 20 kg sin llegar al rango (simulador: 9 reps de 12-15, siempre)
    if "muneca" in _norm(ej.nombre):
        return None
    return 10.0 if "EZ" in ej.nombre else 20.0


def microcarga(ejercicio: str) -> float:
    if barra_de(ejercicio):
        return 2.5          # minimo cargable en barra (ver barra_de)
    n = ejercicio.lower()
    return 2.5 if any(p in n for p in MICROCARGAS_MULTI) else 1.25


def redondear(v: float, paso: float = 1.25) -> float:
    return round(round(v / paso) * paso, 2)


def cargable(ejercicio: str, peso: float | None) -> float | None:
    """Ajusta el peso sugerido a lo que de verdad se puede cargar:
    - barra: multiplo de 2.5 HACIA ABAJO (un porcentaje -back-off 80%, reingreso
      -10%- caia en x.25/x.75) y nunca por debajo de la barra vacia;
    - mancuernas: la mancuerna de la lista del gym (mancuernas_kg) mas cercana,
      x2 si es con las dos manos."""
    if not peso or peso <= 0:
        return peso
    if _es_asistida(ejercicio):
        return _real_alineada(peso)
    if _es_liga(ejercicio):
        combos = combinaciones_ligas_kg()
        if not combos:
            return redondear(peso)
        return min(combos, key=lambda c: (abs(c - peso), c))
    if _es_mancuerna(ejercicio):
        lista = _mancuernas()
        if not lista:
            return peso
        manos = _manos(ejercicio)
        una = peso / manos
        # la mas CERCANA (en empate, la ligera): siempre hacia abajo, 2.5 kg por
        # mano con mancuernas de 1 y 3 caia a 1 (-60%)
        mejor = min(lista, key=lambda m: (abs(m - una), m))
        return round(mejor * manos, 2)
    barra = barra_de(ejercicio)
    if not barra:
        return peso
    return max(barra, round(int(peso / 2.5 + 1e-9) * 2.5, 2))


def cargable_arriba(ejercicio: str, peso: float) -> float | None:
    """La mancuerna o combinacion de ligas mas ligera que no baja de `peso`."""
    if not peso or peso <= 0:
        return None
    if _es_liga(ejercicio):
        combos = combinaciones_ligas_kg()
        if not combos:
            return None
        arriba = [c for c in combos if c >= peso - 1e-6]
        return arriba[0] if arriba else None
    if not _es_mancuerna(ejercicio) or not _mancuernas():
        return None
    manos = _manos(ejercicio)
    arriba = [m for m in _mancuernas() if m >= peso / manos - 1e-6]
    return round(arriba[0] * manos, 2) if arriba else None


def cargable_abajo(ejercicio: str, peso: float) -> float:
    """La carga CARGABLE mas alta que no pasa de `peso` (para el modelo: mejor
    quedarse corto que fallar). Mancuernas: de la lista del gym; barra: multiplo
    de 2.5 y nunca menos que la barra; resto: multiplo de 2.5."""
    import math
    if peso is None or peso <= 0:
        return 0.0
    if _es_asistida(ejercicio):
        return _real_alineada(peso)
    if _es_liga(ejercicio):
        combos = combinaciones_ligas_kg()
        if combos:
            abajo = [c for c in combos if c <= peso + 1e-6]
            return abajo[-1] if abajo else combos[0]
        return max(2.5, math.floor(peso / 2.5 + 1e-9) * 2.5)
    if _es_mancuerna(ejercicio) and _mancuernas():
        lista, manos = _mancuernas(), _manos(ejercicio)
        abajo = [m for m in lista if m <= peso / manos + 1e-6]
        return round((abajo[-1] if abajo else lista[0]) * manos, 2)
    if "mancuerna" in _norm(ejercicio):
        paso = paso_carga(ejercicio, peso)
        return max(paso, math.floor(peso / paso + 1e-9) * paso)
    barra = barra_de(ejercicio) or 0.0
    return max(barra, math.floor(peso / 2.5 + 1e-9) * 2.5)


def _es_asistida(ejercicio: str) -> bool:
    from ejercicios_db import nombre_canonico
    return _norm(nombre_canonico(ejercicio)) in asistidas()[0]


def _en_casa() -> bool:
    """Entrenando en casa (sin estacion de gym): no hay discos para lastre."""
    from generador import _sin_estacion
    c = _cfg()
    return _sin_estacion(frozenset(c.get("equipo_excluido") or []), c)


def _se_puede(ej) -> bool:
    """Si ese ejercicio del catalogo se puede hacer donde entrenas hoy."""
    from ejercicios_db import es_de_casa, se_puede_en_casa
    if _cuid.de(_cfg()):
        return _cuid.permitido(ej)
    if _en_casa():
        return se_puede_en_casa(ej)
    c = _cfg()
    return ej.equipo not in (c.get("equipo_excluido") or []) and (bool(c.get("incluir_ligas")) or not es_de_casa(ej))


def _es_lastre(ejercicio: str) -> bool:
    """Ejercicio de peso corporal libre (no en maquina asistida): cuando peso_kg > 0,
    ese peso es LASTRE externo y la masa real levantada es peso_corporal + lastre."""
    import ejercicios_db as _db
    ej = _catalogo().get(_norm(_db.nombre_canonico(ejercicio)))
    return ej is not None and ej.equipo == "peso_corporal" and not _es_asistida(ejercicio)


def _real_alineada(real: float) -> float:
    """Carga real de una asistida que corresponde a una ayuda EXACTA de la
    maquina (multiplo de la placa), redondeando la ayuda hacia ARRIBA (mas ayuda
    = mas seguro): con placas de 5 kg y 73 kg de peso, 35.5 -> 33 (ayuda 40)."""
    import math
    _, pc = asistidas()
    paso = float(_cfg().get("paso_asistencia_kg") or 5)
    ayuda = max(0.0, math.ceil((pc - real) / paso - 1e-9) * paso)
    return max(1.0, pc - ayuda)


def asistidas() -> tuple[set[str], float]:
    """(ejercicios en maquina asistida, peso corporal) segun la config."""
    c = _cfg()
    return ({_norm(x) for x in (c.get("asistidas") or [])},
            float(c.get("peso_corporal") or 75))


def a_carga_real(df: pd.DataFrame, asist: set[str], peso_corporal: float) -> pd.DataFrame:
    """Historial con la AYUDA de la maquina asistida convertida en carga real.

    Con 40 kg de ayuda y 73 kg de peso corporal se levantan 33: para el motor
    eso es "33 kg". Asi todo lo demas (doble progresion, e1RM, calibracion) sube
    la carga real, que es BAJAR la ayuda. Sin esto el motor "progresaba"
    subiendo la ayuda: cada semana mas facil. Sin ayuda (0) = peso corporal."""
    if df is None or df.empty or not asist or "ejercicio" not in df:
        return df
    from ejercicios_db import nombre_canonico
    canon = df["ejercicio"].map(lambda x: str(nombre_canonico(x)))
    m = canon.map(_norm).isin(asist)
    if not m.any():
        return df
    d = df.copy()
    ayuda = pd.to_numeric(d.loc[m, "peso_kg"], errors="coerce").fillna(0)
    d.loc[m, "peso_kg"] = (peso_corporal - ayuda).clip(lower=1.0)
    d.loc[m, "ejercicio"] = canon[m]
    if "tonelaje_serie" in d and "reps_hechas" in d:
        d.loc[m, "tonelaje_serie"] = d.loc[m, "peso_kg"] * pd.to_numeric(d.loc[m, "reps_hechas"], errors="coerce")
    return d


def a_ayuda(filas: list[dict], asist: set[str], peso_corporal: float) -> None:
    """Devuelve (en sitio) la carga real del plan como AYUDA de la maquina.
    Se redondea la ayuda HACIA ARRIBA (mas ayuda = mas seguro) a la placa."""
    import math
    import re
    from ejercicios_db import SUFIJO_ASISTIDA
    paso = float(_cfg().get("paso_asistencia_kg") or 5)
    for f in filas:
        if _norm(f["ejercicio"]) not in asist or not f.get("tecnica"):
            continue
        f["ejercicio"] = f"{f['ejercicio']}{SUFIJO_ASISTIDA}"
        nota = f.get("notas") or ""
        nota = re.sub(r"Anterior: ([\d.]+) kg",
                      lambda mm: f"Anterior: ayuda {max(0.0, peso_corporal - float(mm.group(1))):g} kg", nota)
        real = f.get("peso_sugerido")
        if real and float(real) > 0:
            ayuda = max(0.0, math.ceil((peso_corporal - float(real)) / paso - 1e-9) * paso)
            f["peso_sugerido"] = ayuda
            if ayuda == 0:
                nota = f"SIN AYUDA: ya puedes hacerlas libres. {nota}"
        f["notas"] = (f"ASISTIDA: el peso es la AYUDA de la maquina (menos kg = mas dificil). "
                      f"{nota}").strip()[:255]


def paso_carga(ejercicio: str, peso: float | None = None) -> float:
    """Salto REAL de carga desde `peso` (kg del valor registrado):
    - barra 2.5 (1.25 por lado); maquina / polea 2.5;
    - mancuernas (se registra la SUMA de las dos; a una mano, una sola): hasta la
      siguiente mancuerna que HAY en el gym (config mancuernas_kg). Sin lista, de
      1 en 1 kg por mano hasta 10 y de 2.5 despues. Sin esto unas laterales de
      5 kg en total "subian un escalon" a 10 (+100%) en el simulador."""
    if barra_de(ejercicio):
        return 2.5
    if _es_asistida(ejercicio):
        # la ayuda va de placa en placa: subir la carga real = quitar una placa
        return float(_cfg().get("paso_asistencia_kg") or 5)
    if _es_liga(ejercicio):
        combos = combinaciones_ligas_kg()
        if combos:
            actual = peso or 0.0
            arriba = [c for c in combos if c > actual + 1e-6]
            if arriba:
                return round(arriba[0] - actual, 2)
            return round(combos[-1] - combos[-2], 2) if len(combos) > 1 else 4.5
        return 4.5
    if "mancuerna" in _norm(ejercicio):
        manos = _manos(ejercicio)
        lista = _mancuernas()
        if lista:
            # desde lo que REALMENTE usaste (no redondeado a la mancuerna mas
            # cercana): con 12 kg registrados la siguiente es 12.5, no 15 (+25%)
            actual = (peso or 0.0) / manos
            arriba = [m for m in lista if m > actual + 1e-6]
            if arriba:
                return round(manos * (arriba[0] - actual), 2)
            return manos * ((lista[-1] - lista[-2]) if len(lista) > 1 else 5.0)
        una = (peso or 0) / manos
        return manos * (1.0 if una and una < 10 else 2.5)
    return 2.5


# RPE objetivo con el que el modelo prescribe la carga para el TOPE del rango.
# Coincide con lo que pide la app (Top Set "RPE 8-9", resto "RPE 7-8 · deja 2-3")
# y sube a lo largo del mesociclo (S1 base -> S4 pico), como la proximidad al
# fallo creciente de RP / Juggernaut. El deload (S5) no pasa por el modelo.
RPE_TOP_SET = {1: 8.0, 2: 8.5, 3: 8.5, 4: 9.0}
RPE_VOLUMEN = 8.0


def rpe_objetivo(tecnica: str | None, semana: int) -> float:
    if _es(tecnica, "top set"):
        return RPE_TOP_SET.get(semana, 8.5)
    return RPE_VOLUMEN


# ---- Reglas de progresion por bloque ----
def _es(tec: str | None, *claves: str) -> bool:
    t = _norm(tec or "")
    return any(c in t for c in claves)


def peso_top_set(fila: Fila, lp, mes_best, micro, semana, estancado) -> float | None:
    if lp is None:
        return fila.peso_base
    peso, reps, rpe = lp
    if estancado and rpe >= 9:
        return redondear(peso * 0.9)  # deload reactivo (Ley II)
    if reps >= (fila.reps_max or 8) and rpe <= 9:
        nuevo = peso + micro          # rango completado -> sube la carga
    elif reps < (fila.reps_min or 1):
        nuevo = peso * 0.95           # no llego al rango -> baja 5%
    else:
        nuevo = peso                  # dentro del rango -> progresa en reps (doble progresion)
    # S4 pico: intentar superar el mejor del mes SOLO si el rendimiento reciente
    # lo respalda (rango completo con RPE <= 8). Un PR forzado por calendario
    # con fatiga acumulada es riesgo de lesion, no sobrecarga progresiva.
    if semana == 4 and reps >= (fila.reps_max or 8) and rpe <= 8:
        nuevo = max(nuevo, (mes_best or peso) + micro)
    return redondear(nuevo)


def peso_volumen(fila: Fila, lp, micro) -> float | None:
    if lp is None:
        return fila.peso_base
    peso, reps, rpe = lp
    if peso <= 0:
        return fila.peso_base  # peso corporal: progresa por reps, no por carga
    if reps >= (fila.reps_max or 12) and rpe <= 8:
        return redondear(peso + micro)
    if fila.reps_min and reps < fila.reps_min:
        # no llego al minimo del rango: -5%. Antes el peso se quedaba IGUAL para
        # siempre (solo existia la regla de subir) y el ejercicio quedaba atascado
        # en una carga que no se podia hacer en el rango
        return redondear(peso * 0.95)
    return redondear(peso)


# ── Progresion con ligas ─────────────────────────────────────────────────────
# Un tubo de 10 lb es un escalon enorme: de 10 a 20 lb la carga se DUPLICA. La
# doble progresion de siempre ("cerraste el rango -> +1 escalon") mandaba de 20
# laterales con 10 lb a 15-20 con 20 lb, por encima del 1RM estimado. Aqui manda
# cuantas reps saldrian con el tubo siguiente; mientras no alcancen, se progresa
# en reps con el mismo (Chaves 2024: reps o carga, mismas ganancias; Lopez 2021:
# la hipertrofia no depende de la carga si la serie llega cerca del fallo).
REPS_PISO_LIGA = 8        # menos que esto con el tubo nuevo: todavia no toca
REPS_LARGAS_LIGA = 25     # desde aqui basta con que el siguiente deje en 8+
REPS_TOPE_LIGA = 30       # mas largo ya es resistencia: toca tensar la liga


def carga_liga(ejercicio: str, lp: tuple, modelo, rpe_obj: float, reps_min: int, reps_max: int,
               umbral: float = 8) -> tuple[float, int, int, str]:
    """(peso, reps_min, reps_max, nota) de un ejercicio con liga, desde la ultima
    marca `lp` = (peso, reps, rpe). `umbral`: RPE hasta el que la serie cuenta como
    ganada (8; 9 en el Top Set)."""
    import entrenador as _ent
    combos = combinaciones_ligas_kg() or [cargable(ejercicio, lp[0]) or lp[0]]
    reps, rpe = int(lp[1] or 0), float(lp[2] or 8)
    tubo = min(combos, key=lambda c: (abs(c - lp[0]), c))
    est = modelo.estado(ejercicio)
    if est is not None and modelo.rpe_ok:
        e1rm = est.tendencia
    else:
        e1rm = tubo / _ent.pct_1rm(max(1, reps) + max(0.0, 10 - rpe) + (modelo.sesgo if rpe < 10 else 0.0))

    def saldrian(c: float) -> float:
        return _ent.reps_con(e1rm, c, rpe_obj, modelo.sesgo)

    piso = min(REPS_PISO_LIGA, reps_min)
    arriba = [c for c in combos if c > tubo + 1e-6]
    if arriba and reps >= piso:
        exige = piso if reps >= REPS_LARGAS_LIGA else reps_min
        # como mucho un tubo mas, o +30 % si ya cargas varios (el tope de siempre)
        tope = max(arriba[0], tubo * (1 + _ent.SUBIDA_MAX_FIABLE))
        caben = [c for c in arriba if c <= tope + 1e-6 and saldrian(c) >= exige]
        if caben:
            r = saldrian(caben[-1])
            rango = (reps_min, reps_max) if r >= reps_min else (piso, max(piso + 4, int(r) + 2))
            return caben[-1], *rango, f"Ya puedes con {texto_tubos(caben[-1])}: te saldrian unas {min(int(r), REPS_TOPE_LIGA)} reps."
    if reps < piso:
        menos = [c for c in combos if c < tubo - 1e-6]
        if menos:
            caben = [c for c in menos if saldrian(c) >= reps_min]
            return (caben[-1] if caben else menos[-1]), reps_min, reps_max, "Un tubo menos para volver al rango."
        return tubo, piso, reps_max, "Es tu tubo mas ligero: acerca el anclaje o pisa mas cerrado para aflojarla."
    if reps < reps_min:                      # recien cambiado de tubo: subir reps poco a poco
        return tubo, max(piso, reps), max(reps + 4, piso + 4), ""
    ganada = rpe <= umbral
    # +2 reps, mas las que sobraron hasta el RPE objetivo (a RPE 5 sobran 3)
    mas = 2 + int(max(0.0, umbral - rpe)) if ganada else 0
    tope_reps = max(reps_max, min(REPS_TOPE_LIGA, reps + mas))
    if ganada and reps >= REPS_TOPE_LIGA:
        return tubo, max(reps_min, REPS_LARGAS_LIGA), REPS_TOPE_LIGA, (
            "Tope de reps con este tubo y el siguiente aun es demasiado: tensala mas "
            "(pisa mas abierto o alejate un paso del anclaje).")
    nota = ""
    if ganada and tope_reps > reps_max and arriba:
        nota = f"Mismo tubo y mas reps: con {texto_tubos(arriba[0])} aun te quedarias corto."
    return tubo, (reps_min if tope_reps == reps_max else max(reps_min, tope_reps - 5)), tope_reps, nota


def nota_semana(semana: int) -> str:
    return {
        1: "S1: establece tu base, no al maximo absoluto.",
        2: "S2: rotacion Bloque B + supera el Top Set de la semana pasada.",
        3: "S3: supera los registros de S1.",
        4: "S4 PICO: intenta superar tus Top Sets del mes SOLO si llegas con el rango completo y RPE <= 8.",
        5: "S5 DELOAD: mismo peso, 50% volumen, sin Bloque C ni series al fallo. Recuperacion.",
    }[semana]


# ── Peso de PARTIDA para un ejercicio sin historial ──────────────────────────
# Convencion del usuario: las MANCUERNAS se registran como PESO TOTAL de las dos.
# Conversion de carga entre equipos dentro del MISMO patron de movimiento. Maquina
# y polea solo desde la misma clase de equipo: sus palancas no son comparables
# con el peso libre ni entre si de forma fiable.
_RATIO_EQUIPO: dict[tuple[str, str], float] = {
    ("barra", "barra"): 1.0,
    ("mancuerna", "mancuerna"): 1.0,
    ("barra", "mancuerna"): 0.8,    # dos mancuernas suman ~80% de la barra (estabilizacion)
    ("mancuerna", "barra"): 1.15,
    ("polea", "polea"): 1.0,
    ("maquina", "maquina"): 1.0,
    ("liga", "liga"): 1.0,
    ("polea", "liga"): 0.55,        # semilla conservadora hacia tubos equivalentes
    ("mancuerna", "liga"): 0.65,
    ("barra", "liga"): 0.50,
    ("maquina", "liga"): 0.45,
}
# La estimacion apunta a una 1a sesion a RPE 6-7: quedarse corto se corrige solo
# la semana siguiente (doble progresion); pasarse, no.
MARGEN_ESTIMACION = 0.85


def estimar_peso(nombre: str, familia: str, ultima: dict, modelo=None,
                 reps_obj: int | None = None) -> tuple[float, str] | None:
    """Peso de partida para un ejercicio SIN historial, desde un analogo que si
    lo tiene (mismo patron, equipo convertible). None si no hay base fiable.

    Sin esto, mas de la mitad de los ejercicios de cada semana salian sin peso
    (54% en el ciclo 0, 63% en el 2): la rotacion del mesociclo, que existe para
    evitar el tedio, dejaba cada vez mas casillas en blanco a un principiante que
    es justo quien peor elige un peso de partida. Si hay varios analogos se toma
    el MAS BAJO (conservador)."""
    import ejercicios_db as _db
    por_norm = {_norm(e.nombre): e for e in _db.EJERCICIOS}
    ej = por_norm.get(_norm(nombre))
    if ej is None or ej.equipo == "peso_corporal":
        return None
    def _compuesto(e) -> bool:          # entra en Bloque A/B = multiarticular
        return any(x in e.bloques for x in ("A", "B"))
    # el MISMO ejercicio con otro tipo de serie (p. ej. prensa hecha como serie
    # normal y ahora toca de Top Set): su 1RM estimado vale mas que un analogo.
    # Antes se saltaba y la prensa del Top Set salia sin peso teniendo historial.
    propio = modelo.estado(ej.nombre) if modelo is not None else None
    if propio is not None and reps_obj:
        from entrenador import carga_para
        est = redondear(carga_para(propio.tendencia * MARGEN_ESTIMACION, reps_obj, 7.0))
        if est > 0:
            return est, "tus otras series de este ejercicio"
    candidatos: list[tuple[int, float, str]] = []
    for (n_norm, fam), lp in ultima.items():
        an = por_norm.get(n_norm)
        if an is None or an.nombre == ej.nombre or an.patron != ej.patron:
            continue
        # compuesto solo desde compuesto: comparten patron pero no orden de carga
        # (una prensa mueve varias veces lo que una extension de cuadriceps)
        if _compuesto(an) != _compuesto(ej):
            continue
        # una bisagra con carga ESPINAL solo desde otra: estimarla desde un hip
        # thrust (que en avanzados puede doblarla) es pasarse justo donde mas duele
        if _db.es_axial(ej) and not _db.es_axial(an):
            continue
        ratio = _RATIO_EQUIPO.get((an.equipo, ej.equipo))
        if ratio is None or not lp or not lp[0] or lp[0] <= 0:
            continue
        # a una mano se registra UNA mancuerna; bilateral, la suma de las dos
        una_ej, una_an = "1 mano" in ej.nombre.lower(), "1 mano" in an.nombre.lower()
        if una_ej != una_an:
            ratio *= 0.55 if una_ej else 1.8
        prioridad = 0 if fam == familia else 1   # top set desde top set, etc.
        base = lp[0] * ratio * MARGEN_ESTIMACION
        # con el modelo de fuerza: desde el 1RM estimado del analogo y para las
        # reps de ESTE ejercicio (su ultimo peso era para OTRO rango: un top set
        # de 6-8 copiado a un ejercicio de 12-15 salia imposible, y al reves, ligero)
        est_an = modelo.estado(an.nombre) if modelo is not None else None
        if est_an is not None and reps_obj:
            from entrenador import carga_para
            base = carga_para(est_an.tendencia * ratio * MARGEN_ESTIMACION, reps_obj, 7.0)
            prioridad = 0
        candidatos.append((prioridad, base, an.nombre))
    if not candidatos:
        return None
    mejor_prio = min(c[0] for c in candidatos)
    _, est, origen = min((c for c in candidatos if c[0] == mejor_prio), key=lambda c: c[1])
    # nunca por debajo de la barra vacia: una barra olimpica pesa 20 kg y una
    # EZ unos 10 (sin esto salia un press cerrado de 12.5 kg)
    if ej.equipo == "barra":
        est = max(est, 10.0 if "EZ" in ej.nombre else 20.0)
    est = redondear(est)
    return (est, origen) if est > 0 else None


def generar_filas(df: pd.DataFrame, semana_inicio: str, semana: int,
                  plan: list[Fila] | None = None,
                  reingreso: bool | int = False,
                  duracion_min: int | None = None,
                  ajustes: dict[str, int] | None = None,
                  dolor: dict[str, int] | None = None,
                  avisos: list[str] | None = None,
                  hoy: date | None = None,
                  preferencias: dict[str, str] | None = None,
                  ritmo: float = 1.0,
                  personal: dict[str, int] | None = None) -> list[dict]:
    """reingreso: 0/False normal, 1 = primera semana de vuelta (todas las
    series, el peso que tocaria -10%, sin fallo), 2 = segunda (-5%, sin
    fallo). Ver fase_reingreso().
    ajustes/dolor: la encuesta de la sesion (feedback.py): series por musculo y
    sesiones con dolor articular por ejercicio. Los avisos se anaden a `avisos`.
    personal: series por musculo que el motor aprendio de tus ciclos (aprendizaje.py)."""
    import feedback as _fb
    _avisos = avisos if avisos is not None else []
    # MAQUINA ASISTIDA: el historial guarda la AYUDA; el motor trabaja con la
    # carga REAL (peso corporal - ayuda) y al final devuelve la ayuda
    _asist, _pc = asistidas()
    df = a_carga_real(df, _asist, _pc)
    ultima, record, estancados = ultimas_y_records(df, hoy=date.fromisoformat(semana_inicio))
    # el "entrenador": 1RM estimado por ejercicio con RPE (ver entrenador.py)
    import cardio as _cardio
    import entrenador as _ent
    import prueba_ligas as _prueba
    # hoy: hasta donde mira el modelo. Por defecto el lunes de la semana (plan
    # semanal); la replanificacion diaria pasa el dia en curso
    modelo = _ent.ModeloFuerza(df, hoy or date.fromisoformat(semana_inicio), peso_corporal=_pc)
    if modelo.estados:
        # estancamiento REAL (e1RM sin mejorar 3 semanas) en vez de "tonelaje
        # semanal", que cambia solo con cambiar el numero de series
        _est = modelo.estancados()
        estancados = {k for k in ultima if k[0] in _est} | {
            k for k in estancados if modelo.estado(k[0]) is None}
    filas: list[dict] = []
    calibrados: set[tuple[str]] = set()
    top_del_dia: dict[tuple[int, str], float | None] = {}
    _fase = int(reingreso or 0)  # True -> 1, asi los llamadores antiguos siguen valiendo

    # plan base segun la config del usuario (enfoque/split/prioridades)
    if plan is None:
        plan = obtener_plan()
    # "Usar siempre" de la app: primero tus preferencias...
    plan, _pref = _fb.aplicar_preferencias(plan, preferencias or {}, permitido=_se_puede)
    _avisos.extend(_pref)
    # ...y el dolor articular repetido cambia el ejercicio SIEMPRE (tambien en deload)
    plan, _cambios = _fb.sustituir_por_dolor(plan, dolor or {}, permitido=_se_puede)
    _avisos.extend(_cambios)

    # semana efectiva para la logica de progresion: deload (S5) usa S4 como referencia
    semana_prog = min(semana, 4)
    # perfil con cuidados (cuidados.py): su plan ya viene medido, no se le agrega volumen ni se recorta
    _plan_suave = any(_cuid.es_suave(f.tecnica) for f in plan)

    for f in plan:
        # ── Filtrar por semana especifica del ejercicio ──────────────────────
        if f.semanas is not None and semana_prog not in f.semanas:
            continue

        # ── S5 Deload: omitir Bloque C completo ─────────────────────────────
        if semana == 5 and "C -" in f.bloque:
            continue

        micro = microcarga(f.ejercicio)
        clave = (_norm(f.ejercicio), _familia(f.tecnica))
        lp = ultima.get(clave)
        peso = None
        nota = f.notas
        tecnica_out = f.tecnica
        _suave = _cuid.es_suave(f.tecnica)
        if _suave and semana == 5:
            nota = f"Semana ligera: 1 serie. {nota or ''}".strip()

        # S5 Deload: cero series al fallo. Las tecnicas de intensidad se
        # sustituyen por trabajo tradicional lejos del fallo (RIR 3-4).
        # El reingreso (las 2 semanas) tampoco lleva fallo: conserva TODAS las
        # series, asi que lo que se suaviza es el esfuerzo y la carga.
        if (semana == 5 or _fase) and _es(f.tecnica, "amrap", "rest", "drop"):
            tecnica_out = "Tradicional"
            nota = ("S5 DELOAD: sin fallo, deja 3-4 reps en reserva." if semana == 5
                    else "REINGRESO: sin fallo todavia, deja 2-3 reps en reserva.")

        marca = marca_anterior(lp) if semana != 5 else ""

        if _es(f.tecnica, "top set"):
            if semana == 5:
                # Deload: mantener peso de la ultima sesion, sin progresion
                peso = redondear(lp[0]) if lp else f.peso_base
            else:
                peso = peso_top_set(f, lp, record.get(clave), micro, semana_prog, clave in estancados)
            _nota_plan = f.notas or ""
            if semana == 5 or _fase == 1:
                # ahi la carga baja a proposito: "supera el Top Set" se contradecia
                _nota_plan = _nota_plan.replace("Supera el Top Set de la semana pasada.", "")
            nota = re.sub(r"\s+", " ", f"{marca} {_nota_plan} {nota_semana(semana)}").strip()
            if peso is None:
                _est = estimar_peso(f.ejercicio, clave[1], ultima, modelo, f.reps_max)
                if _est:
                    peso, origen = _est
                    nota = f"Peso ESTIMADO desde {origen}: primera vez con este ejercicio. Empieza dejando 3-4 reps en reserva y ajusta. {nota or ''}".strip()
            top_del_dia[(f.dia, _norm(f.ejercicio))] = cargable(f.ejercicio, peso)  # el back-off sale del peso que de verdad se carga

        elif _es(f.tecnica, "back-off", "back off"):
            ts = top_del_dia.get((f.dia, _norm(f.ejercicio)))
            if ts and _es_lastre(f.ejercicio):
                bo_lastre = (_pc + ts) * 0.85 - _pc
                peso = redondear(bo_lastre) if bo_lastre >= 1.25 else None
            else:
                peso = redondear(ts * 0.8) if ts else (lp[0] if lp else f.peso_base)

        elif _es(f.tecnica, "tradicional", "amrap", "drop", "rest-pause", "rest pause", "superserie"):
            peso = _cuid.siguiente_peso(lp, f, semana) if _suave else peso_volumen(f, lp, micro)
            if marca:
                nota = f"{marca} {nota or ''}".strip()
            if peso is None:
                _est = estimar_peso(f.ejercicio, clave[1], ultima, modelo, f.reps_max)
                if _est:
                    peso, origen = _est
                    nota = f"Peso ESTIMADO desde {origen}: primera vez con este ejercicio. Empieza dejando 3-4 reps en reserva y ajusta. {nota or ''}".strip()
                elif _suave:
                    nota = _cuid.nota_primera_vez(nota)

        else:
            peso = f.peso_base  # cardio / descanso / farmer's carry

        # ── EL ENTRENADOR: carga exacta para el tope del rango al RPE objetivo ─
        # Sustituye a la regla fija (+2.5 al cerrar el rango) cuando hay datos:
        # converge en 1-2 sesiones desde una carga mal estimada, baja si no se
        # llega al rango, y el Back-off sale del 1RM real y no de "80% del Top
        # Set" (con mas reps que el Top Set, el 80% dejaba 8-10 reps en reserva).
        # El deload (S5) no pasa por aqui: ahi la carga baja a proposito. El
        # reingreso SI: el modelo ve todo tu historial reciente (no solo la ultima
        # serie de ese tipo, que puede ser de hace meses) y luego se le quita el
        # 10 % o el 5 %.
        _liga_reps = None
        _con_marca = bool(_es_liga(f.ejercicio) and lp and lp[0] and lp[0] > 0 and f.reps_max and f.tecnica)
        if _con_marca and semana == 5:
            peso = cargable(f.ejercicio, lp[0])           # descarga: los mismos tubos
        elif _con_marca:
            peso, _rmin, _rmax, _nl = carga_liga(
                f.ejercicio, lp, modelo, rpe_objetivo(f.tecnica, semana_prog), f.reps_min or 8, f.reps_max,
                umbral=9 if _es(f.tecnica, "top set") else 8)
            _liga_reps = (_rmin, _rmax)
            if _nl:
                nota = f"{_nl} {nota or ''}".strip()
        if _con_marca:
            if _es(f.tecnica, "top set"):
                top_del_dia[(f.dia, _norm(f.ejercicio))] = peso
            elif _es(f.tecnica, "back-off", "back off"):
                _ts = top_del_dia.get((f.dia, _norm(f.ejercicio)))
                if _ts and peso > _ts:
                    peso, _liga_reps = _ts, None
        _tiene_lastre_prev = (_es_lastre(f.ejercicio) and modelo.estado(f.ejercicio) is not None
                              and ((lp and (lp[0] or 0) > 0) or top_del_dia.get((f.dia, _norm(f.ejercicio)))))
        if (not _con_marca and not _suave and semana != 5 and ((peso and peso > 0) or _tiene_lastre_prev) and f.tecnica and f.reps_max
                and _es(f.tecnica, "top set", "back-off", "back off", "tradicional", "amrap",
                        "drop", "rest-pause", "rest pause", "superserie")):
            _ult = lp[0] if lp and lp[0] and lp[0] > 0 else None
            # fallo grave (ni la mitad del minimo, p. ej. 0 reps): el peso estaba
            # muy mal estimado y se permite bajar hasta -30% de una vez
            _grave = bool(lp) and lp[1] < (f.reps_min or 1) / 2
            _res = modelo.carga(f.ejercicio, f.reps_max, rpe_objetivo(f.tecnica, semana_prog),
                                _ult, paso_carga(f.ejercicio, _ult or peso or 2.5), minimo=barra_de(f.ejercicio) or 0.0,
                                bajada_max=_ent.BAJADA_MAX_FALLO if _grave else _ent.BAJADA_MAX,
                                abajo=lambda x, _e=f.ejercicio: cargable_abajo(_e, x),
                                arriba=lambda x, _e=f.ejercicio: cargable_arriba(_e, x),
                                reps_min=f.reps_min)
            if _res:
                if _res[0] <= 0 and _es_lastre(f.ejercicio):
                    _ganada = bool(lp) and lp[1] >= f.reps_max and lp[2] <= (9 if _es(f.tecnica, "top set") else 8)
                    if _ult and _ganada:
                        peso = cargable(f.ejercicio, _ult + paso_carga(f.ejercicio, _ult))
                    else:
                        peso = None
                        if _es(f.tecnica, "back-off", "back off"):
                            nota = f"Sin lastre en Back-off para llegar a {f.reps_min}-{f.reps_max} reps. {nota or ''}".strip()
                else:
                    # El modelo nunca CONTRADICE a la doble progresion:
                    #  - subida GANADA (tope del rango a RPE razonable): al menos un
                    #    escalon real; el modelo puede subir mas, no menos.
                    #  - no llego al MINIMO: nunca sube; el modelo puede bajar mas.
                    #  - entre medias manda el modelo.
                    # La regla de S4 "superar el mejor peso del mes" NO entra aqui: el
                    # mejor peso del mes podia ser uno con el que solo salio 1 rep
                    # (simulador: +43% de golpe). El pico de S4 ya lo da el RPE 9.
                    _ganada = bool(lp) and lp[1] >= f.reps_max and lp[2] <= (9 if _es(f.tecnica, "top set") else 8)
                    _fallida = bool(lp) and lp[1] < (f.reps_min or 1)
                    if _ult and _ganada:
                        peso = max(_res[0], cargable(f.ejercicio, _ult + paso_carga(f.ejercicio, _ult)))
                    elif _ult and _fallida:
                        peso = min(_res[0], _ult)
                    elif _ult and _res[0] < _ult and lp[2] <= rpe_objetivo(f.tecnica, semana_prog):
                        # dentro del rango y SIN pasarse del RPE: no hay evidencia para
                        # bajar. El modelo promedia sesiones y va por detras de quien
                        # progresa rapido (simulador, principiante: bajaba sin motivo)
                        peso = _ult
                    else:
                        peso = _res[0]
                if _es(f.tecnica, "top set"):
                    top_del_dia[(f.dia, _norm(f.ejercicio))] = peso
                elif _es(f.tecnica, "back-off", "back off") and peso:
                    # el back-off lleva MAS reps que el Top Set: nunca puede pesar mas
                    # (la subida "ganada" de su propia doble progresion lo llevaba
                    # al mismo peso que el Top Set: remo 15 kg en 6-8 y en 8-12)
                    _ts = top_del_dia.get((f.dia, _norm(f.ejercicio)))
                    if _ts and peso > _ts:
                        peso = _ts

        # ── SERIE DE CALIBRACION ─────────────────────────────────────────────
        # Si el modelo no sabe tu fuerza aqui (ejercicio nuevo o la ultima vez te
        # sobraban 5+ reps), la ultima serie es una prueba: todas las reps que
        # puedas dejando 1-2 en reserva. Una serie asi informa mas que diez
        # faciles (es el "rep-out" de RTS / Juggernaut). Solo una vez por
        # ejercicio y semana, nunca en deload/reingreso/S4, ni en tecnicas que ya
        # van al fallo.
        if (semana in (1, 2, 3) and not _fase and not _suave and peso and peso > 0 and f.reps_max
                and _es(f.tecnica, "top set", "back-off", "back off", "tradicional", "superserie")
                and (f.ejercicio, ) not in calibrados and modelo.necesita_calibrar(f.ejercicio)):
            calibrados.add((f.ejercicio, ))
            nota = (f"{_ent.NOTA_CALIBRAR} en la ULTIMA serie haz todas las reps que puedas "
                    f"dejando 1-2 en reserva y anota el RPE real (el motor ajusta tu peso con eso). "
                    f"{'En la S4 repites con estos tubos para comparar. ' if semana == 1 and _es_liga(f.ejercicio) and _es(f.tecnica, 'top set') else ''}"
                    f"{nota or ''}").strip()

        # ── POR QUE no subio la carga ────────────────────────────────────────
        # Cerrar el rango con RPE alto bloquea la progresion (peso_volumen exige
        # RPE <= 8; el Top Set, <= 9). Antes el peso se quedaba igual EN SILENCIO
        # y no habia forma de saber que la causa era el propio esfuerzo: uno
        # entrena mas duro para progresar y eso es justo lo que lo impide.
        # No se avisa en deload ni en reingreso: ahi la carga baja a proposito.
        if (semana != 5 and not _fase and lp and f.tecnica and f.reps_max and not _con_marca
                and not _es(f.tecnica, "back-off", "back off")
                and f.bloque not in ("Cardio", "Descanso")):
            umbral = 9 if _es(f.tecnica, "top set") else 8
            if _suave:
                if lp[2] > _cuid.RPE_SUBE:
                    nota = f"La vez pasada te costó (RPE {lp[2]:.0f}): mismo peso o menos, hasta que te sobren 4. {nota or ''}".strip()
            elif lp[1] >= f.reps_max and lp[2] > umbral:
                nota = (f"Cerraste el rango a RPE {lp[2]:.0f}: la carga no sube "
                        f"hasta que lo cierres a RPE {umbral} o menos "
                        f"(deja 2-3 reps en reserva). {nota or ''}").strip()

        # ── Peso corporal / core: progresion por repeticiones ───────────────
        # Sin carga externa la unica sobrecarga es hacer mas reps: si el rango
        # se completo lejos del fallo, el rango objetivo sube (hasta 30 reps;
        # despues, lastre).
        reps_min_out, reps_max_out = _liga_reps or (f.reps_min, f.reps_max)

        # ── Cardio de carrera y cuerda: sale de lo que ya corriste (cardio.py) ──
        if f.bloque == "Cardio":
            _c = _cardio.prescribir(f.ejercicio, semana, df,
                                    date.fromisoformat(semana_inicio) + timedelta(days=int(f.dia) - 1), _cfg())
            if _c:
                reps_min_out, reps_max_out, nota = _c

        # ── Prueba S1 vs S4 con el mismo tubo (prueba_ligas.py) ──────────────
        if semana == 4 and not _fase and _es_liga(f.ejercicio) and peso and _es(f.tecnica, "top set", "back-off", "back off"):
            _m1 = _prueba.marca_s1(df, f.ejercicio, date.fromisoformat(semana_inicio))
            _top = top_del_dia.get((f.dia, _norm(f.ejercicio)))
            _toca = _m1 and _top and (abs(_m1["peso"] - _top) < 0.3 if _es(f.tecnica, "top set") else _m1["peso"] < _top - 0.3)
            if _toca:
                peso = _m1["peso"]
                reps_min_out, reps_max_out = max(REPS_PISO_LIGA, _m1["reps"]), max(REPS_PISO_LIGA + 4, min(REPS_TOPE_LIGA, _m1["reps"] + 6))
                nota = (f"PRUEBA con el tubo de la S1 ({texto_tubos(peso)}): ahi hiciste {_m1['reps']} a RPE {_m1['rpe']:.0f}. "
                        f"En la ultima serie haz todas las que puedas dejando 1-2. {nota or ''}").strip()
        if (semana != 5 and not _suave and lp and (lp[0] or 0) <= 0 and not peso and f.reps_max
                and f.bloque not in ("Cardio", "Descanso")
                and lp[1] >= f.reps_max and lp[2] <= 8):
            delta = min(lp[1] - f.reps_max + 1, max(0, 30 - f.reps_max))
            if delta > 0:
                reps_min_out = (f.reps_min or 0) + delta
                reps_max_out = f.reps_max + delta
                nota = f"Sube el objetivo: {reps_min_out}-{reps_max_out} reps. {nota or ''}".strip()

        # ── REINGRESO en RAMPA de CARGA: fase 1 = -10%, fase 2 = -5% ────────
        # Las SERIES no se tocan: tras 1-3 semanas sin entrenar la fuerza y el
        # musculo apenas se pierden (Bosquet et al. 2013: la fuerza se mantiene
        # hasta ~3 semanas) y se recuperan rapido. Lo que se readapta es el
        # tejido conectivo y las agujetas, y eso se cuida con la carga y dejando
        # reps en reserva, no quitando series. Antes la 1a semana bajaba a 1
        # serie por ejercicio y sin Bloque C: la vuelta se sentia vacia.
        if _fase and peso and peso > 0:
            factor, pct = (0.9, 10) if _fase == 1 else (0.95, 5)
            bajada = f"-{pct}% de carga"
            # HACIA ABAJO a lo que se puede cargar: con la mancuerna "mas cercana"
            # 40 kg -10% = 36 volvia a 40 (de 15 a 20 por mano) y la bajada se perdia.
            # En peso corporal con lastre el descuento se aplica sobre la MASA TOTAL
            # (cuerpo + lastre), no solo sobre el disco colgado.
            if _es_lastre(f.ejercicio):
                nuevo_lastre = (_pc + peso) * factor - _pc
                peso = cargable_abajo(f.ejercicio, redondear(nuevo_lastre)) if nuevo_lastre >= 1.25 else None
            elif _es_liga(f.ejercicio):
                # el escalon de un tubo es enorme: redondear hacia abajo convertia
                # el -10 % en -50 % (20 -> 10 lb). Aqui si va la mas CERCANA; si es
                # el mismo tubo, la bajada la ponen las reps en reserva.
                antes = cargable(f.ejercicio, peso)          # lo que tocaria, ya en tubos reales
                peso = cargable(f.ejercicio, antes * factor)
                if peso == antes:
                    bajada = "mismos tubos (quitar uno seria bajar de mas)"
            else:
                peso = cargable_abajo(f.ejercicio, redondear(peso * factor))
            sig = ("Mismas series, deja 2-3 reps en reserva." if _fase == 1
                   else "Ultima semana suave: la proxima ya es normal.")
            nota = f"REINGRESO: {bajada}. {sig} {nota or ''}".strip()[:255]

        # ── Volumen: solo el deload baja a 1 serie (y ya quito el Bloque C) ─
        if semana == 5 and "C -" not in f.bloque and f.tecnica:
            series_real = 1
        else:
            series_real = f.series

        peso = cargable(f.ejercicio, peso)
        if peso and _es_lastre(f.ejercicio) and _en_casa():
            peso = 0.0
            nota = f"En casa sin discos: progresa con reps y bajando en 3 s. {nota or ''}".strip()

        filas.append(
            {
                "semana_inicio": semana_inicio,
                "dia_semana": f.dia,
                "nombre_dia": f.nombre_dia,
                "bloque": f.bloque,
                "orden": f.orden,
                "ejercicio": f.ejercicio,
                "tecnica": tecnica_out,
                "series_objetivo": series_real,
                "reps_min": reps_min_out,
                "reps_max": reps_max_out,
                "descanso_seg": f.descanso,
                "peso_sugerido": peso,
                "notas": nota[:255] if nota else nota,  # plan_rutina.notas VARCHAR(255)
            }
        )

    # Volumen autorregulado por la encuesta. En deload y reingreso no se suman
    # ni quitan series (ahi manda la seguridad), pero el aviso de dolor si va.
    _ajustes = ajustes if (semana != 5 and not _fase) else {}
    _personal = personal if (semana != 5 and not _fase) else {}
    if _plan_suave:          # la encuesta puede quitarle series, nunca sumarle
        _ajustes, _personal = ({m: k for m, k in (x or {}).items() if k < 0} for x in (_ajustes, _personal))
    _avisos.extend(_fb.aplicar_ajustes(filas, _ajustes or {}, dolor or {}, _personal))

    # Recortar volumen para que la sesion entre en la duracion objetivo
    # La duracion viaja con el plan. Si no se pasa, se lee de la config (el caso
    # de produccion, donde plan y duracion salen de la misma config). Antes se
    # leia SIEMPRE de la config global: un plan generado para 90 min se recortaba
    # con los 75 del usuario sin que el llamador lo supiera.
    if duracion_min is None:
        from config_usuario import cargar_config
        duracion_min = int(cargar_config().get("duracion_min", 90))
    if _asist:
        a_ayuda(filas, _asist, _pc)
    if _plan_suave:
        return filas
    # ritmo: cuanto duran tus sesiones REALES contra el estimado (reloj.py); 1.0
    # sin reloj. 1.2 = tardas 20 % mas: se recorta como si tuvieras 80/1.2 min
    filas = _recortar_duracion(filas, int(duracion_min), ritmo=ritmo, personal=_personal)
    # ...y el tiempo que SOBRA va a los grupos cortos de volumen. No en la
    # descarga (bajar volumen es su objetivo) ni en la 1a semana de vuelta, ni
    # si tu RPE no informa (siempre el mismo numero): sin esa senal el motor no
    # sabe si te recuperas del volumen extra (simulador: con RPE fijo en 8 las
    # series imposibles subian de 6 % a 10 %).
    if semana != 5 and _fase != 1 and modelo.rpe_ok:
        _rellenar_duracion(filas, int(duracion_min), ajustes=_ajustes, dolor=dolor, ritmo=ritmo, personal=_personal)
    return _ordenar_por_anclaje(filas)


def _anclaje(ejercicio: str) -> str | None:
    """A que altura va la liga en la puerta (None: no usa la puerta). Las tobilleras van abajo."""
    m = re.search(r"\((?:Anclaje (Alto|Medio|Bajo)|(Tobillera))\)", ejercicio)
    return (m.group(1) or "Bajo") if m else None


def _ordenar_por_anclaje(filas: list[dict]) -> list[dict]:
    """Ordena los aislamientos (Bloque C) de cada dia para mover menos el anclaje de
    la puerta. Los Bloques A y B no se tocan (ahi el orden SI importa), una
    superserie viaja junta y el antebrazo se queda al final (cansa el agarre)."""
    import itertools
    from ejercicios_db import ANTEBRAZO
    for dia in {f["dia_semana"] for f in filas}:
        del_dia = sorted((f for f in filas if f["dia_semana"] == dia), key=lambda f: f["orden"])
        if not any(_es_liga(f["ejercicio"]) for f in del_dia):
            continue
        c = [f for f in del_dia if (f["bloque"] or "").startswith("C -")]
        grupos: list[list[dict]] = []
        for f in c:
            ss = "superserie" in _norm(f["tecnica"] or "")
            if grupos and (grupos[-1][-1]["ejercicio"] == f["ejercicio"]
                           or (ss and "superserie" in _norm(grupos[-1][-1]["tecnica"] or "") and len({x["ejercicio"] for x in grupos[-1]}) < 2)):
                grupos[-1].append(f)
            else:
                grupos.append([f])
        def _ante(g: list[dict]) -> bool:
            ej = _catalogo().get(_norm(g[0]["ejercicio"]))
            return ej is not None and ej.patron == ANTEBRAZO
        mover, fijos = [g for g in grupos if not _ante(g)], [g for g in grupos if _ante(g)]
        if not 2 <= len(mover) <= 6:
            continue
        antes = [_anclaje(f["ejercicio"]) for f in del_dia if f not in c and not (f["bloque"] or "").startswith("C") ]
        previo = next((a for a in reversed(antes) if a), None)

        def cambios(orden) -> int:
            n, actual = 0, previo
            for i in orden:
                for f in mover[i]:
                    a = _anclaje(f["ejercicio"])
                    if a and a != actual:
                        n, actual = n + (actual is not None), a
            return n
        # el orden del generador gana los empates (permutations va en orden lexicografico)
        mejor = min(itertools.permutations(range(len(mover))), key=cambios)
        if cambios(mejor) < cambios(range(len(mover))):
            huecos = sorted(f["orden"] for f in c)
            for f, o in zip([f for i in mejor for f in mover[i]] + [f for g in fijos for f in g], huecos):
                f["orden"] = o
    filas.sort(key=lambda f: (f["dia_semana"], f["orden"]))
    return filas


# Tope duro de ejercicios (movimientos) de pesas por dia: cambiar de maquina
# tambien cuesta. Lo que decide es el TIEMPO estimado (ver _minutos_dia).
_CAP_MOVIMIENTOS = {60: 6, 75: 8, 80: 9, 90: 10, 120: 12}

# Relleno del tiempo que sobra (ver _rellenar_duracion)
RELLENO_MAX_DIA = 3        # una sesion crece como mucho 3 series (lo mismo que la encuesta)
RELLENO_MAX_FILA = 2       # un ejercicio crece como mucho +2 series...
RELLENO_TOPE_SERIES = 4    # ...y nunca pasa de 4 series
CALENTAMIENTO_MIN = 10       # general + series de aproximacion
CAMBIO_MIN = 1.0             # preparar la siguiente maquina / barra


def _es_bloque_pesas(bloque: str | None) -> bool:
    """Bloque A/B/C de pesas. Por PREFIJO ("A - ", "B - ", "C - "): mirar solo la
    primera letra confundia "Cardio" y "Core" con el Bloque C."""
    return (bloque or "")[:4] in ("A - ", "B - ", "C - ")


def _minutos_serie(f: dict) -> float:
    """Una serie = ~45 s de trabajo + su descanso (la misma cuenta del barrido)."""
    return float(f.get("series_objetivo") or 0) * ((f.get("descanso_seg") or 90) + 45) / 60


def _minutos_dia(fdia: list[dict], quitar: set[str]) -> float:
    pesas = [f for f in fdia if _es_bloque_pesas(f["bloque"]) and f["ejercicio"] not in quitar]
    movs = {f["ejercicio"] for f in pesas}
    return sum(_minutos_serie(f) for f in pesas) + CALENTAMIENTO_MIN + CAMBIO_MIN * len(movs)


def _recortar_duracion(filas: list[dict], duracion_min: int,
                       prioridades: list[str] | None = None,
                       ritmo: float = 1.0, personal: dict[str, int] | None = None) -> list[dict]:
    """Ajusta cada dia a la duracion objetivo quitando Bloque C (aislamiento).

    Antes se cortaba "desde el final de la lista" con un tope de ejercicios, sin
    mirar nada mas: con 75 min las elevaciones laterales extra de la prioridad
    "hombros" quedaban al final y se cortaban TODAS las semanas, mientras
    sobrevivian accesorios de grupos ya pasados de volumen. Ahora:
      - se corta mientras el dia pase del tiempo estimado o del tope de ejercicios;
      - se quita primero lo que MENOS aporta por minuto: el valor de cada serie
        depende de cuanto volumen semanal lleva ya ese grupo frente a sus
        landmarks (volumen.valor_marginal) y vale doble si es tu prioridad;
      - la superserie se quita completa o nada, y la de brazos (biceps+triceps)
        no se quita: suele ser el unico trabajo directo de brazos del dia."""
    import volumen as vol
    if prioridades is None:
        from config_usuario import cargar_config
        prioridades = cargar_config().get("prioridades") or []
    pri = {g for p in prioridades for g in vol.PRIORIDAD_A_GRUPOS.get(p, [])}
    import aprendizaje as _apr
    tuyo = _apr.por_grupo(personal)          # tus rangos, corridos lo que aprendio de ti
    cap = _CAP_MOVIMIENTOS.get(duracion_min, 10)
    por_dia: dict[int, list[dict]] = {}
    for f in filas:
        por_dia.setdefault(f["dia_semana"], []).append(f)
    semana = vol.series_de_filas([f for f in filas if _es_bloque_pesas(f["bloque"]) and f["tecnica"]])

    # unidades que se pueden quitar: Bloque C; los miembros seguidos de una superserie van juntos
    unidades: list[tuple[int, list[str]]] = []
    for dia, fdia in por_dia.items():
        es_super = {f["ejercicio"] for f in fdia if (f["tecnica"] or "") == "Superserie"}
        vistos: list[str] = []
        for f in fdia:
            if (f["bloque"] or "").startswith("C -") and f["ejercicio"] not in vistos:
                vistos.append(f["ejercicio"])
        actual: list[list[str]] = []
        for m in vistos:
            if m in es_super and actual and actual[-1][0] in es_super:
                actual[-1].append(m)
            else:
                actual.append([m])
        for u in actual:
            if not (len(u) > 1 and all(m in es_super for m in u)):   # la superserie de brazos se queda
                unidades.append((dia, u))

    def aporte(dia: int, unidad: list[str]) -> dict[str, float]:
        out: dict[str, float] = {}
        for f in por_dia[dia]:
            if f["ejercicio"] in unidad and f["tecnica"]:
                for g, v in vol.aporte_por_grupo(f["ejercicio"], float(f["series_objetivo"] or 0)).items():
                    out[g] = out.get(g, 0.0) + v
        return out

    def valor_por_minuto(dia: int, unidad: list[str]) -> float:
        ap = aporte(dia, unidad)
        valor = sum(v * (2.0 if g in pri else 1.0) * vol.valor_marginal(g, semana[g] - v - tuyo.get(g, 0)) for g, v in ap.items())
        minutos = sum(_minutos_serie(f) for f in por_dia[dia] if f["ejercicio"] in unidad) + CAMBIO_MIN * len(unidad)
        return valor / max(minutos, 0.5)

    quitar: dict[int, set[str]] = {d: set() for d in por_dia}

    def movimientos(dia: int) -> int:
        es_super = {f["ejercicio"] for f in por_dia[dia] if (f["tecnica"] or "") == "Superserie"}
        movs = {f["ejercicio"] for f in por_dia[dia] if _es_bloque_pesas(f["bloque"])} - quitar[dia]
        # la superserie cuesta el tiempo de UN ejercicio (rondas de 60 s): cuenta 1 para el tope
        return len(movs) - max(0, len(movs & es_super) - 1)

    while True:
        largos = {d for d in por_dia
                  if _minutos_dia(por_dia[d], quitar[d]) * ritmo > duracion_min or movimientos(d) > cap}
        candidatas = [(d, u) for d, u in unidades if d in largos and not set(u) <= quitar[d]]
        if not candidatas:
            break
        d, u = min(candidatas, key=lambda x: valor_por_minuto(*x))
        for g, v in aporte(d, u).items():
            semana[g] -= v
        quitar[d].update(u)

    # Y aunque sobre tiempo: un aislamiento que SOLO suma a grupos ya pasados de su
    # MRV no se programa (fatiga sin estimulo extra). Pasaba con gluteo: hip thrust +
    # patada + abduccion + aduccion ademas de sentadilla y peso muerto.
    def solo_sobre_mrv(dia: int, unidad: list[str]) -> bool:
        ap = aporte(dia, unidad)
        return bool(ap) and all(semana[g] > vol.LANDMARKS[g][3] + 1e-9 for g in ap)

    while True:
        negativas = [(d, u) for d, u in unidades if not set(u) <= quitar[d] and solo_sobre_mrv(d, u)]
        if not negativas:
            break
        d, u = min(negativas, key=lambda x: valor_por_minuto(*x))
        for g, v in aporte(d, u).items():
            semana[g] -= v
        quitar[d].update(u)

    return [f for f in filas if f["ejercicio"] not in quitar.get(f["dia_semana"], set())]


def _rellenar_duracion(filas: list[dict], duracion_min: int,
                       prioridades: list[str] | None = None,
                       ajustes: dict[str, int] | None = None,
                       dolor: dict[str, int] | None = None,
                       ritmo: float = 1.0, personal: dict[str, int] | None = None) -> None:
    """El espejo de _recortar_duracion: si la sesion sale mas corta que tu
    duracion, el tiempo que sobra va a series de AISLAMIENTO (Bloque C) de los
    grupos que van cortos de volumen. Modifica `filas` en sitio.

    Antes la duracion solo recortaba: con PPL la sesion de recomposicion sale de
    ~60-70 min y, sin el basquet, la pantorrilla quedaba en 4 series/semana
    (debajo de su MEV, 8) aunque sobraban 10-20 minutos por sesion. Reglas:
      - se suma la serie que MAS vale por minuto (volumen.valor_marginal, doble si
        es tu prioridad), y solo si va CORTO (bajo el inicio de su MAV) o es tu
        prioridad: dentro del rango ya no hace falta;
      - ninguna suma lleva un grupo por encima de su MAV alto (el tope del rango
        productivo): el relleno nunca mete volumen basura;
      - antes que nada, los musculos bajo su MEV (aunque no sean tu prioridad);
      - solo aislamientos del Bloque C (en S3-S4 tambien con Rest-Pause o Drop Set);
        la superserie sube en pareja, +1 ronda a cada uno;
      - nada a un musculo que en la encuesta dijiste que no recuperas ni a un
        ejercicio que te dolio;
      - topes: +3 series por sesion (como la encuesta), +2 por ejercicio y 4
        series como maximo."""
    import ejercicios_db as _db
    import volumen as vol
    if prioridades is None:
        from config_usuario import cargar_config
        prioridades = cargar_config().get("prioridades") or []
    pri = {g for p in prioridades for g in vol.PRIORIDAD_A_GRUPOS.get(p, [])}
    cat = {_norm(e.nombre): e for e in _db.EJERCICIOS}
    # ni lo que no recuperas ni lo que en tus ciclos anteriores iba mejor con menos
    no_recupera = {m for m, k in [*(ajustes or {}).items(), *(personal or {}).items()] if k < 0}
    import aprendizaje as _apr
    tuyo = _apr.por_grupo(personal)
    duele = {m for m, k in (dolor or {}).items() if k > 0}

    por_dia: dict[int, list[dict]] = {}
    for f in filas:
        por_dia.setdefault(f["dia_semana"], []).append(f)
    semana = vol.series_de_filas([f for f in filas if _es_bloque_pesas(f["bloque"]) and f["tecnica"]])

    def candidata_individual(f: dict) -> bool:
        e = cat.get(_norm(_db.nombre_canonico(f["ejercicio"])))
        return ((f["bloque"] or "").startswith("C -")
                and _es(f["tecnica"], "tradicional", "rest-pause", "rest pause", "drop")
                and f.get("reps_max") and e is not None and e.musculo not in no_recupera
                and _norm(f["ejercicio"]) not in duele)

    def candidata_super(f: dict) -> bool:
        e = cat.get(_norm(_db.nombre_canonico(f["ejercicio"])))
        return ((f["bloque"] or "").startswith("C -") and (f["tecnica"] or "") == "Superserie"
                and f.get("reps_max") and e is not None and e.musculo not in no_recupera
                and _norm(f["ejercicio"]) not in duele)

    cand = [f for f in filas if candidata_individual(f)]
    pares_super: list[tuple[dict, dict]] = []
    for fdia in por_dia.values():
        ss = [f for f in fdia if candidata_super(f)]
        for i in range(0, len(ss) - 1, 2):
            pares_super.append((ss[i], ss[i + 1]))
    todos_cand = cand + [f for par in pares_super for f in par]
    base = {id(f): int(float(f["series_objetivo"] or 0)) for f in todos_cand}
    extra_dia: dict[int, int] = {}

    def valor(f: dict) -> float:
        ap = vol.aporte_por_grupo(f["ejercicio"], 1.0)
        if not ap or any(semana[g] + v > vol.LANDMARKS[g][2] + tuyo.get(g, 0) + 1e-9 for g, v in ap.items()):
            return 0.0
        return sum(v * (2.0 if g in pri else 1.0) * vol.valor_marginal(g, semana[g] - tuyo.get(g, 0)) for g, v in ap.items())

    def bajo_mev(f: dict) -> bool:
        """El musculo principal del ejercicio aun no llega a su minimo semanal."""
        ap = vol.aporte_por_grupo(f["ejercicio"], 1.0)
        return any(v >= 1.0 and semana[g] < vol.LANDMARKS[g][0] for g, v in ap.items())

    while True:
        # (va bajo su minimo, valor por minuto): primero TODOS los musculos a su
        # MEV y despues tus prioridades. Al reves, una prioridad que ya iba bien
        # se llevaba las series y la pantorrilla se quedaba corta.
        opciones: list[tuple[tuple[bool, float], list[dict]]] = []
        for f in cand:
            d, s = f["dia_semana"], int(float(f["series_objetivo"] or 0))
            una = _minutos_serie({**f, "series_objetivo": 1})
            if (s >= RELLENO_TOPE_SERIES or s - base[id(f)] >= RELLENO_MAX_FILA
                    or extra_dia.get(d, 0) >= RELLENO_MAX_DIA
                    or (_minutos_dia(por_dia[d], set()) + una) * ritmo > duracion_min):
                continue
            v = valor(f)
            if v >= 2.0:      # solo lo que va CORTO (bajo el inicio de su MAV) o es tu prioridad
                opciones.append(((bajo_mev(f), v / una), [f]))
        for f1, f2 in pares_super:
            d = f1["dia_semana"]
            s1, s2 = int(float(f1["series_objetivo"] or 0)), int(float(f2["series_objetivo"] or 0))
            mins_par = _minutos_serie({**f1, "series_objetivo": 1}) + _minutos_serie({**f2, "series_objetivo": 1})
            if (max(s1, s2) >= RELLENO_TOPE_SERIES
                    or s1 - base[id(f1)] >= RELLENO_MAX_FILA or s2 - base[id(f2)] >= RELLENO_MAX_FILA
                    or extra_dia.get(d, 0) + 2 > RELLENO_MAX_DIA
                    or (_minutos_dia(por_dia[d], set()) + mins_par) * ritmo > duracion_min):
                continue
            v1, v2 = valor(f1), valor(f2)
            # La superserie sube en pareja (+1 ronda a ambos): exige que al menos uno
            # sea prioridad o vaya corto (v >= 2.0) y que ninguno pase su MAV alto (v > 0).
            if v1 > 0 and v2 > 0 and (v1 >= 2.0 or v2 >= 2.0):
                opciones.append(((bajo_mev(f1) or bajo_mev(f2), (v1 + v2) / mins_par), [f1, f2]))
        if not opciones:
            break
        _, elegidas = max(opciones, key=lambda x: x[0])
        for f in elegidas:
            f["series_objetivo"] = int(float(f["series_objetivo"])) + 1
            extra_dia[f["dia_semana"]] = extra_dia.get(f["dia_semana"], 0) + 1
            for g, v in vol.aporte_por_grupo(f["ejercicio"], 1.0).items():
                semana[g] += v

    for f in todos_cand:
        n = int(f["series_objetivo"]) - base[id(f)]
        if n > 0:
            ap = vol.aporte_por_grupo(f["ejercicio"], 1.0)
            grupo = max(ap, key=ap.get).lower() if ap else "este musculo"
            txt = f"+{n} serie{'s' if n > 1 else ''}: te sobra tiempo y {grupo} va corto de volumen."
            f["notas"] = f"{txt} {f['notas'] or ''}".strip()[:255]


def sincronizar_plan(sesion: requests.Session, base_url: str, token: str, semana_inicio: str, filas: list[dict],
                     solo_dias: list[int] | None = None) -> None:
    """solo_dias: reemplaza solo esos dias de la semana (los demas quedan igual en el servidor)."""
    payload = {"semana_inicio": semana_inicio, "rutina": filas}
    if solo_dias:
        payload["solo_dias"] = sorted(set(int(d) for d in solo_dias))
    r = sesion.post(
        f"{base_url}/actualizar_plan.php",
        json=payload,
        headers={"X-API-Token": token},
        timeout=60,
    )
    r.raise_for_status()
    print(r.json())


def decidir_semana(historial: pd.DataFrame, objetivo: date, inicio: date,
                   encuesta: pd.DataFrame | None = None,
                   dias_gym: int | None = None,
                   reloj: pd.DataFrame | None = None) -> tuple[int, int, list[str]]:
    """Semana del mesociclo que toca de verdad, tras aplicar las reglas de seguridad.

    Devuelve (semana, fase_reingreso, avisos). Es la UNICA fuente de esta decision:
    antes main() la tenia en linea y el dashboard (_tabla_plan) la reimplementaba
    sin la rampa de reingreso ni el deload reactivo, asi que tras una pausa o con
    fatiga alta el dashboard mostraba un plan DISTINTO del que se subia al
    telefono. Cualquier regla nueva se anade aqui y la ven los dos."""
    historial = sanear_historial(historial)
    avisos: list[str] = []
    # el ciclo avanza con semanas ENTRENADAS (ver estado_ciclo)
    if dias_gym is None:
        dias_gym = dias_gym_plan()
    semana, _, _, no_contaron = estado_ciclo(historial, objetivo, inicio, dias_gym)
    pasada = objetivo - timedelta(days=objetivo.weekday() + 7)
    if no_contaron and no_contaron[-1][0] == pasada:
        hechas = no_contaron[-1][1]
        avisos.append(f"CICLO EN PAUSA: la semana pasada hiciste {hechas} de {dias_gym} sesiones de gym. "
                      f"Repites la S{semana} en vez de avanzar: la progresion se gana entrenando.")
    # Reingreso tras una pausa larga: TODAS las series; se suaviza la carga y el
    # esfuerzo (sin fallo). El ciclo ya volvio a S1 (inicio_tras_pausa).
    reingreso = fase_reingreso(historial, objetivo)
    if reingreso == 1:
        gap = dias_desde_ultimo(historial, objetivo)
        _gap = f"{gap} dias desde el ultimo entreno. " if gap and gap > 0 else ""
        avisos.append(f"REINGRESO 1/2: {_gap}El ciclo vuelve a S1 con TODAS tus series: "
                      "carga -10% y sin fallo (deja 2-3 reps en reserva).")
    elif reingreso == 2:
        avisos.append("REINGRESO 2/2: segunda semana de vuelta (todas las series, carga -5%, "
                      "sin fallo). La proxima ya es normal.")
    # Deload reactivo global: RPE semanal >= 9 dos semanas seguidas. No en el
    # reingreso: esas 2 semanas con datos son de ANTES de la pausa, que ya fue
    # el descanso.
    if semana != 5 and not reingreso and fatiga_global(historial):
        avisos.append("DELOAD REACTIVO: RPE promedio semanal >= 9 las ultimas 2 semanas. "
                      "Se adelanta la semana de descarga.")
        semana = 5
    # Deload por RENDIMIENTO: la mitad o mas de los ejercicios recientes rinden
    # 4%+ por debajo de su tendencia a la vez. Un mal dia afecta a uno o dos;
    # la fatiga acumulada (o el estres de fuera del gym) afecta a todos. No en la
    # S1 (acaba de haber descarga) ni durante un reingreso.
    import entrenador as _ent
    modelo = _ent.ModeloFuerza(historial, objetivo)
    if semana in (2, 3, 4) and not reingreso and modelo.fatiga_por_rendimiento():
        avisos.append("DELOAD POR RENDIMIENTO: la mayoria de tus ejercicios rinde por debajo "
                      "de su tendencia. Se adelanta la descarga para recuperar.")
        semana = 5
    # Deload por BIENESTAR: 3+ dias de la ultima semana sin energia o durmiendo
    # mal (feedback.py, Saw et al. 2016). 2 dias: solo aviso. El reloj (reloj.py)
    # suma sus noches malas (completa de menos de 5 h, o pulso nocturno 5+ lpm
    # sobre tu base); un dia que marcan la encuesta y el reloj cuenta una vez.
    import feedback as _fbk
    import reloj as _rlj
    de_encuesta = _fbk.fechas_malas(encuesta, objetivo)
    de_reloj = _rlj.dias_malos(reloj, objetivo)
    malos = len(de_encuesta | set(de_reloj))
    fuente = ""
    if de_reloj:
        fuente = " (reloj: " + "; ".join(de_reloj[f] for f in sorted(de_reloj)) + ")"
    if semana in (2, 3, 4) and not reingreso and malos >= _fbk.DIAS_MALOS_DELOAD:
        avisos.append(f"DELOAD POR BIENESTAR: {malos} dias de la ultima semana sin energia o "
                      f"durmiendo mal{fuente}. Se adelanta la descarga: el cuerpo pide recuperar.")
        semana = 5
    elif malos >= _fbk.DIAS_MALOS_AVISO:
        avisos.append(f"BIENESTAR: {malos} dias malos esta semana (energia o sueno){fuente}. "
                      "Si sigue asi, la proxima se adelanta la descarga.")
    _sueno = _rlj.aviso_sueno(reloj, objetivo)
    if _sueno:
        avisos.append(_sueno)
    # Avisos de entrenador (no cambian el plan)
    if not modelo.rpe_ok:
        avisos.append("RPE: casi todas tus series tienen el MISMO RPE. Si no lo cambias, el motor "
                      "no sabe si te sobran reps y progresa a ciegas (solo por repeticiones).")
    return semana, reingreso, avisos


def inicio_configurado(cfg: dict | None = None) -> date | None:
    """Lunes de la S1 del mesociclo: el que reiniciaste desde el dashboard
    (`mes_inicio` en la config, que tambien ve la nube) o MES_INICIO del .env."""
    if cfg is None:
        from config_usuario import cargar_config
        cfg = cargar_config()
    for v in (cfg.get("mes_inicio"), os.getenv("MES_INICIO")):
        try:
            return date.fromisoformat(str(v))
        except (TypeError, ValueError):
            continue
    return None


def volumen_aprendido(historial: pd.DataFrame, objetivo: date, inicio: date | None,
                      encuesta: pd.DataFrame | None = None, cfg: dict | None = None) -> dict:
    """aprendizaje.aprender con el historial tal como lo baja el servidor."""
    import aprendizaje as _apr
    import entrenador as _ent
    if cfg is None:
        from config_usuario import cargar_config
        cfg = cargar_config()
    h = sanear_historial(historial)
    if h is None or h.empty:
        return {}
    asist, pc = asistidas()
    h = a_carga_real(h, asist, pc)
    return _apr.aprender(h, _ent.ModeloFuerza(h, objetivo, peso_corporal=pc), objetivo, inicio=inicio,
                         dias_gym=dias_gym_plan(cfg), encuesta=encuesta, enfoque=cfg.get("enfoque"))


def tramo_cambio_media_semana(historial: pd.DataFrame, lunes: date, cfg_actual: dict,
                              ajustes: dict | None = None, dolor: dict | None = None,
                              preferencias: dict | None = None, ritmo: float = 1.0) -> tuple[int | None, list[dict]]:
    """Si un cambio_programado entra A MITAD de la semana `lunes` (ej. el sabado
    26-dic en una semana de gym que empezo el 21), devuelve (dia_de_corte, filas)
    SOLO de los dias nuevos, ya con la config nueva. (None, []) si no hay cambio
    a media semana.

    Corte en sabado con Upper/Lower: el sabado es Pierna (fresca tras el empuje
    del viernes) y el domingo Cardio Zona 2 + core, para llegar con el torso
    descansado al lunes S1 (Torso A)."""
    from config_usuario import _fecha_iso, cambio_en_ventana, config_para_fecha
    from generador import generar_plan
    fin_sem = lunes + timedelta(days=6)
    dia_corte, cfg_nueva = None, None
    for d_idx in range(2, 8):  # Mar..Dom; si entra el lunes ya es toda la semana
        f_dia = lunes + timedelta(days=d_idx - 1)
        c = cambio_en_ventana(cfg_actual, f_dia)
        desde = _fecha_iso(c.get("desde")) if c else None
        if c and desde and lunes < desde <= fin_sem and f_dia >= desde:
            dia_corte, cfg_nueva = d_idx, config_para_fecha(f_dia, cfg_actual)
            break
    if dia_corte is None or cfg_nueva is None:
        return None, []
    with config_fija(cfg_nueva):
        filas_nuevas = generar_filas(
            historial, lunes.isoformat(), 1, plan=generar_plan(cfg_nueva, ciclo=0),
            duracion_min=int(cfg_nueva.get("duracion_min") or 90),
            ajustes=ajustes, dolor=dolor, preferencias=preferencias, ritmo=ritmo,
        )
    por_dia: dict[int, list[dict]] = {}
    for f in filas_nuevas:
        por_dia.setdefault(int(f["dia_semana"]), []).append(dict(f))
    tramo: list[dict] = []
    if dia_corte == 6 and cfg_nueva.get("split") == "upper_lower":
        for f in por_dia.get(5) or por_dia.get(7) or []:      # Pierna A
            tramo.append({**f, "dia_semana": 6, "nombre_dia": "Pierna con Ligas (Inicio)"})
        for f in por_dia.get(4) or por_dia.get(2) or []:      # Cardio Zona 2 + core
            tramo.append({**f, "dia_semana": 7})
    else:
        for d_idx in range(dia_corte, 8):
            tramo.extend(por_dia.get(d_idx, []))
    tramo.sort(key=lambda x: (int(x["dia_semana"]), int(x["orden"])))
    return dia_corte, tramo


def fusionar_cambio_media_semana(filas_base: list[dict], historial: pd.DataFrame,
                                 lunes: date, cfg_actual: dict,
                                 ajustes: dict | None = None, dolor: dict | None = None,
                                 preferencias: dict | None = None, ritmo: float = 1.0,
                                 filas_subidas: list[dict] | None = None) -> list[dict]:
    """La semana completa: los dias ANTES del cambio tal cual y los demas con la
    config nueva. `filas_subidas` (lo que ya tiene el servidor de esa semana)
    manda sobre `filas_base`: si la config nueva ya se aplico en disco, regenerar
    esos dias los haria con la config nueva y cambiaria lo ya entrenado."""
    corte, tramo = tramo_cambio_media_semana(historial, lunes, cfg_actual, ajustes=ajustes, dolor=dolor,
                                             preferencias=preferencias, ritmo=ritmo)
    if corte is None:
        return filas_base
    previas = filas_subidas if filas_subidas is not None else filas_base
    res = [dict(f) for f in previas if int(f["dia_semana"]) < corte] + tramo
    res.sort(key=lambda x: (int(x["dia_semana"]), int(x["orden"])))
    return res


def subir_tramo_cambio(lunes: date) -> int:
    """Para la semana EN CURSO: sube solo los dias nuevos del cambio programado
    (con solo_dias) y deja intactos los demas en el servidor, con sus mismos id.
    DRY_RUN=1 solo muestra lo que subiria."""
    import feedback as fbk
    from config_usuario import cargar_config as _cc
    base_url, token = api_config()
    sesion = sesion_infinityfree(base_url)
    historial = descargar_historial(sesion, base_url, token)
    encuesta = fbk.descargar_feedback(sesion, base_url, token, dias=DIAS_ENCUESTA)
    ajustes, dolor = fbk.ajustes_para(encuesta, lunes, inicio_configurado() or lunes, historial=historial)
    corte, tramo = tramo_cambio_media_semana(historial, lunes, _cc(), ajustes=ajustes, dolor=dolor)
    if corte is None:
        print(f"La semana {lunes.isoformat()} no tiene un cambio a media semana: nada que subir.")
        return 0
    dias = sorted({int(f["dia_semana"]) for f in tramo})
    print(f"Semana {lunes.isoformat()}: el cambio entra el dia {corte}; se suben solo los dias {dias} ({len(tramo)} filas).")
    for f in tramo:
        if f["tecnica"] or f["bloque"] in ("Cardio", "Core"):
            tubos = f" [{texto_tubos(f['peso_sugerido'])}]" if f["peso_sugerido"] and _es_liga(f["ejercicio"]) else ""
            print(f"  D{f['dia_semana']} {f['nombre_dia']} | {f['bloque']} | {f['ejercicio']} ({f['tecnica']}) "
                  f"{f['series_objetivo']}x{f['reps_min']}-{f['reps_max']} {f['peso_sugerido']} kg{tubos}")
    if os.getenv("DRY_RUN"):
        print("DRY_RUN: no se envio nada al servidor.")
        return 0
    sincronizar_plan(sesion, base_url, token, lunes.isoformat(), tramo, solo_dias=dias)
    return 0


def main() -> None:
    objetivo = (
        date.fromisoformat(os.environ["SEMANA_SIGUIENTE"])
        if os.getenv("SEMANA_SIGUIENTE")
        else lunes_objetivo()
    )
    # La semana se planea con la config que rige ESA semana (cambios programados
    # incluidos) pero solo en memoria: el cambio se guarda en el disco el dia que
    # entra (exportar_local, a diario). Antes se guardaba al planear: un
    # "Recalcular" el miercoles para la semana siguiente lo activaba dias antes.
    from config_usuario import config_para_fecha, vista
    cfg_activa = config_para_fecha(objetivo)
    if cfg_activa.get("enfoque") != config_para_fecha(date.today()).get("enfoque"):
        print(f"CAMBIO PROGRAMADO: la semana {objetivo.isoformat()} ya va con {cfg_activa.get('enfoque')}.")
    with vista(cfg_activa), config_fija(cfg_activa):
        _main_semana(objetivo, cfg_activa)


def _main_semana(objetivo: date, cfg_activa: dict) -> None:
    base_url, token = api_config()
    inicio = inicio_configurado(cfg_activa) or objetivo
    semana = semana_mesociclo(objetivo, inicio)
    semana_inicio = objetivo.isoformat()

    sesion = sesion_infinityfree(base_url)
    historial = descargar_historial(sesion, base_url, token)

    # encuesta de la sesion (volumen por musculo) y bienestar diario
    import feedback as fbk
    encuesta = fbk.descargar_feedback(sesion, base_url, token, dias=DIAS_ENCUESTA)

    # el reloj (Amazfit via Salud, reloj.py): noches malas para la recuperacion,
    # duracion real de la sesion y entrenos sin anotar. Sin datos: plan igual
    import reloj as rlj
    _rel = rlj.descargar(sesion, base_url, token)
    reloj_dias, reloj_entrenos = _rel if _rel is not None else (None, None)

    # reingreso, deloads reactivos y por bienestar: ver decidir_semana()
    semana, reingreso, avisos = decidir_semana(historial, objetivo, inicio, encuesta, reloj=reloj_dias)
    from config_usuario import cargar_config as _cfg
    duracion = int(_cfg().get("duracion_min", 90))
    ritmo, n_ritmo = rlj.ritmo_sesiones(reloj_entrenos, historial, objetivo)
    sin_anotar = rlj.entrenos_sin_anotar(reloj_entrenos, historial, objetivo)
    avisos += [a for a in (rlj.aviso_ritmo(ritmo, n_ritmo, duracion), rlj.aviso_sin_anotar(sin_anotar)) if a]
    for a in avisos:
        print(a)

    ajustes, dolor = fbk.ajustes_para(encuesta, objetivo, inicio, historial=historial)

    # cuantas series te funcionan a ti, segun tus ciclos completos (aprendizaje.py)
    import aprendizaje as apr
    aprendido = volumen_aprendido(historial, objetivo, inicio, encuesta)
    for a in apr.avisos(aprendido):
        print(a)

    # el mesociclo ENTRENADO de la semana objetivo define la rotacion de ejercicios
    avisos_fb: list[str] = []
    preferencias = fbk.descargar_preferencias(sesion, base_url, token)
    filas = generar_filas(historial, semana_inicio, semana,
                          plan=obtener_plan(objetivo, historial=historial, inicio=inicio), reingreso=reingreso,
                          ajustes=ajustes, dolor=dolor, avisos=avisos_fb,
                          preferencias=preferencias, ritmo=ritmo, personal=apr.ajustes(aprendido))
    filas = fusionar_cambio_media_semana(
        filas, historial, objetivo, cfg_activa,
        ajustes=ajustes, dolor=dolor, preferencias=preferencias, ritmo=ritmo,
    )
    for a in avisos_fb:
        print(f"ENCUESTA: {a}")

    tipo = "DELOAD" if semana == 5 else f"S{semana}/4"
    print(f"Semana objetivo {semana_inicio} | Mesociclo: {tipo} | {len(filas)} filas")
    if os.getenv("DRY_RUN"):
        for f in filas:
            if f["tecnica"]:
                print(f"  D{f['dia_semana']} [{f['bloque']}] {f['ejercicio']} ({f['tecnica']}) -> {f['peso_sugerido']} kg x{f['reps_min']}-{f['reps_max']} desc {f['descanso_seg']}s")
        print("DRY_RUN: no se envio nada al servidor.")
        return

    sincronizar_plan(sesion, base_url, token, semana_inicio, filas)
    print(f"Plan de la semana {semana_inicio} ({tipo}) sincronizado.")
    # lo que vio el reloj, al telefono (los avisos de arriba solo salen en consola)
    texto = rlj.texto_telefono(reloj_dias, objetivo, ritmo, n_ritmo, sin_anotar, entrenos=reloj_entrenos)
    if texto:
        try:
            import avisos as _push
            _push.enviar("⌚ Lo que vio tu reloj", texto, etiqueta="reloj")
        except Exception as e:  # noqa: BLE001
            print(f"Aviso del reloj no enviado ({e.__class__.__name__}).")
    # meta de proteina/kcal para la app (con el peso y el enfoque de hoy); si
    # falla, la rutina ya esta subida igual
    import nutricion
    from config_usuario import config_para_fecha as _cpf
    if nutricion.subir_meta(_cpf(date.today())):         # la meta de HOY, no la de la semana planeada
        print("Meta de nutricion actualizada.")
    # menu de la semana (menu.py); un error aqui nunca tumba la rutina
    try:
        import menu
        meta = nutricion.metas(_cfg())
        ya = menu.descargar_menu(objetivo)
        if ya and (ya["meta"].get("kcal"), ya["meta"].get("proteina_min")) == (meta["kcal"], meta["proteina_min"]):
            # rehacer el plan a media semana no te cambia el menu: el super ya esta comprado
            print("Menu de la semana: sigue el que ya tenias.")
        else:
            m = menu.generar_y_publicar(semana_inicio=objetivo, conservar=menu.recetas_de(ya),
                                        ofrecidas=menu.opciones_de(ya))
            print(f"Menu de la semana: listo ({m['variedad']['platillos']} platillos).")
    except Exception as e:  # noqa: BLE001
        print(f"Menu no generado ({e.__class__.__name__}: {e}).")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--tramo-cambio":
        # python planificar.py --tramo-cambio 2026-12-21  (DRY_RUN=1 para solo verlo)
        sys.exit(subir_tramo_cambio(date.fromisoformat(sys.argv[2])))
    main()
