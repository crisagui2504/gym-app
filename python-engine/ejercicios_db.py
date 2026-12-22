"""Base de datos de ejercicios comunes, organizada por patron de movimiento.

Filosofia (informe v3, Seccion 3): el entrenamiento se estructura por PATRONES,
no por musculos. Los 6 patrones fundamentales + aislamientos y accesorios.

Cada ejercicio se etiqueta para que el generador pueda construir rutinas validas:
  patron   : el patron de movimiento al que pertenece
  musculo  : musculo primario (ids compatibles con la app Angular)
  equipo   : barra | mancuerna | polea | maquina | liga | peso_corporal
  bloques  : en que bloques encaja -> 'A' (compuesto pesado), 'B' (secundario),
             'C' (aislamiento / accesorio)
  peso_base: punto de partida sugerido en kg (None = se aprende del historial)
  pref     : preferencia de seleccion (menor = mas comun / prioritario)
"""
from __future__ import annotations

from dataclasses import dataclass


# ── Patrones de movimiento ───────────────────────────────────────────────────
EMPUJE_HORIZONTAL = "empuje_horizontal"
EMPUJE_VERTICAL   = "empuje_vertical"
TIRON_HORIZONTAL  = "tiron_horizontal"
TIRON_VERTICAL    = "tiron_vertical"
DOMINANTE_RODILLA = "dominante_rodilla"
DOMINANTE_CADERA  = "dominante_cadera"
# Accesorios / aislamientos
AISL_HOMBRO      = "aislamiento_hombro"        # deltoide LATERAL (elevaciones)
AISL_HOMBRO_POST = "aislamiento_hombro_post"   # deltoide POSTERIOR (face pull, pajaros)
AISL_BICEPS      = "aislamiento_biceps"
AISL_TRICEPS     = "aislamiento_triceps"
AISL_ISQUIOS     = "aislamiento_isquios"       # flexion de rodilla (curl femoral)
AISL_ABDUCTOR    = "aislamiento_abductor"      # GLUTEO MEDIO (abduccion de cadera)
AISL_ADUCTOR     = "aislamiento_aductor"       # aductores (aduccion de cadera)
AISL_GLUTEO      = "aislamiento_gluteo"        # gluteo mayor aislado (patada / kickback)
ROTADORES        = "rotadores"                 # manguito rotador (rotacion externa)
TRAPECIO         = "trapecio"                  # trapecio superior (encogimientos)
PANTORRILLA      = "pantorrilla"
ANTEBRAZO        = "antebrazo"
CORE             = "core"
CARDIO           = "cardio"


@dataclass(frozen=True)
class Ejercicio:
    nombre: str
    patron: str
    musculo: str
    equipo: str
    bloques: tuple[str, ...]
    peso_base: float | None = None
    pref: int = 5


# ── Catalogo ─────────────────────────────────────────────────────────────────
EJERCICIOS: list[Ejercicio] = [
    # ===================== EMPUJE HORIZONTAL (pecho/triceps) ==================
    Ejercicio("Press de Banca con Barra",          EMPUJE_HORIZONTAL, "pecho",  "barra",     ("A", "B"), 36.0, 1),
    Ejercicio("Press Inclinado con Mancuernas",    EMPUJE_HORIZONTAL, "pecho",  "mancuerna", ("A", "B"), None, 2),
    Ejercicio("Press de Banca con Mancuernas",     EMPUJE_HORIZONTAL, "pecho",  "mancuerna", ("A", "B"), None, 3),
    Ejercicio("Press Inclinado con Barra",         EMPUJE_HORIZONTAL, "pecho",  "barra",     ("A", "B"), None, 4),
    Ejercicio("Fondos en Paralelas",               EMPUJE_HORIZONTAL, "pecho",  "peso_corporal", ("B",), None, 5),
    Ejercicio("Press Pecho en Maquina",            EMPUJE_HORIZONTAL, "pecho",  "maquina",   ("B",), None, 6),
    Ejercicio("Pec Deck (Aperturas Maquina)",      EMPUJE_HORIZONTAL, "pecho",  "maquina",   ("C",), None, 7),
    Ejercicio("Aperturas con Mancuernas",          EMPUJE_HORIZONTAL, "pecho",  "mancuerna", ("C",), None, 8),
    Ejercicio("Cruce de Poleas",                   EMPUJE_HORIZONTAL, "pecho",  "polea",     ("C",), None, 9),
    Ejercicio("Cruce de Poleas Bajo-Alto",         EMPUJE_HORIZONTAL, "pecho",  "polea",     ("C",), None, 10),
    Ejercicio("Press Inclinado en Maquina",        EMPUJE_HORIZONTAL, "pecho",  "maquina",   ("B",), None, 11),
    Ejercicio("Press de Pecho con Liga (Anclaje Medio)", EMPUJE_HORIZONTAL, "pecho", "liga", ("A", "B"), 18.0, 12),
    Ejercicio("Press Inclinado con Liga (Anclaje Bajo)", EMPUJE_HORIZONTAL, "pecho", "liga", ("A", "B"), 13.5, 13),
    Ejercicio("Flexiones con Liga",                EMPUJE_HORIZONTAL, "pecho",  "liga",      ("A", "B"), 9.0, 14),
    Ejercicio("Cruces con Liga (Anclaje Alto)",    EMPUJE_HORIZONTAL, "pecho",  "liga",      ("C",), 9.0, 15),
    Ejercicio("Cruces Bajo-Alto con Liga (Anclaje Bajo)", EMPUJE_HORIZONTAL, "pecho", "liga", ("C",), 9.0, 16),

    # ===================== EMPUJE VERTICAL (hombro) ===========================
    Ejercicio("Press Militar Mancuernas (Sentado)", EMPUJE_VERTICAL, "hombros", "mancuerna", ("A", "B"), 25.0, 1),
    Ejercicio("Press Arnold con Mancuernas",        EMPUJE_VERTICAL, "hombros", "mancuerna", ("A", "B"), None, 2),
    Ejercicio("Press Militar con Barra",            EMPUJE_VERTICAL, "hombros", "barra",     ("A", "B"), None, 3),
    Ejercicio("Press Hombro en Maquina",            EMPUJE_VERTICAL, "hombros", "maquina",   ("B",), None, 4),
    Ejercicio("Press Militar con Liga (Pisando)",   EMPUJE_VERTICAL, "hombros", "liga",      ("A", "B"), 13.5, 12),
    Ejercicio("Press Hombro Arrodillado con Liga",  EMPUJE_VERTICAL, "hombros", "liga",      ("A", "B"), 13.5, 13),
    Ejercicio("Press Unilateral de Hombro con Liga", EMPUJE_VERTICAL, "hombros", "liga",     ("B",), 9.0, 14),

    # ===================== TIRON HORIZONTAL (espalda media) ===================
    Ejercicio("Remo con Mancuerna a 1 Mano",       TIRON_HORIZONTAL, "dorsales", "mancuerna", ("A", "B"), 15.0, 1),
    Ejercicio("Remo con Barra Agarre Prono",       TIRON_HORIZONTAL, "dorsales", "barra",     ("A", "B"), None, 2),
    Ejercicio("Remo en Polea Baja Agarre Neutro",  TIRON_HORIZONTAL, "dorsales", "polea",     ("B",), None, 3),
    Ejercicio("Remo en Maquina Martillo",          TIRON_HORIZONTAL, "dorsales", "maquina",   ("B",), None, 4),
    Ejercicio("Remo en Punta (T-Bar)",             TIRON_HORIZONTAL, "dorsales", "barra",     ("B",), None, 5),
    Ejercicio("Remo Sentado con Liga (Anclaje Bajo)", TIRON_HORIZONTAL, "dorsales", "liga",  ("A", "B"), 18.0, 12),
    Ejercicio("Remo Unilateral con Liga (Anclaje Medio)", TIRON_HORIZONTAL, "dorsales", "liga", ("A", "B"), 13.5, 13),
    Ejercicio("Remo Alto Espalda con Liga (Anclaje Medio)", TIRON_HORIZONTAL, "dorsales", "liga", ("B",), 13.5, 14),
    Ejercicio("Remo Inclinado con Liga (Pisando)", TIRON_HORIZONTAL, "dorsales", "liga",     ("B",), 18.0, 15),

    # ===================== TIRON VERTICAL (dorsal ancho) ======================
    Ejercicio("Jalon al Pecho Agarre Amplio",      TIRON_VERTICAL, "dorsales", "polea",     ("A", "B"), None, 1),
    Ejercicio("Dominadas",                         TIRON_VERTICAL, "dorsales", "peso_corporal", ("A", "B"), None, 2),
    Ejercicio("Jalon Unilateral en Polea",         TIRON_VERTICAL, "dorsales", "polea",     ("B",), None, 3),
    Ejercicio("Jalon Agarre Neutro",               TIRON_VERTICAL, "dorsales", "polea",     ("B",), None, 4),
    Ejercicio("Pullover en Polea Alta",            TIRON_VERTICAL, "dorsales", "polea",     ("C",), None, 5),
    Ejercicio("Jalon al Pecho con Liga (Anclaje Alto)", TIRON_VERTICAL, "dorsales", "liga", ("A", "B"), 18.0, 12),
    Ejercicio("Jalon Agarre Neutro con Liga (Anclaje Alto)", TIRON_VERTICAL, "dorsales", "liga", ("A", "B"), 18.0, 13),
    Ejercicio("Jalon Unilateral con Liga (Anclaje Alto)", TIRON_VERTICAL, "dorsales", "liga", ("B",), 13.5, 14),
    Ejercicio("Pullover con Liga (Anclaje Alto)",  TIRON_VERTICAL, "dorsales", "liga",      ("C",), 9.0, 15),

    # ===================== DOMINANTE DE RODILLA (cuadriceps) ==================
    Ejercicio("Sentadilla Libre con Barra",        DOMINANTE_RODILLA, "cuadriceps", "barra",     ("A", "B"), None, 1),
    Ejercicio("Prensa de Piernas 45 grados",       DOMINANTE_RODILLA, "cuadriceps", "maquina",   ("A", "B"), None, 2),
    Ejercicio("Hack Squat (Maquina)",              DOMINANTE_RODILLA, "cuadriceps", "maquina",   ("A", "B"), None, 3),
    Ejercicio("Sentadilla Frontal con Barra",      DOMINANTE_RODILLA, "cuadriceps", "barra",     ("A", "B"), None, 4),
    Ejercicio("Sentadilla Bulgara con Mancuernas", DOMINANTE_RODILLA, "cuadriceps", "mancuerna", ("B",), None, 5),
    Ejercicio("Zancadas con Mancuernas",           DOMINANTE_RODILLA, "cuadriceps", "mancuerna", ("B",), None, 6),
    Ejercicio("Sentadilla con Mancuernas (Goblet)", DOMINANTE_RODILLA, "cuadriceps", "mancuerna", ("B",), None, 7),
    Ejercicio("Step Up con Mancuernas",            DOMINANTE_RODILLA, "cuadriceps", "mancuerna", ("B",), None, 8),
    Ejercicio("Extensiones de Cuadriceps (Maquina)", DOMINANTE_RODILLA, "cuadriceps", "maquina", ("C",), None, 9),
    Ejercicio("Sentadilla Bulgara con Liga",       DOMINANTE_RODILLA, "cuadriceps", "liga",      ("A", "B"), 18.0, 12),
    Ejercicio("Spanish Squat con Liga (Anclaje Bajo)", DOMINANTE_RODILLA, "cuadriceps", "liga",  ("A", "B"), 22.5, 13),
    Ejercicio("Sentadilla Frontal con Liga",       DOMINANTE_RODILLA, "cuadriceps", "liga",      ("A", "B"), 22.5, 14),
    Ejercicio("Zancada Inversa con Liga",          DOMINANTE_RODILLA, "cuadriceps", "liga",      ("B",), 13.5, 15),
    Ejercicio("Extension de Cuadriceps con Liga (Tobillera)", DOMINANTE_RODILLA, "cuadriceps", "liga", ("C",), 9.0, 16),

    # ===================== DOMINANTE DE CADERA (isquios/gluteo) ===============
    Ejercicio("Hip Thrust con Barra",              DOMINANTE_CADERA, "gluteos", "barra",     ("A", "B"), None, 1),
    Ejercicio("Peso Muerto Rumano con Barra",      DOMINANTE_CADERA, "isquios", "barra",     ("A", "B"), None, 2),
    Ejercicio("Peso Muerto Rumano con Mancuernas", DOMINANTE_CADERA, "isquios", "mancuerna", ("A", "B"), None, 3),
    Ejercicio("Peso Muerto Convencional",          DOMINANTE_CADERA, "isquios", "barra",     ("A",), None, 4),
    Ejercicio("Peso Muerto Sumo con Barra",        DOMINANTE_CADERA, "gluteos", "barra",     ("A", "B"), None, 5),
    # accesorio de lumbar, solo Bloque C: no debe competir como compuesto de
    # volumen con los pesos muertos (la espalda baja ya trabaja estabilizando)
    Ejercicio("Extensiones Lumbares en Maquina",   DOMINANTE_CADERA, "lumbar",  "maquina",   ("C",), None, 6),
    Ejercicio("Hiperextension con Lastre",         DOMINANTE_CADERA, "lumbar",  "peso_corporal", ("C",), None, 7),
    Ejercicio("Hiperextension Inversa",            DOMINANTE_CADERA, "lumbar",  "maquina",   ("C",), None, 8),
    Ejercicio("Puente de Gluteo con Liga",         DOMINANTE_CADERA, "gluteos", "liga",      ("A", "B"), 22.5, 12),
    Ejercicio("Peso Muerto Rumano con Liga (Agarre Corto)", DOMINANTE_CADERA, "isquios", "liga", ("A", "B"), 22.5, 13),
    Ejercicio("Peso Muerto Rumano a 1 Pierna con Liga", DOMINANTE_CADERA, "isquios", "liga", ("A", "B"), 13.5, 14),
    Ejercicio("Pull-Through de Cadera con Liga (Anclaje Bajo)", DOMINANTE_CADERA, "gluteos", "liga", ("B",), 18.0, 15),
    Ejercicio("Extension Lumbar Sentado con Liga (Anclaje Bajo)", DOMINANTE_CADERA, "lumbar", "liga", ("C",), 13.5, 16),

    # ===================== AISLAMIENTO ISQUIOS (flexion de rodilla) ===========
    # El RDL/hip thrust NO cubre la flexion de rodilla: el curl femoral es el
    # unico que carga la cabeza corta del biceps femoral. Patron propio para
    # que el generador nunca lo deje fuera.
    # pref por evidencia (Maeo 2021): el curl SENTADO trabaja el isquio con la
    # cadera flexionada = musculo mas elongado -> casi el doble de hipertrofia
    # que el tumbado. El nordico anade sobrecarga excentrica.
    Ejercicio("Curl de Isquios Sentado (Maquina)", AISL_ISQUIOS, "isquios", "maquina", ("C",), None, 1),
    Ejercicio("Curl de Isquios Tumbado (Maquina)", AISL_ISQUIOS, "isquios", "maquina", ("C",), None, 2),
    Ejercicio("Curl Nordico",                      AISL_ISQUIOS, "isquios", "peso_corporal", ("C",), None, 3),
    Ejercicio("Curl Femoral Sentado con Liga (Tobillera)", AISL_ISQUIOS, "isquios", "liga", ("C",), 9.0, 12),
    Ejercicio("Curl Femoral Tumbado con Liga (Tobillera)", AISL_ISQUIOS, "isquios", "liga", ("C",), 9.0, 13),

    # ===================== AISLAMIENTO HOMBRO (deltoides lateral) =============
    Ejercicio("Elevaciones Laterales Mancuernas",  AISL_HOMBRO, "hombros", "mancuerna", ("C",), None, 1),
    Ejercicio("Elevaciones Laterales Polea Baja",  AISL_HOMBRO, "hombros", "polea",     ("C",), None, 2),
    Ejercicio("Elevaciones Laterales en Maquina",  AISL_HOMBRO, "hombros", "maquina",   ("C",), None, 3),
    Ejercicio("Elevacion Lateral Unilateral con Liga (Anclaje Bajo)", AISL_HOMBRO, "hombros", "liga", ("C",), 4.5, 12),
    Ejercicio("Elevaciones Laterales con Liga (Pisando)", AISL_HOMBRO, "hombros", "liga", ("C",), 4.5, 13),

    # ===================== HOMBRO POSTERIOR + MANGUITO ========================
    # Patron propio: si vive dentro de "hombro" el generador siempre elige
    # elevaciones laterales y el deltoide posterior queda sin entrenar.
    Ejercicio("Face Pull Polea Alta",              AISL_HOMBRO_POST, "hombros", "polea",   ("C",), None, 1),
    Ejercicio("Pec Deck Invertido",                AISL_HOMBRO_POST, "hombros", "maquina", ("C",), None, 2),
    Ejercicio("Pajaros con Mancuernas",            AISL_HOMBRO_POST, "hombros", "mancuerna", ("C",), None, 3),
    Ejercicio("Face Pull con Liga (Anclaje Alto)", AISL_HOMBRO_POST, "hombros", "liga",    ("C",), 9.0, 12),
    Ejercicio("Pajaros con Liga (Anclaje Medio)",  AISL_HOMBRO_POST, "hombros", "liga",    ("C",), 4.5, 13),

    # ===================== AISLAMIENTO BICEPS =================================
    # pref por evidencia: el curl INCLINADO carga el biceps en posicion
    # elongada (hombro en extension) y el PREDICADOR enfatiza la mitad baja
    # (estirada) del recorrido -> mas hipertrofia que el curl de pie.
    Ejercicio("Curl Inclinado con Mancuernas",     AISL_BICEPS, "biceps", "mancuerna", ("C",), None, 1),
    Ejercicio("Curl con Barra EZ",                 AISL_BICEPS, "biceps", "barra",     ("C",), None, 2),
    Ejercicio("Curl Predicador con Barra EZ",      AISL_BICEPS, "biceps", "barra",     ("C",), None, 3),
    Ejercicio("Curl Martillo con Mancuernas",      AISL_BICEPS, "biceps", "mancuerna", ("C",), None, 4),
    Ejercicio("Curl con Mancuernas",               AISL_BICEPS, "biceps", "mancuerna", ("C",), None, 5),
    Ejercicio("Curl Polea Baja Cuerda",            AISL_BICEPS, "biceps", "polea",     ("C",), None, 6),
    Ejercicio("Curl Concentrado",                  AISL_BICEPS, "biceps", "mancuerna", ("C",), None, 7),
    Ejercicio("Curl Bayesian con Liga (Anclaje Bajo)", AISL_BICEPS, "biceps", "liga",  ("C",), 9.0, 12),
    Ejercicio("Curl de Biceps con Liga (Pisando)", AISL_BICEPS, "biceps", "liga",      ("C",), 9.0, 13),
    Ejercicio("Curl Martillo con Liga",            AISL_BICEPS, "biceps", "liga",      ("C",), 9.0, 14),

    # ===================== AISLAMIENTO TRICEPS ================================
    # pref por evidencia: los movimientos SOBRE LA CABEZA estiran la cabeza
    # larga del triceps (la porcion mas grande) -> mas hipertrofia que la
    # extension en polea con el brazo pegado al costado.
    Ejercicio("Extension Triceps sobre Cabeza",    AISL_TRICEPS, "triceps", "mancuerna", ("C",), None, 1),
    Ejercicio("Press Frances con Barra EZ",        AISL_TRICEPS, "triceps", "barra",     ("C",), None, 2),
    Ejercicio("Extension Triceps Polea Cuerda",    AISL_TRICEPS, "triceps", "polea",     ("C",), None, 3),
    Ejercicio("Extension Triceps Polea Barra",     AISL_TRICEPS, "triceps", "polea",     ("C",), None, 4),
    Ejercicio("Press Cerrado con Barra",           AISL_TRICEPS, "triceps", "barra",     ("C",), None, 5),
    Ejercicio("Fondos en Banco",                   AISL_TRICEPS, "triceps", "peso_corporal", ("C",), None, 6),
    # fondos sentado en maquina ("triceps press"): el peso es la pila, tu cuerpo no cuenta
    Ejercicio("Press Triceps en Maquina",          AISL_TRICEPS, "triceps", "maquina",   ("C",), None, 7),
    Ejercicio("Extension Triceps sobre Cabeza con Liga (Anclaje Medio)", AISL_TRICEPS, "triceps", "liga", ("C",), 9.0, 12),
    Ejercicio("Extension de Triceps con Liga (Anclaje Alto)", AISL_TRICEPS, "triceps", "liga", ("C",), 9.0, 13),
    Ejercicio("Patada de Triceps con Liga (Anclaje Medio)", AISL_TRICEPS, "triceps", "liga", ("C",), 4.5, 14),

    # ===================== ABDUCTOR / GLUTEO MEDIO ===========================
    # El gluteo medio no lo entrena ningun compuesto (sentadilla y peso muerto
    # lo usan como estabilizador, no como motor). Es clave para la estabilidad
    # de cadera/rodilla y para la forma del gluteo: necesita trabajo directo.
    Ejercicio("Abduccion de Cadera en Maquina",    AISL_ABDUCTOR, "gluteos", "maquina",       ("C",), None, 1),
    Ejercicio("Abduccion de Cadera en Polea",      AISL_ABDUCTOR, "gluteos", "polea",         ("C",), None, 2),
    Ejercicio("Caminata Lateral con Banda",        AISL_ABDUCTOR, "gluteos", "peso_corporal", ("C",), None, 3),
    Ejercicio("Abduccion de Cadera con Liga (Tobillera)", AISL_ABDUCTOR, "gluteos", "liga",   ("C",), 4.5, 12),

    # ===================== ADUCTOR ===========================================
    Ejercicio("Aduccion de Cadera en Maquina",     AISL_ADUCTOR, "aductores", "maquina",   ("C",), None, 1),
    Ejercicio("Sentadilla Sumo con Mancuerna",     AISL_ADUCTOR, "aductores", "mancuerna", ("C",), None, 2),
    Ejercicio("Zancada Lateral con Mancuerna",     AISL_ADUCTOR, "aductores", "mancuerna", ("C",), None, 3),
    Ejercicio("Aduccion de Cadera con Liga (Tobillera)", AISL_ADUCTOR, "aductores", "liga", ("C",), 9.0, 12),
    Ejercicio("Sentadilla Sumo con Liga",          AISL_ADUCTOR, "aductores", "liga",      ("C",), 18.0, 13),

    # ===================== GLUTEO AISLADO (patada / kickback) ================
    Ejercicio("Patada de Gluteo en Polea",         AISL_GLUTEO, "gluteos", "polea",         ("C",), None, 1),
    Ejercicio("Patada de Gluteo en Maquina",       AISL_GLUTEO, "gluteos", "maquina",       ("C",), None, 2),
    Ejercicio("Puente de Gluteo a 1 Pierna",       AISL_GLUTEO, "gluteos", "peso_corporal", ("C",), None, 3),
    Ejercicio("Patada de Gluteo con Liga (Tobillera)", AISL_GLUTEO, "gluteos", "liga",      ("C",), 9.0, 12),
    Ejercicio("Patada Diagonal de Gluteo con Liga (Tobillera)", AISL_GLUTEO, "gluteos", "liga", ("C",), 9.0, 13),

    # ===================== ROTADORES / MANGUITO ==============================
    # Salud de hombro: el manguito rotador estabiliza cada press y jalon pero
    # ningun ejercicio lo entrena de motor. Trabajo ligero y controlado.
    Ejercicio("Rotacion Externa en Polea",         ROTADORES, "hombros", "polea",     ("C",), None, 1),
    Ejercicio("Rotacion Externa con Mancuerna",    ROTADORES, "hombros", "mancuerna", ("C",), None, 2),
    Ejercicio("Cubanos con Mancuernas",            ROTADORES, "hombros", "mancuerna", ("C",), None, 3),
    Ejercicio("Rotacion Externa con Liga (Anclaje Medio)", ROTADORES, "hombros", "liga", ("C",), 4.5, 12),

    # ===================== TRAPECIO (encogimientos) ==========================
    Ejercicio("Encogimientos con Mancuernas",      TRAPECIO, "trapecios", "mancuerna", ("C",), None, 1),
    Ejercicio("Encogimientos con Barra",           TRAPECIO, "trapecios", "barra",     ("C",), None, 2),
    Ejercicio("Encogimientos en Polea",            TRAPECIO, "trapecios", "polea",     ("C",), None, 3),
    Ejercicio("Encogimientos con Liga (Pisando)",  TRAPECIO, "trapecios", "liga",      ("C",), 22.5, 12),

    # ===================== PANTORRILLA =======================================
    Ejercicio("Elevaciones de Pantorrilla De Pie", PANTORRILLA, "gemelos", "maquina", ("C",), None, 1),
    Ejercicio("Elevaciones de Pantorrilla Sentado", PANTORRILLA, "gemelos", "maquina", ("C",), None, 2),
    Ejercicio("Elevacion de Pantorrilla en Prensa", PANTORRILLA, "gemelos", "maquina", ("C",), None, 3),
    Ejercicio("Elevacion de Pantorrilla De Pie con Liga", PANTORRILLA, "gemelos", "liga", ("C",), 22.5, 12),
    Ejercicio("Elevacion de Pantorrilla Sentado con Liga", PANTORRILLA, "gemelos", "liga", ("C",), 18.0, 13),
    Ejercicio("Elevacion de Pantorrilla a 1 Pierna", PANTORRILLA, "gemelos", "peso_corporal", ("C",), None, 14),

    # ===================== ANTEBRAZO =========================================
    Ejercicio("Curl Invertido con Barra EZ",       ANTEBRAZO, "antebrazos", "barra",         ("C",), None, 1),
    Ejercicio("Farmer's Carry",                    ANTEBRAZO, "antebrazos", "mancuerna",     ("C",), None, 2),
    Ejercicio("Curl de Muneca con Barra (Flexores)", ANTEBRAZO, "antebrazos", "barra",       ("C",), None, 3),
    Ejercicio("Curl de Muneca Inverso (Extensores)", ANTEBRAZO, "antebrazos", "barra",       ("C",), None, 4),
    Ejercicio("Pinzamiento de Disco",              ANTEBRAZO, "antebrazos", "peso_corporal", ("C",), None, 5),
    Ejercicio("Rodillo de Muneca (Wrist Roller)",  ANTEBRAZO, "antebrazos", "peso_corporal", ("C",), None, 6),
    # zottman: sube supinado (biceps) y BAJA pronado -> excentrico de
    # braquiorradial y extensores en el mismo movimiento
    Ejercicio("Curl Zottman con Mancuernas",       ANTEBRAZO, "antebrazos", "mancuerna",     ("C",), None, 7),
    # extension excentrica de muneca con banda (Tyler 2010): el ejercicio
    # con mas evidencia para la epicondilitis lateral (codo de tenista)
    Ejercicio("Extension de Muneca con Banda",     ANTEBRAZO, "antebrazos", "peso_corporal", ("C",), None, 8),
    Ejercicio("Curl Invertido con Liga",           ANTEBRAZO, "antebrazos", "liga",          ("C",), 9.0, 12),
    Ejercicio("Curl de Muneca con Liga (Flexores)", ANTEBRAZO, "antebrazos", "liga",         ("C",), 4.5, 13),
    Ejercicio("Curl de Muneca Inverso con Liga (Extensores)", ANTEBRAZO, "antebrazos", "liga", ("C",), 4.5, 14),

    # ===================== CORE ==============================================
    Ejercicio("Plancha Frontal",                   CORE, "abdomen", "peso_corporal", ("C",), None, 1),
    Ejercicio("Elevaciones de Piernas Colgado",    CORE, "abdomen", "peso_corporal", ("C",), None, 2),
    Ejercicio("Crunch en Polea Alta",              CORE, "abdomen", "polea",         ("C",), None, 3),
    Ejercicio("Rueda Abdominal",                   CORE, "abdomen", "peso_corporal", ("C",), None, 4),
    Ejercicio("Pallof Press en Polea",             CORE, "abdomen", "polea",         ("C",), None, 5),
    Ejercicio("Pallof Press con Liga (Anclaje Medio)", CORE, "abdomen", "liga",      ("C",), 9.0, 12),
    Ejercicio("Crunch Arrodillado con Liga (Anclaje Alto)", CORE, "abdomen", "liga", ("C",), 13.5, 13),
    Ejercicio("Lenador (Woodchopper) con Liga",    CORE, "abdomen", "liga",          ("C",), 9.0, 14),
    Ejercicio("Dead Bug Abdominal",                CORE, "abdomen", "peso_corporal", ("C",), None, 15),

    # ===================== CARDIO ============================================
    Ejercicio("Eliptica",                          CARDIO, "abdomen", "maquina", ("C",), None, 1),
    Ejercicio("Bicicleta Estatica",                CARDIO, "abdomen", "maquina", ("C",), None, 2),
    Ejercicio("Caminata Inclinada",                CARDIO, "abdomen", "maquina", ("C",), None, 3),
    Ejercicio("Carrera Continua (Zona 2)",         CARDIO, "abdomen", "peso_corporal", ("C",), None, 4),
    Ejercicio("Carrera por Intervalos (HIIT / Tempo)", CARDIO, "abdomen", "peso_corporal", ("C",), None, 5),
    Ejercicio("Cuerda para Saltar / HIIT en Casa", CARDIO, "abdomen", "peso_corporal", ("C",), None, 6),
    Ejercicio("Sprints (Velocidad Maxima)",        CARDIO, "abdomen", "peso_corporal", ("C",), None, 7),
]


# ── Helpers de consulta ──────────────────────────────────────────────────────
def por_patron(patron: str, bloque: str | None = None) -> list[Ejercicio]:
    """Ejercicios de un patron, opcionalmente filtrados por bloque, ordenados por pref."""
    res = [e for e in EJERCICIOS if e.patron == patron]
    if bloque:
        res = [e for e in res if bloque in e.bloques]
    return sorted(res, key=lambda e: e.pref)


# Mapa: musculo prioritario -> patron que lo entrena en compuesto pesado
MUSCULO_A_PATRON = {
    "hombros":    EMPUJE_VERTICAL,
    "pecho":      EMPUJE_HORIZONTAL,
    "dorsales":   TIRON_HORIZONTAL,
    "espalda":    TIRON_HORIZONTAL,
    "cuadriceps": DOMINANTE_RODILLA,
    "gluteos":    DOMINANTE_CADERA,
    "isquios":    DOMINANTE_CADERA,
}

# ═════════════════════════════════════════════════════════════════════════════
# ESTIMULO POR SUBMUSCULO — la ponderacion fina que pide el balance del plan.
#
# Cada nodo muscular (espalda, hombro, pecho, pierna...) se divide en las
# subregiones que la anatomia funcional distingue, y cada ejercicio declara
# CUANTO estimula cada una, en "series efectivas" por serie realizada:
#   1.0  = motor primario (el ejercicio existe para ese submusculo)
#   0.75 = motor fuerte
#   0.5  = secundario claro (sinergista con carga significativa)
#   0.25 = accesorio (isometrico o rango parcial)
# Criterio: anatomia funcional + literatura EMG (p. ej. remos = trapecio
# medio/romboides con dorsal fuerte; jalones/dominadas = dorsal ancho puro;
# press inclinado = pecho clavicular; RDL = isquios sin flexion de rodilla).
#
# El generador usa esto para (1) elegir el ejercicio que aporta el estimulo
# MENOS repetido del dia (rendimientos decrecientes: dosis-respuesta) y
# (2) simular que ninguna subregion se sobrecargue ni quede en cero.
# ═════════════════════════════════════════════════════════════════════════════

SUBMUSCULOS = {
    "espalda": ["dorsal", "espalda_alta", "trapecio_sup", "lumbar"],
    "hombro":  ["delt_ant", "delt_lat", "delt_post", "manguito"],
    "pecho":   ["pecho_sup", "pecho_inf"],
    # el antebrazo NO es un bloque: los flexores de muneca (agarre) se
    # hipertrofian solos con cada remo, dominada y peso muerto, mientras que
    # los extensores quedan debiles y tiran de la insercion del codo
    # (epicondilitis lateral). Separarlos permite al motor ver el desbalance.
    "brazo":   ["biceps", "triceps", "braquiorradial",
                "flexor_muneca", "extensor_muneca"],
    "pierna":  ["cuadriceps", "isquios", "gluteo", "gluteo_med", "aductor", "gemelo"],
    "core":    ["abdomen"],
}

ESTIMULOS: dict[str, dict[str, float]] = {
    # ── Empuje horizontal ────────────────────────────────────────────────────
    "Press de Banca con Barra":           {"pecho_inf": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    "Press Inclinado con Mancuernas":     {"pecho_sup": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    "Press de Banca con Mancuernas":      {"pecho_inf": 1.0, "pecho_sup": 0.25, "delt_ant": 0.5, "triceps": 0.5},
    "Press Inclinado con Barra":          {"pecho_sup": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    "Fondos en Paralelas":                {"pecho_inf": 1.0, "triceps": 0.75, "delt_ant": 0.5},
    "Press Pecho en Maquina":             {"pecho_inf": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    "Pec Deck (Aperturas Maquina)":       {"pecho_inf": 1.0, "pecho_sup": 0.25},
    "Aperturas con Mancuernas":           {"pecho_inf": 1.0, "pecho_sup": 0.25},
    "Cruce de Poleas":                    {"pecho_inf": 1.0, "pecho_sup": 0.25},
    "Cruce de Poleas Bajo-Alto":          {"pecho_sup": 1.0, "delt_ant": 0.25},
    "Press Inclinado en Maquina":         {"pecho_sup": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    # ── Empuje vertical ──────────────────────────────────────────────────────
    "Press Militar Mancuernas (Sentado)": {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5, "pecho_sup": 0.25},
    "Press Arnold con Mancuernas":        {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5},
    "Press Militar con Barra":            {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5, "trapecio_sup": 0.25},
    "Press Hombro en Maquina":            {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5},
    # ── Tiron horizontal (remos: espalda alta con dorsal fuerte) ────────────
    "Remo con Mancuerna a 1 Mano":        {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "delt_post": 0.25, "flexor_muneca": 0.5},
    "Remo con Barra Agarre Prono":        {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "lumbar": 0.25, "flexor_muneca": 0.5},
    "Remo en Polea Baja Agarre Neutro":   {"dorsal": 1.0, "espalda_alta": 0.75, "biceps": 0.5, "flexor_muneca": 0.25},
    "Remo en Maquina Martillo":           {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "flexor_muneca": 0.25},
    "Remo en Punta (T-Bar)":              {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "lumbar": 0.25, "flexor_muneca": 0.5},
    # ── Tiron vertical (dorsal ancho casi puro) ──────────────────────────────
    "Jalon al Pecho Agarre Amplio":       {"dorsal": 1.0, "espalda_alta": 0.25, "biceps": 0.5, "flexor_muneca": 0.25},
    "Dominadas":                          {"dorsal": 1.0, "espalda_alta": 0.5, "biceps": 0.5, "abdomen": 0.25, "flexor_muneca": 0.75},
    "Jalon Unilateral en Polea":          {"dorsal": 1.0, "espalda_alta": 0.25, "biceps": 0.5, "flexor_muneca": 0.25},
    "Jalon Agarre Neutro":                {"dorsal": 1.0, "biceps": 0.5, "flexor_muneca": 0.25},
    # pullover: dorsal aislado, sin biceps (brazo extendido)
    "Pullover en Polea Alta":             {"dorsal": 1.0, "pecho_inf": 0.25, "abdomen": 0.25},
    # ── Dominante de rodilla ─────────────────────────────────────────────────
    "Sentadilla Libre con Barra":         {"cuadriceps": 1.0, "gluteo": 0.75, "aductor": 0.5, "lumbar": 0.25},
    "Prensa de Piernas 45 grados":        {"cuadriceps": 1.0, "gluteo": 0.5, "aductor": 0.25},
    "Hack Squat (Maquina)":               {"cuadriceps": 1.0, "gluteo": 0.5},
    "Sentadilla Bulgara con Mancuernas":  {"cuadriceps": 1.0, "gluteo": 0.75, "aductor": 0.25},
    "Zancadas con Mancuernas":            {"cuadriceps": 1.0, "gluteo": 0.75},
    "Sentadilla con Mancuernas (Goblet)": {"cuadriceps": 1.0, "gluteo": 0.5, "abdomen": 0.25},
    "Step Up con Mancuernas":             {"cuadriceps": 1.0, "gluteo": 0.75},
    "Sentadilla Frontal con Barra":       {"cuadriceps": 1.0, "gluteo": 0.5, "abdomen": 0.5, "lumbar": 0.25},
    "Extensiones de Cuadriceps (Maquina)": {"cuadriceps": 1.0},
    # ── Dominante de cadera ──────────────────────────────────────────────────
    "Hip Thrust con Barra":               {"gluteo": 1.0, "isquios": 0.5, "cuadriceps": 0.25},
    "Peso Muerto Rumano con Barra":       {"isquios": 1.0, "gluteo": 0.75, "lumbar": 0.5, "flexor_muneca": 0.5, "espalda_alta": 0.25},
    "Peso Muerto Rumano con Mancuernas":  {"isquios": 1.0, "gluteo": 0.75, "lumbar": 0.5, "flexor_muneca": 0.5},
    "Peso Muerto Convencional":           {"gluteo": 1.0, "isquios": 0.75, "lumbar": 0.75, "cuadriceps": 0.25, "flexor_muneca": 0.75},
    "Peso Muerto Sumo con Barra":         {"gluteo": 1.0, "aductor": 0.75, "isquios": 0.5, "cuadriceps": 0.5, "lumbar": 0.5, "flexor_muneca": 0.75},
    "Extensiones Lumbares en Maquina":    {"lumbar": 1.0, "gluteo": 0.5, "isquios": 0.5},
    "Hiperextension con Lastre":          {"lumbar": 1.0, "gluteo": 0.5, "isquios": 0.5},
    "Hiperextension Inversa":             {"lumbar": 1.0, "gluteo": 0.75, "isquios": 0.5},
    # ── Isquios (flexion de rodilla) ─────────────────────────────────────────
    "Curl de Isquios Tumbado (Maquina)":  {"isquios": 1.0, "gemelo": 0.25},
    "Curl de Isquios Sentado (Maquina)":  {"isquios": 1.0},
    "Curl Nordico":                       {"isquios": 1.0, "gemelo": 0.25},
    # ── Hombro lateral ───────────────────────────────────────────────────────
    "Elevaciones Laterales Mancuernas":   {"delt_lat": 1.0, "trapecio_sup": 0.25},
    "Elevaciones Laterales Polea Baja":   {"delt_lat": 1.0, "trapecio_sup": 0.25},
    "Elevaciones Laterales en Maquina":   {"delt_lat": 1.0, "trapecio_sup": 0.25},
    # ── Hombro posterior / manguito ──────────────────────────────────────────
    "Face Pull Polea Alta":               {"delt_post": 1.0, "espalda_alta": 0.5, "trapecio_sup": 0.25, "manguito": 0.5},
    "Pec Deck Invertido":                 {"delt_post": 1.0, "espalda_alta": 0.5},
    "Pajaros con Mancuernas":             {"delt_post": 1.0, "espalda_alta": 0.25},
    # ── Rotadores / manguito ─────────────────────────────────────────────────
    "Rotacion Externa en Polea":          {"manguito": 1.0, "delt_post": 0.25},
    "Rotacion Externa con Mancuerna":     {"manguito": 1.0, "delt_post": 0.25},
    "Cubanos con Mancuernas":             {"manguito": 1.0, "delt_post": 0.5, "delt_lat": 0.25, "trapecio_sup": 0.25},
    # ── Abductor / gluteo medio ──────────────────────────────────────────────
    "Abduccion de Cadera en Maquina":     {"gluteo_med": 1.0, "gluteo": 0.25},
    "Abduccion de Cadera en Polea":       {"gluteo_med": 1.0, "gluteo": 0.25},
    "Caminata Lateral con Banda":         {"gluteo_med": 1.0},
    # ── Aductor ──────────────────────────────────────────────────────────────
    "Aduccion de Cadera en Maquina":      {"aductor": 1.0},
    "Sentadilla Sumo con Mancuerna":      {"aductor": 1.0, "cuadriceps": 0.5, "gluteo": 0.5},
    # zancada lateral: estira el aductor de la pierna de apoyo bajo carga
    "Zancada Lateral con Mancuerna":      {"aductor": 1.0, "gluteo": 0.5, "cuadriceps": 0.5},
    # ── Gluteo aislado (patada / kickback) ───────────────────────────────────
    "Patada de Gluteo en Polea":          {"gluteo": 1.0, "isquios": 0.25},
    "Patada de Gluteo en Maquina":        {"gluteo": 1.0, "isquios": 0.25},
    "Puente de Gluteo a 1 Pierna":        {"gluteo": 1.0, "isquios": 0.5},
    # ── Trapecio ─────────────────────────────────────────────────────────────
    "Encogimientos con Mancuernas":       {"trapecio_sup": 1.0, "flexor_muneca": 0.5},
    "Encogimientos con Barra":            {"trapecio_sup": 1.0, "flexor_muneca": 0.5},
    "Encogimientos en Polea":             {"trapecio_sup": 1.0},
    # ── Biceps ───────────────────────────────────────────────────────────────
    "Curl Inclinado con Mancuernas":      {"biceps": 1.0},
    "Curl Predicador con Barra EZ":       {"biceps": 1.0, "flexor_muneca": 0.25},
    "Curl con Barra EZ":                  {"biceps": 1.0, "flexor_muneca": 0.25},
    "Curl con Mancuernas":                {"biceps": 1.0, "flexor_muneca": 0.25},
    "Curl Martillo con Mancuernas":       {"biceps": 0.75, "braquiorradial": 1.0},
    "Curl Polea Baja Cuerda":             {"biceps": 1.0, "flexor_muneca": 0.25},
    "Curl Concentrado":                   {"biceps": 1.0},
    # ── Triceps ──────────────────────────────────────────────────────────────
    "Extension Triceps Polea Cuerda":     {"triceps": 1.0},
    "Extension Triceps Polea Barra":      {"triceps": 1.0},
    "Press Frances con Barra EZ":         {"triceps": 1.0},
    "Extension Triceps sobre Cabeza":     {"triceps": 1.0},
    "Press Cerrado con Barra":            {"triceps": 1.0, "pecho_inf": 0.5, "delt_ant": 0.25},
    "Fondos en Banco":                    {"triceps": 1.0, "pecho_inf": 0.25, "delt_ant": 0.25},
    "Press Triceps en Maquina":           {"triceps": 1.0, "pecho_inf": 0.25, "delt_ant": 0.25},
    # ── Pantorrilla ──────────────────────────────────────────────────────────
    "Elevaciones de Pantorrilla De Pie":  {"gemelo": 1.0},
    "Elevaciones de Pantorrilla Sentado": {"gemelo": 1.0},
    "Elevacion de Pantorrilla en Prensa": {"gemelo": 1.0},
    # ── Antebrazo ────────────────────────────────────────────────────────────
    # el curl invertido es braquiorradial de motor y extensores en isometrico
    "Curl Invertido con Barra EZ":        {"braquiorradial": 1.0, "extensor_muneca": 0.75, "biceps": 0.5},
    "Farmer's Carry":                     {"flexor_muneca": 1.0, "trapecio_sup": 0.5, "abdomen": 0.25},
    "Curl de Muneca con Barra (Flexores)": {"flexor_muneca": 1.0},
    "Curl de Muneca Inverso (Extensores)": {"extensor_muneca": 1.0},
    "Pinzamiento de Disco":               {"flexor_muneca": 1.0},
    # el rodillo va en las dos direcciones: flexion Y extension
    "Rodillo de Muneca (Wrist Roller)":   {"flexor_muneca": 1.0, "extensor_muneca": 1.0},
    "Curl Zottman con Mancuernas":        {"braquiorradial": 1.0, "extensor_muneca": 0.75, "biceps": 0.75},
    "Extension de Muneca con Banda":      {"extensor_muneca": 1.0},
    # ── Core ─────────────────────────────────────────────────────────────────
    "Plancha Frontal":                    {"abdomen": 1.0},
    "Elevaciones de Piernas Colgado":     {"abdomen": 1.0, "flexor_muneca": 0.5},
    "Crunch en Polea Alta":               {"abdomen": 1.0},
    "Rueda Abdominal":                    {"abdomen": 1.0, "dorsal": 0.25},
    # cardio: no aporta estimulo hipertrofico a ningun submusculo. Sin esta
    # entrada, estimulo_de() caeria al fallback {musculo: 1.0} = abdomen.
    "Eliptica":                           {},
    "Bicicleta Estatica":                 {},
    "Caminata Inclinada":                 {},
    "Carrera Continua (Zona 2)":          {},
    "Carrera por Intervalos (HIIT / Tempo)": {},
    "Cuerda para Saltar / HIIT en Casa":  {},
    "Sprints (Velocidad Maxima)":         {},
    "Pallof Press en Polea":              {"abdomen": 1.0},
    # ── Ligas de resistencia (kit 10-50 lb + anclaje de puerta + tobilleras) ─
    "Press de Pecho con Liga (Anclaje Medio)":          {"pecho_inf": 1.0, "pecho_sup": 0.25, "delt_ant": 0.5, "triceps": 0.5},
    "Press Inclinado con Liga (Anclaje Bajo)":          {"pecho_sup": 1.0, "delt_ant": 0.5, "triceps": 0.5},
    "Flexiones con Liga":                               {"pecho_inf": 1.0, "triceps": 0.5, "delt_ant": 0.5, "abdomen": 0.25},
    "Cruces con Liga (Anclaje Alto)":                   {"pecho_inf": 1.0, "pecho_sup": 0.25},
    "Cruces Bajo-Alto con Liga (Anclaje Bajo)":         {"pecho_sup": 1.0, "delt_ant": 0.25},
    "Press Militar con Liga (Pisando)":                 {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5, "pecho_sup": 0.25},
    "Press Hombro Arrodillado con Liga":                {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5},
    "Press Unilateral de Hombro con Liga":              {"delt_ant": 1.0, "delt_lat": 0.5, "triceps": 0.5, "abdomen": 0.25},
    "Remo Sentado con Liga (Anclaje Bajo)":             {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "flexor_muneca": 0.25},
    "Remo Unilateral con Liga (Anclaje Medio)":         {"dorsal": 1.0, "espalda_alta": 0.75, "biceps": 0.5, "flexor_muneca": 0.25},
    "Remo Alto Espalda con Liga (Anclaje Medio)":       {"espalda_alta": 1.0, "delt_post": 0.5, "trapecio_sup": 0.25, "biceps": 0.25},
    "Remo Inclinado con Liga (Pisando)":                {"espalda_alta": 1.0, "dorsal": 0.75, "biceps": 0.5, "lumbar": 0.25, "flexor_muneca": 0.5},
    "Jalon al Pecho con Liga (Anclaje Alto)":           {"dorsal": 1.0, "espalda_alta": 0.25, "biceps": 0.5, "flexor_muneca": 0.25},
    "Jalon Agarre Neutro con Liga (Anclaje Alto)":      {"dorsal": 1.0, "biceps": 0.5, "flexor_muneca": 0.25},
    "Jalon Unilateral con Liga (Anclaje Alto)":         {"dorsal": 1.0, "espalda_alta": 0.25, "biceps": 0.5, "flexor_muneca": 0.25},
    "Pullover con Liga (Anclaje Alto)":                 {"dorsal": 1.0, "pecho_inf": 0.25, "abdomen": 0.25},
    "Sentadilla Bulgara con Liga":                      {"cuadriceps": 1.0, "gluteo": 0.75, "aductor": 0.25},
    "Spanish Squat con Liga (Anclaje Bajo)":            {"cuadriceps": 1.0, "gluteo": 0.25},
    "Sentadilla Frontal con Liga":                      {"cuadriceps": 1.0, "gluteo": 0.5, "abdomen": 0.25},
    "Zancada Inversa con Liga":                         {"cuadriceps": 1.0, "gluteo": 0.75},
    "Extension de Cuadriceps con Liga (Tobillera)":     {"cuadriceps": 1.0},
    "Puente de Gluteo con Liga":                        {"gluteo": 1.0, "isquios": 0.5, "cuadriceps": 0.25},
    "Peso Muerto Rumano con Liga (Agarre Corto)":       {"isquios": 1.0, "gluteo": 0.75, "lumbar": 0.5, "flexor_muneca": 0.5},
    "Peso Muerto Rumano a 1 Pierna con Liga":           {"isquios": 1.0, "gluteo": 0.75, "gluteo_med": 0.25, "lumbar": 0.25},
    "Pull-Through de Cadera con Liga (Anclaje Bajo)":   {"gluteo": 1.0, "isquios": 0.75, "lumbar": 0.25},
    "Extension Lumbar Sentado con Liga (Anclaje Bajo)": {"lumbar": 1.0, "gluteo": 0.25},
    "Curl Femoral Sentado con Liga (Tobillera)":        {"isquios": 1.0},
    "Curl Femoral Tumbado con Liga (Tobillera)":        {"isquios": 1.0, "gemelo": 0.25},
    "Elevacion Lateral Unilateral con Liga (Anclaje Bajo)": {"delt_lat": 1.0, "trapecio_sup": 0.25},
    "Elevaciones Laterales con Liga (Pisando)":         {"delt_lat": 1.0, "trapecio_sup": 0.25},
    "Face Pull con Liga (Anclaje Alto)":                {"delt_post": 1.0, "espalda_alta": 0.5, "trapecio_sup": 0.25, "manguito": 0.5},
    "Pajaros con Liga (Anclaje Medio)":                 {"delt_post": 1.0, "espalda_alta": 0.25},
    "Rotacion Externa con Liga (Anclaje Medio)":        {"manguito": 1.0, "delt_post": 0.25},
    "Abduccion de Cadera con Liga (Tobillera)":         {"gluteo_med": 1.0, "gluteo": 0.25},
    "Aduccion de Cadera con Liga (Tobillera)":          {"aductor": 1.0},
    "Sentadilla Sumo con Liga":                         {"aductor": 1.0, "cuadriceps": 0.5, "gluteo": 0.5},
    "Patada de Gluteo con Liga (Tobillera)":            {"gluteo": 1.0, "isquios": 0.25},
    "Patada Diagonal de Gluteo con Liga (Tobillera)":   {"gluteo": 1.0, "gluteo_med": 0.5},
    "Encogimientos con Liga (Pisando)":                 {"trapecio_sup": 1.0, "flexor_muneca": 0.25},
    "Curl Bayesian con Liga (Anclaje Bajo)":            {"biceps": 1.0},
    "Curl de Biceps con Liga (Pisando)":                {"biceps": 1.0, "flexor_muneca": 0.25},
    "Curl Martillo con Liga":                           {"biceps": 0.75, "braquiorradial": 1.0},
    "Extension Triceps sobre Cabeza con Liga (Anclaje Medio)": {"triceps": 1.0},
    "Extension de Triceps con Liga (Anclaje Alto)":     {"triceps": 1.0},
    "Patada de Triceps con Liga (Anclaje Medio)":       {"triceps": 1.0},
    "Elevacion de Pantorrilla De Pie con Liga":         {"gemelo": 1.0},
    "Elevacion de Pantorrilla Sentado con Liga":        {"gemelo": 1.0},
    "Elevacion de Pantorrilla a 1 Pierna":              {"gemelo": 1.0},
    "Curl Invertido con Liga":                          {"braquiorradial": 1.0, "extensor_muneca": 0.75, "biceps": 0.5},
    "Curl de Muneca con Liga (Flexores)":               {"flexor_muneca": 1.0},
    "Curl de Muneca Inverso con Liga (Extensores)":     {"extensor_muneca": 1.0},
    "Pallof Press con Liga (Anclaje Medio)":            {"abdomen": 1.0},
    "Crunch Arrodillado con Liga (Anclaje Alto)":       {"abdomen": 1.0},
    "Lenador (Woodchopper) con Liga":                   {"abdomen": 1.0},
    "Dead Bug Abdominal":                               {"abdomen": 1.0},
}


# ── Alias historicos ─────────────────────────────────────────────────────────
# Nombres con los que se REGISTRARON ejercicios antes de que el catalogo los
# renombrara. Sin esto, el historial de esos ejercicios queda huerfano: el motor
# no reconoce que "Remo Sentado en Polea" y "Remo en Polea Baja Agarre Neutro"
# son el mismo, lo presenta como nuevo y SIN peso sugerido, y la referencia del
# usuario (35 kg) se pierde. Solo se mapean equivalencias claras (mismo
# movimiento y agarre); ante la duda, mejor sin peso que con uno equivocado.
# Claves en minusculas y sin tildes (como las normaliza el motor).
ALIAS_HISTORICOS: dict[str, str] = {
    "remo sentado en polea":   "Remo en Polea Baja Agarre Neutro",
    "remo en maquina (t-bar)": "Remo en Punta (T-Bar)",
    "elevaciones laterales":   "Elevaciones Laterales Mancuernas",
}


SUFIJO_ASISTIDA = " (Asistida)"


def nombre_canonico(nombre: str) -> str:
    """Nombre actual del catalogo para un nombre registrado en el historial.
    "Dominadas (Asistida)" es Dominadas en maquina asistida (planificar.py
    convierte la ayuda en carga real; aqui solo se unifica el nombre)."""
    clave = str(nombre).strip().lower()
    if clave.endswith(SUFIJO_ASISTIDA.lower()):
        return str(nombre).strip()[: -len(SUFIJO_ASISTIDA)].strip()
    return ALIAS_HISTORICOS.get(clave, nombre)


def estimulo_de(e: Ejercicio) -> dict[str, float]:
    """Perfil de estimulo por submusculo de un ejercicio (con fallback seguro
    al musculo primario si un ejercicio nuevo aun no esta ponderado)."""
    return ESTIMULOS.get(e.nombre, {e.musculo: 1.0})


# Bisagras de cadera con carga AXIAL sobre la columna (erectores espinales muy
# exigidos). Apilar varias el mismo dia es fatiga sistemica y riesgo lumbar,
# aunque el volumen por submusculo no supere el techo. El Hip Thrust (espalda
# apoyada) y el Curl Femoral (sin carga espinal) NO son axiales.
BISAGRA_AXIAL: frozenset[str] = frozenset({
    "Peso Muerto Rumano con Barra",
    "Peso Muerto Rumano con Mancuernas",
    "Peso Muerto Convencional",
    "Peso Muerto Sumo con Barra",
    "Peso Muerto Rumano con Liga (Agarre Corto)",
})

# Lo que solo tiene sentido entrenando en casa: las ligas y estos de peso
# corporal o al aire libre. En un plan de gym no entran, ni siquiera a la
# rotacion: agregarlos a la lista recorria la eleccion de los demas.
SOLO_CASA: frozenset[str] = frozenset({
    "Elevacion de Pantorrilla a 1 Pierna",
    "Dead Bug Abdominal",
    "Carrera Continua (Zona 2)",
    "Carrera por Intervalos (HIIT / Tempo)",
    "Cuerda para Saltar / HIIT en Casa",
    "Sprints (Velocidad Maxima)",
})


def es_de_casa(e: "Ejercicio") -> bool:
    return e.equipo == "liga" or e.nombre in SOLO_CASA


def se_puede_en_casa(e: "Ejercicio") -> bool:
    """Ligas, lo de casa y el peso corporal que no pide barra fija, paralelas ni discos."""
    return es_de_casa(e) or (e.equipo == "peso_corporal" and e.nombre not in REQUIERE_ESTACION_GYM)


# Ejercicios de peso_corporal que requieren estacion fija o accesorios de gym
# (barra de dominadas, paralelas, banco lumbar, disco, rodillo o rueda). Cuando
# entrenas en casa solo con ligas + anclaje de puerta + tobilleras, se filtran.
REQUIERE_ESTACION_GYM: frozenset[str] = frozenset({
    "Dominadas",
    "Fondos en Paralelas",
    "Hiperextension con Lastre",
    "Pinzamiento de Disco",
    "Rodillo de Muneca (Wrist Roller)",
    "Elevaciones de Piernas Colgado",
    "Rueda Abdominal",
})


# Ejercicios de PESO LIBRE donde el fallo muscular sin ayudante es peligroso por
# lo que pasa AL fallar, no por cuantos musculos trabajan: la barra queda sobre
# el pecho o cae hacia la cara, o una sentadilla/zancada cargada pierde la postura
# abajo. En el Bloque B ya se topaban a RPE 9 (todo el peso libre); el Bloque C no
# tenia ese guarda y en S3-S4 les tocaba rest-pause o drop set al fallo. Un curl,
# una elevacion lateral o un encogimiento al fallo si son seguros: se suelta y ya.
FALLO_LIBRE_INSEGURO: frozenset[str] = frozenset({
    "Press Cerrado con Barra",        # barra sobre el pecho/cuello
    "Press Frances con Barra EZ",     # "rompecraneos": la barra cae hacia la frente
    "Sentadilla Sumo con Mancuerna",  # sentadilla cargada: se rompe la postura abajo
    "Zancada Lateral con Mancuerna",  # zancada cargada: valgo de rodilla, equilibrio
})


def es_axial(e: Ejercicio) -> bool:
    """True si el ejercicio carga axialmente la columna (peso muerto / RDL)."""
    return e.nombre in BISAGRA_AXIAL
