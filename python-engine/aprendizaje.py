"""Cuantas series te funcionan A TI: el motor lo aprende de tus propios ciclos.

Los rangos de volumen (volumen.LANDMARKS) son de poblacion y la respuesta es muy
individual. En gente entrenada, partir del volumen que cada quien ya hacia (+20 %)
dio mas musculo que un volumen estandar (Scarpelli et al. 2022); pero subirlo 30 o
60 % no fue mejor que mantenerlo (seguimiento de 2025). Por eso aqui no se "sube
siempre": se prueba un cambio chico, se compara con el ciclo anterior y, si no
ayudo, se deshace.

Cada ciclo completo (S1-S5) es un experimento, musculo por musculo:
  - cuanto hiciste:         series efectivas por semana, S1 a S4;
  - como te recuperaste:    tu encuesta de esas semanas (agujetas, bombeo, carga). Es la
                            que DECIDE: la encuesta ya sube o baja series dentro del
                            ciclo, pero se borraba al empezar el siguiente;
  - como te fue de fuerza:  % de 1RM por semana comparado con tus DEMAS musculos. Solo
                            FRENA: deshace una subida que no te sirvio.

Por que no decide la fuerza (medido con simulador.py, 2026-12-14): la primera version
movia las series segun si el musculo avanzaba, y acertaba como un volado. En 4 semanas
la fatiga baja la fuerza de TODO a la vez y el ruido (~0.3 %/semana) tapa el efecto de 2
series. La encuesta, en cambio, si separo a quien hacia de mas, lo justo o de menos.

Decision al cerrar el ciclo:
  - no te recuperas                        -> 2 series menos por semana;
  - te recuperas de sobra casi siempre     -> 2 series mas, si aun hay margen;
  - la subida anterior te dejo sin recuperar
    o ese musculo se quedo atras           -> se deshace y no se repite en 2 ciclos;
  - lo demas, o sin encuesta               -> no se toca.

No guarda nada: se recalcula completo a partir del historial, asi que da lo mismo en
la nube (que no conserva archivos) y en la laptop. Con menos de un ciclo completo
devuelve {} y el plan es el de siempre.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta

import pandas as pd

import ejercicios_db as db
import volumen as vol

# musculo principal de ejercicios_db -> grupo de volumen que lo mide
MUSCULO_A_GRUPO: dict[str, str] = {
    "pecho": "Pecho", "dorsales": "Dorsal", "hombros": "Hombro lateral", "biceps": "Bíceps", "triceps": "Tríceps",
    "cuadriceps": "Cuádriceps", "isquios": "Isquios", "gluteos": "Glúteo", "gemelos": "Pantorrilla",
}
NOMBRE: dict[str, str] = {
    "pecho": "Pecho", "dorsales": "Dorsales", "hombros": "Hombros", "biceps": "Bíceps", "triceps": "Tríceps",
    "cuadriceps": "Cuádriceps", "isquios": "Isquios", "gluteos": "Glúteos", "gemelos": "Pantorrillas",
}
PASO = 2                    # series por semana que se prueban de una vez (~10-20 %)
TOPE = 4                    # nunca mas de 4 series lejos del plan base
RESPUESTAS_MIN = 3          # semanas del ciclo con encuesta para decidir
RECUPERA_MAL = -0.4         # media de la encuesta (-1 no te recuperas, +1 te sobra)
RECUPERA_SOBRA = 0.6
CICLOS_SIN_REPETIR = 2      # tras deshacer una subida, cuantos ciclos no se vuelve a intentar
PAUSA_DIAS = 10             # una pausa asi corta el ciclo (como planificar.inicio_tras_pausa)
SESIONES_MIN = 6            # sesiones exigentes del musculo en el ciclo para poder medir


@dataclass
class Ciclo:
    inicio: date
    fin: date                          # lunes siguiente al ciclo
    semanas: list[date] = field(default_factory=list)     # lunes de S1..S4 entrenadas


@dataclass
class Medida:
    inicio: date
    series: float                      # por semana, S1-S4
    avance: float | None               # % de 1RM por semana contra tus demas musculos (None: no alcanza)
    error: float | None
    recuperacion: float | None         # media de la encuesta, -1 a +1; None sin respuestas suficientes
    decision: str


@dataclass
class Aprendido:
    ajuste: int = 0                    # series por semana respecto al plan base
    medidas: list[Medida] = field(default_factory=list)
    causa: str = ""                    # en una frase, para el dashboard y la nota


def ciclos_completos(historial: pd.DataFrame, objetivo: date, inicio: date | None, dias_gym: int) -> list[Ciclo]:
    """Los ciclos S1-S5 que ya cerraste antes de `objetivo`, con las mismas reglas que
    planificar: una semana cuenta con la mitad de tus sesiones (minimo 2), la descarga
    avanza siempre, y una pausa larga o reiniciar el mesociclo empiezan de cero."""
    from planificar import FRACCION_SEMANA_HECHA
    if historial is None or historial.empty:
        return []
    fechas = sorted({d.date() for d in pd.to_datetime(historial["fecha_entreno"]).dropna()})
    tope = objetivo - timedelta(days=objetivo.weekday())
    fechas = [f for f in fechas if f < tope]
    if not fechas:
        return []
    lunes_de = lambda f: f - timedelta(days=f.weekday())  # noqa: E731
    cortes = {lunes_de(fechas[0])} | {lunes_de(b) for a, b in zip(fechas, fechas[1:]) if (b - a).days > PAUSA_DIAS}
    if inicio is not None:
        cortes.add(lunes_de(inicio))
    minimo = max(2, math.ceil(dias_gym * FRACCION_SEMANA_HECHA))
    out: list[Ciclo] = []
    actual: Ciclo | None = None
    lunes = lunes_de(fechas[0])
    while lunes < tope:
        if lunes in cortes or actual is None:
            if actual is not None and len(actual.semanas) == 4:     # lo cortaste en la descarga: ya cuenta
                actual.fin = lunes
                out.append(actual)
            actual = Ciclo(lunes, lunes)
        n = sum(1 for f in fechas if lunes <= f < lunes + timedelta(days=7))
        sig = lunes + timedelta(days=7)
        if len(actual.semanas) == 4:              # la S5 (descarga) avanza siempre
            actual.fin = sig
            # una pausa larga en lugar de la descarga no borra lo que ya hiciste
            out.append(actual)
            actual = None
        elif n >= minimo:
            actual.semanas.append(lunes)
        lunes = sig
    return out


def avance(modelo, musculo: str, ciclo: Ciclo) -> tuple[float, float, int] | None:
    """(% de 1RM por semana, error estandar, sesiones) del musculo en las S1-S4.
    Una sola recta para todos sus ejercicios, cada uno con su propio nivel: asi se
    juntan 10-15 sesiones en vez de mirar un ejercicio suelto, que es puro ruido."""
    nombres = {e.nombre.strip().lower() for e in db.EJERCICIOS if e.musculo == musculo}
    xs, ys, n, k = [], [], 0, 0
    for nombre in nombres:
        est = modelo.estado(nombre)
        pts = [(f, v) for f, v, exigente in (est.serie if est else [])
               if exigente and v > 0 and any(s <= f < s + timedelta(days=7) for s in ciclo.semanas)]
        if len(pts) < 2:
            continue
        t = [(f - ciclo.inicio).days / 7 for f, _ in pts]
        y = [100 * math.log(v) for _, v in pts]
        mt, my = sum(t) / len(t), sum(y) / len(y)
        xs += [a - mt for a in t]
        ys += [b - my for b in y]
        n += len(pts)
        k += 1
    sxx = sum(x * x for x in xs)
    gl = n - k - 1
    if n < SESIONES_MIN or gl < 4 or sxx < 1.0:
        return None
    b = sum(x * y for x, y in zip(xs, ys)) / sxx
    sse = sum((y - b * x) ** 2 for x, y in zip(xs, ys))
    return b, math.sqrt(max(sse / gl, 1e-9) / sxx), n


def _relativo(medidos: dict[str, tuple[float, float, int] | None]) -> dict[str, tuple[float, float] | None]:
    """Cada musculo contra el promedio de los demas: asi se descuenta la fatiga general,
    que en las ultimas semanas del ciclo baja la fuerza de todos por igual."""
    out: dict[str, tuple[float, float] | None] = {}
    for m, x in medidos.items():
        otros = [(b, se) for k, v in medidos.items() if k != m and v for b, se, _ in [v]]
        if x is None or len(otros) < 3:
            out[m] = None
            continue
        pesos = [1 / max(se, 0.1) ** 2 for _, se in otros]
        media = sum(w * b for w, (b, _) in zip(pesos, otros)) / sum(pesos)
        out[m] = (x[0] - media, math.sqrt(x[1] ** 2 + 1 / sum(pesos)))
    return out


def _recuperacion(encuesta: pd.DataFrame | None, musculo: str, ciclo: Ciclo) -> float | None:
    from feedback import _delta_semana
    if encuesta is None or encuesta.empty or "tipo" not in encuesta:
        return None
    e = encuesta[(encuesta["tipo"] == "musculo") & (encuesta["clave"] == musculo)
                 & (encuesta["fecha"] >= pd.Timestamp(ciclo.inicio)) & (encuesta["fecha"] < pd.Timestamp(ciclo.fin))]
    semanas = [_delta_semana(g) for _, g in e.groupby(e["fecha"].dt.to_period("W-SUN"))]
    return sum(semanas) / len(semanas) if len(semanas) >= RESPUESTAS_MIN else None


def _decidir(grupo: str, ajuste: int, memoria: dict, fuerza: tuple[float, float] | None, series: float,
             recup: float | None, deficit: bool) -> tuple[int, str]:
    """(ajuste nuevo, decision). `memoria`: el cambio del ciclo pasado, la fuerza de entonces y la espera."""
    mev, _, _, mrv = vol.LANDMARKS[grupo]
    cambio, antes = memoria.pop("cambio", 0), memoria.pop("fuerza", None)
    espera = memoria["espera"] = max(0, memoria.get("espera", 0) - 1)
    if recup is None:
        return ajuste, "falta encuesta: contéstala al menos 3 semanas del ciclo"
    # la fuerza solo frena: ese musculo se quedo claramente mas atras que los demas tras subirle series
    atras = (cambio > 0 and fuerza is not None and antes is not None
             and fuerza[0] - antes[0] < -1.5 * math.hypot(fuerza[1], antes[1]))
    if cambio > 0 and (recup <= RECUPERA_MAL or atras):
        memoria["espera"] = CICLOS_SIN_REPETIR
        return ajuste - cambio, ("subir no te sirvió (no te recuperabas): se deshace" if recup <= RECUPERA_MAL
                                 else "subir no te sirvió (ese músculo se quedó atrás): se deshace")
    if recup <= RECUPERA_MAL:
        if series - PASO >= mev and ajuste > -TOPE:
            return ajuste - PASO, f"no te recuperas: {PASO} series menos"
        return ajuste, "no te recuperas, pero ya estás en el mínimo: cuida sueño y comida"
    if recup >= RECUPERA_SOBRA:
        if deficit:
            return ajuste, "te recuperas de sobra, pero en definición no se suman series"
        if espera:
            return ajuste, "te recuperas de sobra, pero subir no te sirvió hace poco: se espera"
        if ajuste >= TOPE or series >= mrv - 1:
            return ajuste, "te recuperas de sobra y ya estás en el máximo"
        memoria["cambio"], memoria["fuerza"] = PASO, fuerza
        return ajuste + PASO, f"te recuperas de sobra: {PASO} series más"
    return ajuste, "te recuperas justo: así se queda"


def aprender(historial: pd.DataFrame, modelo, objetivo: date, inicio: date | None = None, dias_gym: int | None = None,
             encuesta: pd.DataFrame | None = None, enfoque: str | None = None) -> dict[str, Aprendido]:
    """{musculo: Aprendido} repasando todos tus ciclos completos en orden. `historial` con
    la carga real (planificar.a_carga_real) y `modelo` el ModeloFuerza de ese historial."""
    if dias_gym is None:
        from planificar import dias_gym_plan
        dias_gym = dias_gym_plan()
    ciclos = ciclos_completos(historial, objetivo, inicio, dias_gym)
    if not ciclos:
        return {}
    por_ciclo = []
    for c in ciclos:
        semanas = [vol.series_por_grupo(historial, s, s + timedelta(days=7)) for s in c.semanas]
        por_ciclo.append({g: sum(s[g] for s in semanas) / len(semanas) for g in vol.GRUPOS})
    # sin un RPE que informe, el 1RM estimado solo mide repeticiones: el freno de fuerza no se usa
    fuerzas = [_relativo({m: avance(modelo, m, c) if modelo.rpe_ok else None for m in MUSCULO_A_GRUPO}) for c in ciclos]
    out: dict[str, Aprendido] = {}
    for musculo, grupo in MUSCULO_A_GRUPO.items():
        a, memoria = Aprendido(), {}
        for c, series, fuerza in zip(ciclos, por_ciclo, fuerzas):
            f = fuerza[musculo]
            recup = _recuperacion(encuesta, musculo, c)
            a.ajuste, decision = _decidir(grupo, a.ajuste, memoria, f, series[grupo], recup, enfoque == "definicion")
            a.medidas.append(Medida(c.inicio, round(series[grupo], 1), None if f is None else round(f[0], 2),
                                    None if f is None else round(f[1], 2), None if recup is None else round(recup, 2), decision))
        a.causa = a.medidas[-1].decision
        out[musculo] = a
    return out


def ajustes(aprendido: dict[str, Aprendido]) -> dict[str, int]:
    """{musculo: series} distintos de 0, para generar_filas."""
    return {m: a.ajuste for m, a in aprendido.items() if a.ajuste}


def por_grupo(personal: dict[str, int] | None) -> dict[str, int]:
    """Lo mismo por grupo de volumen: mueve tus rangos para el recorte y el relleno."""
    return {MUSCULO_A_GRUPO[m]: n for m, n in (personal or {}).items() if m in MUSCULO_A_GRUPO}


def avisos(aprendido: dict[str, Aprendido]) -> list[str]:
    """Lo que cambio al cerrar el ultimo ciclo, para la consola y el telefono."""
    return [f"APRENDIDO: {NOMBRE[m]}, {a.ajuste:+d} series por semana ({a.causa})."
            for m, a in aprendido.items() if a.causa.endswith((f"{PASO} series más", f"{PASO} series menos", "se deshace"))]
