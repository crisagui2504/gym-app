"""Prueba de reps con el MISMO tubo en la S1 y en la S4.

Los kg de una liga no se comparan con los del gym (la tension depende de cuanto la
estiras y de la marca), asi que el 1RM estimado de antes y el de ahora no dicen si
avanzaste. Lo que si se compara es la misma liga contigo mismo: cuantas reps te
salen con los tubos con los que empezaste.

  S1: la serie de calibracion del Top Set es la marca de partida.
  S4: el plan te pone otra vez ese tubo, en el Top Set o en el Back-off.

Las reps se comparan "al fallo" (reps + las que te quedaban segun el RPE): 12 a RPE 8
y 13 a RPE 9 son lo mismo (14).
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

MARGEN = 2       # +-2 reps es ruido de un dia a otro


def _lunes(f) -> date:
    d = pd.Timestamp(f).date()
    return d - timedelta(days=d.weekday())


def semanas_entrenadas(historial: pd.DataFrame | None, desde: date | None = None, antes: date | None = None) -> list[date]:
    """Lunes de cada semana con series de fuerza (peso > 0), en orden."""
    if historial is None or historial.empty:
        return []
    f = pd.to_datetime(historial.loc[pd.to_numeric(historial["peso_kg"], errors="coerce") > 0, "fecha_entreno"], errors="coerce").dropna()
    ls = sorted({_lunes(x) for x in f})
    return [x for x in ls if (desde is None or x >= desde) and (antes is None or x < antes)]


def marca(historial: pd.DataFrame, ejercicio: str, lunes: date, peso: float | None = None) -> dict | None:
    """La mejor serie de `ejercicio` esa semana (con ese `peso`, o con el mas alto que uso)."""
    f = pd.to_datetime(historial["fecha_entreno"], errors="coerce")
    h = historial[(historial["ejercicio"] == ejercicio) & (f >= pd.Timestamp(lunes)) & (f < pd.Timestamp(lunes + timedelta(days=7)))].copy()
    for c in ("peso_kg", "reps_hechas", "rpe"):
        h[c] = pd.to_numeric(h[c], errors="coerce")
    h = h[(h["peso_kg"] > 0) & (h["reps_hechas"] > 0)]
    if h.empty:
        return None
    peso = float(h["peso_kg"].max()) if peso is None else peso
    h = h[(h["peso_kg"] - peso).abs() < 0.3]
    if h.empty:
        return None
    h["al_fallo"] = h["reps_hechas"] + (10 - h["rpe"].fillna(8)).clip(lower=0)
    m = h.loc[h["al_fallo"].idxmax()]
    return {"peso": peso, "reps": int(m["reps_hechas"]), "rpe": float(m["rpe"]) if pd.notna(m["rpe"]) else 8.0,
            "al_fallo": float(m["al_fallo"])}


def marca_s1(historial: pd.DataFrame | None, ejercicio: str, lunes_s4: date) -> dict | None:
    """La marca de la S1 vista desde la S4: la tercera semana entrenada hacia atras."""
    previas = semanas_entrenadas(historial, antes=lunes_s4)
    return marca(historial, ejercicio, previas[-3]) if len(previas) >= 3 else None


def comparar(historial: pd.DataFrame | None, inicio: date | None, es_liga) -> list[dict]:
    """S1 contra S4 del ciclo que empezo en `inicio`, ejercicio por ejercicio.
    `s4` es None mientras no la hagas."""
    if inicio is None:
        return []
    sem = semanas_entrenadas(historial, desde=inicio)
    if not sem:
        return []
    f = pd.to_datetime(historial["fecha_entreno"], errors="coerce")
    s1 = historial[(f >= pd.Timestamp(sem[0])) & (f < pd.Timestamp(sem[0] + timedelta(days=7)))
                   & historial["tecnica"].astype(str).str.contains("top set", case=False)]
    out = []
    for ej in dict.fromkeys(s1["ejercicio"]):
        a = marca(historial, ej, sem[0]) if es_liga(ej) else None
        if not a:
            continue
        b = marca(historial, ej, sem[3], a["peso"]) if len(sem) >= 4 else None
        dif = b["al_fallo"] - a["al_fallo"] if b else None
        out.append({"ejercicio": ej, "peso": a["peso"], "s1": a, "s4": b, "dif": dif,
                    "veredicto": "pendiente" if dif is None else "avanzaste" if dif > MARGEN else "bajaste" if dif < -MARGEN else "igual"})
    return out
