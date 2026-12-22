"""Cardio de carrera y cuerda que progresa solo.

Antes los dias de cardio eran iguales las 5 semanas, descarga incluida: 35-45 min
de trote desde el primer dia aunque llevaras meses sin correr. Ahora cada semana
sale de lo que YA hiciste (los minutos que registras en la app):

  - Trote continuo: como mucho +10 % sobre tu sesion mas larga de los ultimos 30
    dias. En 5,205 corredores, pasarse de ahi en UNA sesion se asocio con mas
    lesiones por sobreuso (Schuster Brandt Frandsen 2025, Br J Sports Med). El
    estudio midio distancia; aqui se usan minutos, que al mismo ritmo es lo mismo.
  - Intervalos y cuerda: una ronda mas por semana. Es criterio practico: ese
    estudio no midio saltos ni intervalos.
  - Descarga (S5): cerca del 60 %, como las pesas.

Sin registros recientes se empieza por `cardio_nivel` de la config, que por
defecto es el mas conservador. Si corres mas de lo pedido, la semana siguiente
parte de lo que de verdad corriste.

La nota lleva las rondas en un formato fijo ("Rondas 5 x 60/120 s"): la app lo lee
para armar el cronometro (app/src/app/intervalos.ts). Si cambias uno, cambia el otro.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

CONTINUA = "Carrera Continua (Zona 2)"
INTERVALOS = "Carrera por Intervalos (HIIT / Tempo)"
CUERDA = "Cuerda para Saltar / HIIT en Casa"

DIAS_BASE = 30            # ventana de "tu sesion mas larga" (la del estudio)
SUBIDA = 1.10
DESCARGA = 0.6
CALIENTA, AFLOJA = 5, 3   # min antes y despues de los intervalos

# nivel -> minutos de trote, (rondas, rapido s, suave s) de intervalos y rondas de cuerda
NIVELES: dict[str, dict] = {
    "empezando": {"nombre": "Empezando (o hace meses que no corro)", "trote": 20, "rondas": 5, "suave": 120, "cuerda": 4},
    "medio": {"nombre": "Corro 20-30 min seguidos", "trote": 28, "rondas": 6, "suave": 90, "cuerda": 6},
    "corredor": {"nombre": "Corro 40 min o mas", "trote": 40, "rondas": 8, "suave": 90, "cuerda": 8},
}
RAPIDO = 60
TOPE_TROTE, TOPE_RONDAS, TOPE_CUERDA = 45, 10, 12
CUERDA_ON, CUERDA_OFF = 45, 30


def nivel(cfg: dict | None) -> dict:
    return NIVELES.get(str((cfg or {}).get("cardio_nivel") or ""), NIVELES["empezando"])


def mas_largo(historial: pd.DataFrame | None, ejercicio: str, hoy: date) -> int:
    """Minutos de tu sesion mas larga de `ejercicio` en los ultimos 30 dias (0 si no hay)."""
    if historial is None or historial.empty or "ejercicio" not in historial:
        return 0
    h = historial[historial["ejercicio"] == ejercicio]
    if h.empty:
        return 0
    f = pd.to_datetime(h["fecha_entreno"], errors="coerce")
    en = h[(f >= pd.Timestamp(hoy - timedelta(days=DIAS_BASE))) & (f <= pd.Timestamp(hoy))]
    m = pd.to_numeric(en["reps_hechas"], errors="coerce").dropna()
    return int(m.max()) if len(m) else 0


def prescribir(ejercicio: str, semana: int, historial: pd.DataFrame | None, hoy: date,
               cfg: dict | None = None) -> tuple[int, int, str] | None:
    """(minutos_min, minutos_max, nota) o None si no es un ejercicio de carrera/cuerda."""
    n = nivel(cfg)
    if ejercicio == CONTINUA:
        largo = mas_largo(historial, ejercicio, hoy)
        if semana == 5:
            tope = max(10, round((largo or n["trote"]) * DESCARGA))
            extra = "Descarga: corto y suave."
        elif largo:
            tope = min(TOPE_TROTE, max(10, int(largo * SUBIDA + 1e-9)))
            extra = (f"Tu sesion mas larga fue de {largo} min: maximo +10 %." if tope > largo
                     else "Mantén este tiempo.")
        else:
            tope = n["trote"]
            extra = "Alterna trote y caminata si te falta aire." if tope <= 20 else ""
        return max(8, tope - (5 if tope >= 20 else 2)), tope, (
            f"Continuo a ritmo de platica: hablas en frases completas. {extra} Anota los minutos.").replace("  ", " ")
    if ejercicio == INTERVALOS:
        suave = n["suave"]
        ciclo = (RAPIDO + suave) / 60
        largo = mas_largo(historial, ejercicio, hoy)
        previas = int(round((largo - CALIENTA - AFLOJA) / ciclo)) if largo > CALIENTA + AFLOJA else 0
        if semana == 5:
            rondas = max(3, round((previas or n["rondas"]) * DESCARGA))
        else:
            rondas = min(TOPE_RONDAS, previas + 1) if previas else n["rondas"]
        total = round(CALIENTA + AFLOJA + rondas * ciclo)
        return total, total, (f"Rondas {rondas} x {RAPIDO}/{suave} s: rapido a RPE 8, suave caminando o trotando. "
                              f"Calienta {CALIENTA} min y afloja {AFLOJA} min. Usa el cronometro de la app.")
    if ejercicio == CUERDA:
        ciclo = (CUERDA_ON + CUERDA_OFF) / 60
        largo = mas_largo(historial, ejercicio, hoy)
        previas = int(round(largo / ciclo)) if largo else 0
        if semana == 5:
            rondas = max(3, round((previas or n["cuerda"]) * DESCARGA))
        else:
            rondas = min(TOPE_CUERDA, previas + 1) if previas else n["cuerda"]
        total = max(1, round(rondas * ciclo))
        return total, total, (f"Rondas {rondas} x {CUERDA_ON}/{CUERDA_OFF} s: salta y descansa. Saltos bajos; "
                              "si te molesta la pantorrilla o el tendon, camina ese tiempo.")
    return None


def minutos_dia(cfg: dict | None) -> int:
    """Lo que dura un dia de cardio tipico de tu nivel (para repartir las kcal)."""
    n = nivel(cfg)
    hiit = CALIENTA + AFLOJA + n["rondas"] * (RAPIDO + n["suave"]) / 60 + n["cuerda"] * (CUERDA_ON + CUERDA_OFF) / 60
    return round((hiit + n["trote"]) / 2)
