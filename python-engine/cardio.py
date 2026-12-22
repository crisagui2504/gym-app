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

Objetivo "velocidad_resistencia" (`cardio_objetivo`): el dia de HIIT empieza con
sprints. La velocidad punta pide esfuerzos muy cortos con descanso casi completo
(Haugen 2019: 10-30 m a tope con 4 min o mas entre repeticiones; para poco
entrenados, 20 m de impulso y 10 m lanzados con ~4 min). Los intervalos con descanso
corto entrenan otra cosa: aguantar. Se entra por etapas, de progresivos al 75 % a
sprints a tope, y cada etapa pide haber hecho la anterior: en velocistas, dos de
cada tres lesiones de isquios caen cuando sube la intensidad (misma revision). Los
sprints van primero, con las piernas frescas, y ese dia no hay cuerda.

La nota lleva las rondas en un formato fijo ("Rondas 5 x 60/120 s"): la app lo lee
para armar el cronometro (app/src/app/intervalos.ts). Si cambias uno, cambia el otro.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

CONTINUA = "Carrera Continua (Zona 2)"
INTERVALOS = "Carrera por Intervalos (HIIT / Tempo)"
CUERDA = "Cuerda para Saltar / HIIT en Casa"
SPRINTS = "Sprints (Velocidad Maxima)"

# etapa -> (repeticiones, segundos, descanso s, como)
ETAPAS_SPRINT = [
    (4, 8, 120, "progresivos: acelera suave hasta un 75 % y suelta. Nada a tope hoy"),
    (5, 7, 150, "al 85 %: rapido y relajado, sin apretar"),
    (5, 6, 180, "al 90-95 %: 20 m para tomar vuelo y 20 m rapidos"),
    (6, 5, 240, "A TOPE: 20 m para tomar vuelo y 10-20 m lanzados. Si pierdes velocidad, termina ahi"),
]
CALIENTA_SPRINT = 8
DIAS_ETAPA = 35           # sesiones de sprint de las ultimas 5 semanas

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
TOPE_RONDAS_TRAS_SPRINT = 6
CUERDA_ON, CUERDA_OFF = 45, 30


def nivel(cfg: dict | None) -> dict:
    return NIVELES.get(str((cfg or {}).get("cardio_nivel") or ""), NIVELES["empezando"])


def velocidad(cfg: dict | None) -> bool:
    return str((cfg or {}).get("cardio_objetivo") or "") == "velocidad_resistencia"


def sesiones(historial: pd.DataFrame | None, ejercicio: str, hoy: date, dias: int) -> int:
    """Cuantos dias distintos hiciste `ejercicio` en los ultimos `dias` (sin contar hoy)."""
    if historial is None or historial.empty or "ejercicio" not in historial:
        return 0
    f = pd.to_datetime(historial.loc[historial["ejercicio"] == ejercicio, "fecha_entreno"], errors="coerce")
    return int(f[(f >= pd.Timestamp(hoy - timedelta(days=dias))) & (f < pd.Timestamp(hoy))].dt.date.nunique())


def etapa_sprint(historial: pd.DataFrame | None, semana: int, hoy: date) -> int:
    """0..3. Avanza una por sesion HECHA, no por calendario: si te saltas una semana no
    pasas de golpe a sprints a tope. Al empezar otro ciclo se retoma una etapa antes."""
    e = min(len(ETAPAS_SPRINT) - 1, sesiones(historial, SPRINTS, hoy, DIAS_ETAPA))
    return min(e, 2) if semana == 1 else e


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
    if ejercicio == SPRINTS:
        if semana == 5:
            reps, seg, desc, como = 3, *ETAPAS_SPRINT[0][1:]
        else:
            reps, seg, desc, como = ETAPAS_SPRINT[etapa_sprint(historial, semana, hoy)]
        total = round(CALIENTA_SPRINT + (reps * seg + (reps - 1) * desc) / 60)      # tras el ultimo ya no hay que descansar
        return total, total, (f"Rondas {reps} x {seg}/{desc} s {como}. Descansa caminando, completo. "
                              f"Calienta {CALIENTA_SPRINT} min: trote, movilidad y skipping. Si el isquio tira, para.")
    if ejercicio == INTERVALOS:
        suave = n["suave"]
        ciclo = (RAPIDO + suave) / 60
        # despues de los sprints ya vienes caliente, y bastan menos rondas
        calienta, tope = (0, TOPE_RONDAS_TRAS_SPRINT) if velocidad(cfg) else (CALIENTA, TOPE_RONDAS)
        base = min(n["rondas"], tope - 2) if velocidad(cfg) else n["rondas"]
        largo = mas_largo(historial, ejercicio, hoy)
        previas = int(round((largo - calienta - AFLOJA) / ciclo)) if largo > calienta + AFLOJA else 0
        if semana == 5:
            rondas = max(3, round((previas or base) * DESCARGA))
        else:
            rondas = min(tope, previas + 1) if previas else base
        total = round(calienta + AFLOJA + rondas * ciclo)
        antes = f"Calienta {calienta} min y afloja" if calienta else "Ya vienes caliente de los sprints. Afloja"
        return total, total, (f"Rondas {rondas} x {RAPIDO}/{suave} s: rapido a RPE 8, suave caminando o trotando. "
                              f"{antes} {AFLOJA} min. Usa el cronometro de la app.")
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


def progreso(historial: pd.DataFrame | None, desde: date | None = None) -> list[dict]:
    """Por semana: tu trote mas largo, los minutos corridos y los dias de sprint. Lo mas reciente al final."""
    if historial is None or historial.empty or "ejercicio" not in historial:
        return []
    h = historial[historial["ejercicio"].isin((CONTINUA, INTERVALOS, SPRINTS, CUERDA))].copy()
    if h.empty:
        return []
    h["f"] = pd.to_datetime(h["fecha_entreno"], errors="coerce")
    h["m"] = pd.to_numeric(h["reps_hechas"], errors="coerce").fillna(0)
    h = h.dropna(subset=["f"])
    if desde:
        h = h[h["f"] >= pd.Timestamp(desde)]
    h["lunes"] = (h["f"] - pd.to_timedelta(h["f"].dt.weekday, unit="D")).dt.date
    return [{"lunes": l, "trote": int(g.loc[g["ejercicio"] == CONTINUA, "m"].max()) if (g["ejercicio"] == CONTINUA).any() else 0,
             "minutos": int(g["m"].sum()), "sprints": int(g.loc[g["ejercicio"] == SPRINTS, "f"].dt.date.nunique())}
            for l, g in h.groupby("lunes")]
