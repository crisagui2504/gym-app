"""Series semanales por musculo, comparadas con los landmarks de volumen.

Cuenta series EFECTIVAS con el mismo perfil de estimulo que usa el generador
(ejercicios_db.ESTIMULOS): un press de banca suma 1 serie de pecho y 0.5 de
triceps y de deltoide anterior. Es el conteo fraccional de Pelland et al. (2024)
—las series indirectas cuentan la mitad—, que predice la hipertrofia mejor que
contar solo el musculo principal o contarlo todo como serie completa.

Dentro de un grupo (pecho = clavicular + esternal) cada serie cuenta UNA vez,
por su submusculo mas estimulado: si se sumaran, un press de banca valdria 1.25
series de pecho.

Landmarks orientativos por semana (Israetel, Hoffmann & Smith 2021, RP):
  MEV = minimo que produce crecimiento, MAV = rango productivo, MRV = maximo
  del que te recuperas. Son de poblacion: tu encuesta (feedback.py) es la que
  ajusta donde estas TU dentro de ese rango.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

import ejercicios_db as db

# grupo visible -> submusculos de ejercicios_db.SUBMUSCULOS
GRUPOS: dict[str, list[str]] = {
    "Pecho":            ["pecho_sup", "pecho_inf"],
    "Dorsal":           ["dorsal"],
    "Espalda alta":     ["espalda_alta"],
    "Hombro frontal":   ["delt_ant"],
    "Hombro lateral":   ["delt_lat"],
    "Hombro posterior": ["delt_post"],
    "Bíceps":           ["biceps"],
    "Tríceps":          ["triceps"],
    "Cuádriceps":       ["cuadriceps"],
    "Isquios":          ["isquios"],
    "Glúteo":           ["gluteo", "gluteo_med"],
    "Pantorrilla":      ["gemelo"],
    "Abdomen":          ["abdomen"],
}

# (MEV, MAV desde, MAV hasta, MRV) en series por semana
LANDMARKS: dict[str, tuple[int, int, int, int]] = {
    "Pecho":            (8, 12, 20, 22),
    "Dorsal":           (8, 12, 20, 25),
    "Espalda alta":     (6, 10, 18, 25),
    "Hombro frontal":   (0, 6, 8, 12),
    "Hombro lateral":   (8, 16, 22, 26),
    "Hombro posterior": (6, 16, 22, 26),
    "Bíceps":           (8, 14, 20, 26),
    "Tríceps":          (6, 10, 14, 18),
    "Cuádriceps":       (8, 12, 18, 20),
    "Isquios":          (6, 10, 16, 20),
    "Glúteo":           (0, 4, 12, 16),
    "Pantorrilla":      (8, 12, 16, 20),
    "Abdomen":          (0, 16, 20, 25),
}

RPE_MIN_EFECTIVA = 6     # por debajo es calentamiento / aproximacion: no cuenta


def _perfiles() -> dict[str, dict[str, float]]:
    return {e.nombre.strip().lower(): db.estimulo_de(e) for e in db.EJERCICIOS}


BONUS_SERIE_EXTENDIDA = 0.5  # Rest-Pause / Drop Set en la serie final = +0.5 serie efectiva


def _es_serie_extendida(tec) -> bool:
    t = str(tec or "").strip().lower()
    return any(k in t for k in ("rest", "drop"))


def series_por_grupo(df: pd.DataFrame, desde: date, hasta: date) -> dict[str, float]:
    """Series efectivas por grupo entre `desde` (incluido) y `hasta` (excluido).

    Las series extendidas al fallo (Rest-Pause / Drop Set en la ultima serie del
    ejercicio) suman +0.5 series efectivas adicionales (Prestes et al. 2019;
    Enes et al. 2021)."""
    out = {g: 0.0 for g in GRUPOS}
    if df.empty:
        return out
    perf = _perfiles()
    d = df[(df["fecha_entreno"] >= pd.Timestamp(desde)) & (df["fecha_entreno"] < pd.Timestamp(hasta))]
    if "rpe" in d:
        d = d[d["rpe"].isna() | (d["rpe"] >= RPE_MIN_EFECTIVA)]
    if d.empty:
        return out
    # Conteo base + bonus de +0.5 por serie final con tecnica Rest-Pause / Drop Set
    bonus_por_ej: dict[str, float] = {}
    if "tecnica" in d:
        if "numero_serie" in d:
            for (_, nombre), grp in d.groupby(["fecha_entreno", "ejercicio"]):
                ult = grp["numero_serie"].max()
                ult_filas = grp[grp["numero_serie"] == ult]
                if not ult_filas.empty and _es_serie_extendida(ult_filas["tecnica"].iloc[0]):
                    k = db.nombre_canonico(str(nombre)).strip().lower()
                    bonus_por_ej[k] = bonus_por_ej.get(k, 0.0) + BONUS_SERIE_EXTENDIDA
        else:
            for (_, nombre), grp in d.groupby(["fecha_entreno", "ejercicio"]):
                if any(_es_serie_extendida(t) for t in grp["tecnica"]):
                    k = db.nombre_canonico(str(nombre)).strip().lower()
                    bonus_por_ej[k] = bonus_por_ej.get(k, 0.0) + BONUS_SERIE_EXTENDIDA
    for nombre, n in d["ejercicio"].value_counts().items():
        k = db.nombre_canonico(str(nombre)).strip().lower()
        est = perf.get(k)
        if not est:
            continue
        total_series = float(n) + bonus_por_ej.pop(k, 0.0)
        for g, subs in GRUPOS.items():
            v = max((est.get(s, 0.0) for s in subs), default=0.0)
            if v:
                out[g] += v * total_series
    return {g: round(v, 1) for g in out for v in (out[g],)}


# Que grupos cubre cada prioridad de la config. "hombros" es sobre todo el
# deltoide LATERAL (y posterior): el frontal ya lo cubren todos los press.
PRIORIDAD_A_GRUPOS: dict[str, list[str]] = {
    "hombros": ["Hombro lateral", "Hombro posterior"],
    "pecho": ["Pecho"],
    "dorsales": ["Dorsal"],
    "espalda": ["Dorsal", "Espalda alta"],
    "cuadriceps": ["Cuádriceps"],
    "gluteos": ["Glúteo"],
    "isquios": ["Isquios"],
    "biceps": ["Bíceps"],
    "triceps": ["Tríceps"],
    "brazos": ["Bíceps", "Tríceps"],
}


def aporte_por_grupo(ejercicio: str, series: float) -> dict[str, float]:
    """Series efectivas por grupo que aporta un ejercicio (conteo fraccional)."""
    est = _perfiles().get(db.nombre_canonico(str(ejercicio)).strip().lower())
    if not est or not series:
        return {}
    out = {}
    for g, subs in GRUPOS.items():
        v = max((est.get(s, 0.0) for s in subs), default=0.0)
        if v:
            out[g] = v * float(series)
    return out


def series_de_filas(filas: list[dict]) -> dict[str, float]:
    """Series efectivas por grupo de un PLAN (filas con ejercicio y series_objetivo)."""
    out = {g: 0.0 for g in GRUPOS}
    for f in filas:
        for g, v in aporte_por_grupo(f.get("ejercicio", ""), float(f.get("series_objetivo") or 0)).items():
            out[g] += v
    return out


def valor_marginal(grupo: str, series: float) -> float:
    """Cuanto vale una serie mas de ese grupo con `series` a la semana: mucho bajo
    el MEV, menos dentro del rango productivo, nada o negativo pasado el MRV
    (dosis-respuesta con rendimientos decrecientes, Pelland et al. 2024)."""
    mev, mav_lo, mav_hi, mrv = LANDMARKS[grupo]
    if series < mev:
        return 3.0
    if series < mav_lo:
        return 2.0
    if series < mav_hi:
        return 1.0
    if series <= mrv:
        return 0.3
    return -1.0


def zona(grupo: str, series: float) -> str:
    mev, mav_lo, mav_hi, mrv = LANDMARKS[grupo]
    if series > mrv:
        return "sobre MRV"
    if series >= mav_lo:
        return "productivo" if series <= mav_hi else "alto"
    if series >= mev:
        return "mínimo"
    return "bajo"


def semanas_recientes(hoy: date) -> tuple[date, date, date]:
    """(lunes de la semana pasada, lunes de esta, lunes de la proxima)."""
    lunes = hoy - timedelta(days=hoy.weekday())
    return lunes - timedelta(days=7), lunes, lunes + timedelta(days=7)
