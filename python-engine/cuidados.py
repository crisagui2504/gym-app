"""Perfiles que necesitan ir con cuidado: quien nunca ha entrenado, tiene la presion
alta controlada, molestias de espalda baja o ciatica, o poco apetito por un tratamiento.

Todo es OPCIONAL. Se enciende con estas claves de config_usuario.json; sin ellas
el motor hace exactamente lo de siempre:

  cuidados      lista con "principiante", "presion", "espalda" y/o "apetito"
  sexo          "mujer" | "hombre"   } con las tres, las calorias salen de tu cuerpo
  edad          anos                 } (Mifflin-St Jeor) y no de g/kg x peso, que con
  estatura_cm   cm                   } obesidad se pasa por mas de 1,000 kcal
  actividad     "sedentaria" | "ligera" | "activa" (fuera del ejercicio)
  kcal_deficit  kcal al dia por debajo de tu gasto. 0 = mantener, que es como empieza
                quien tiene un tratamiento, hasta que su medico apruebe bajar

No es un tratamiento ni reemplaza al medico: baja la exigencia y avisa cuando parar.

De donde sale cada numero (docs/CAMBIOS_EVIDENCIA.md, seccion DF):
  - Presion alta: pesas 2-3 dias, 8-10 ejercicios, 40-50 % del maximo al empezar, sin
    aguantar el aire, mas cardio moderado (ACSM, FITT para hipertension). No entrenar
    con 180/110 o mas en reposo.
  - Quien no ha entrenado: 1 serie de 10-15 y de ahi subir.
  - Poco apetito por tratamiento (GLP-1): 1.2-1.6 g/kg de proteina sobre peso AJUSTADO
    (80-120 g al dia), pesas 3 veces por semana y nunca bajo 1,200 kcal (mujeres).
"""
from __future__ import annotations

from plan_template import Fila

POSIBLES = ("principiante", "presion", "espalda", "apetito")
TECNICA = "Tradicional Suave"      # la app la muestra como "te deben sobrar 4 repeticiones"
RPE_SUBE = 7.0                     # con esto o menos (te sobraron 3+) se puede subir el peso
PLACA = 2.5                        # kg que sube o baja de una semana a otra, como mucho
PROT_G_KG = (1.2, 1.6)             # sobre el peso de referencia
FACTOR = {"sedentaria": 1.3, "ligera": 1.45, "activa": 1.6}       # gasto del dia / metabolismo, ya con el plan
KCAL_PISO = {"mujer": 1200, "hombre": 1500}
TENDENCIA_SEM = (-1.0, 0.25)       # % del peso por semana: bajar mas rapido que eso cuesta musculo


def de(cfg: dict) -> set[str]:
    """Los cuidados encendidos en esta config (vacio = perfil de siempre)."""
    return {c for c in (cfg.get("cuidados") or []) if c in POSIBLES}


# ── cuerpo: calorias y proteina ──────────────────────────────────────────────
def persona(cfg: dict) -> dict | None:
    """{sexo, edad, cm} si estan los tres y son creibles; None = cuentas de siempre."""
    try:
        sexo, edad, cm = cfg.get("sexo"), int(cfg.get("edad") or 0), float(cfg.get("estatura_cm") or 0)
    except (TypeError, ValueError):
        return None
    return {"sexo": sexo, "edad": edad, "cm": cm} if sexo in KCAL_PISO and 18 <= edad <= 95 and 130 <= cm <= 220 else None


def peso_referencia(cfg: dict, peso: float) -> float:
    """El peso con el que se calcula la proteina: arriba de un IMC de 25, el ajustado (el de
    IMC 25 mas la cuarta parte de lo que sobra). El tejido graso casi no pide proteina, y con
    el peso real salian mas de 200 g al dia. Sin escalon: al bajar de peso la meta baja poco a
    poco, no salta de un dia a otro."""
    p = persona(cfg)
    if not p:
        return peso
    sano = 25 * (p["cm"] / 100) ** 2
    return min(peso, sano + 0.25 * (peso - sano))


def metabolismo(cfg: dict, peso: float) -> float:
    """kcal en reposo, Mifflin-St Jeor: la que mejor le atina tambien con obesidad (Frankenfield 2005)."""
    p = persona(cfg)
    return 10 * peso + 6.25 * p["cm"] - 5 * p["edad"] + (-161 if p["sexo"] == "mujer" else 5)


def gasto(cfg: dict, peso: float) -> float:
    return metabolismo(cfg, peso) * FACTOR.get(cfg.get("actividad") or "sedentaria", FACTOR["sedentaria"])


def kcal_piso(cfg: dict, peso: float) -> int:
    """Nunca menos que esto: ni el minimo por sexo ni tu metabolismo en reposo."""
    return int(round(max(KCAL_PISO[persona(cfg)["sexo"]], metabolismo(cfg, peso)) / 10) * 10)


def kcal_meta(cfg: dict, peso: float) -> int:
    deficit = max(0, int(cfg.get("kcal_deficit") or 0))
    return max(kcal_piso(cfg, peso), int(round((gasto(cfg, peso) - deficit) / 10) * 10))


def referencias(cfg: dict) -> dict:
    """Hierro y calcio (mg al dia) por sexo y edad (NIH). Vacio sin esos datos."""
    p = persona(cfg)
    if not p:
        return {}
    mujer = p["sexo"] == "mujer"
    return {"hierro": 18 if mujer and p["edad"] <= 50 else 8,
            "calcio": 1200 if p["edad"] > (50 if mujer else 70) else 1000}


def nota_menu(cfg: dict) -> str:
    """Lo que un nutriologo le diria, en una linea (va antes de la nota del menu)."""
    c, partes = de(cfg), []
    if "apetito" in c:
        partes.append("Si tienes poca hambre, come primero la proteína y parte la comida en dos. Toma agua durante el día.")
    if "presion" in c:
        partes.append("Cocina con poca sal. No uses sustitutos de sal con potasio sin preguntarle a tu médico.")
    return " ".join(partes)


# ── entrenamiento: tres dias de maquinas, dos de cardio suave ────────────────
_AIRE = "Suelta el aire al hacer fuerza; no lo aguantes."
# (ejercicio, bloque, reps, descanso, nota). Todo sentado, con respaldo o con el pecho
# apoyado: nada de barra, peso muerto, abdominales con carga ni peso sobre la espalda.
# La prensa y el press se repiten en la semana a proposito: practicar lo mismo es como
# mas rapido se aprende.
_B, _C, _CORE = "B - Volumen", "C - Aislamiento", "Core"
_PRENSA = ("Prensa de Piernas 45 grados", _B, (10, 15), 90,
           f"Cadera y espalda pegadas al respaldo; baja solo hasta donde no se despeguen. No estires de golpe las rodillas. {_AIRE}")
_PECHO = ("Press Pecho en Maquina", _B, (10, 15), 90, f"Manijas a la altura del pecho. Regresa despacio, contando 3. {_AIRE}")
_REMO = ("Remo en Maquina Martillo", _B, (10, 15), 90, f"Pecho apoyado en el cojín. Jala con los codos y junta los omóplatos. {_AIRE}")
_ISQUIOS = ("Curl de Isquios Sentado (Maquina)", _C, (12, 15), 75,
            "Espalda en el respaldo, sin tirones. Si sientes corriente o adormecimiento en la pierna, para y cambia de máquina.")
_ABRE = ("Abduccion de Cadera en Maquina", _C, (12, 15), 60, "Abre despacio, pausa de 1 segundo sin dejar de respirar y regresa lento.")
_PALLOF = ("Pallof Press en Polea", _CORE, (8, 10), 60,
           "De lado a la polea, cable al pecho. Estira los brazos soltando el aire, 2 segundos, y regresa. Luego el otro lado.")
SEMANA = {
    1: ("Cuerpo Completo A (Suave)", [
        _PRENSA, _PECHO, _REMO, _ISQUIOS, _ABRE,
        ("Extension Triceps Polea Cuerda", _C, (12, 15), 60, f"Codos pegados al cuerpo; baja la cuerda y regresa lento. {_AIRE}"),
        _PALLOF]),
    3: ("Cuerpo Completo B (Suave)", [
        ("Jalon Agarre Neutro", _B, (10, 15), 90, f"Lleva las manijas al pecho, nunca detrás de la nuca. Sin balancearte. {_AIRE}"),
        ("Press Hombro en Maquina", _B, (10, 15), 90, f"Espalda en el respaldo. Sube sin trabar los codos y con poco peso. {_AIRE}"),
        ("Patada de Gluteo en Maquina", _C, (12, 15), 75, "Pecho apoyado. Empuja el talón hacia atrás sin arquear la espalda. Termina un lado y sigue el otro."),
        ("Aduccion de Cadera en Maquina", _C, (12, 15), 60, "Cierra despacio y regresa lento, solo hasta donde sea cómodo."),
        ("Elevaciones de Pantorrilla Sentado", _C, (12, 15), 60, "Sube, pausa de 1 segundo y baja lento."),
        ("Pec Deck Invertido", _C, (12, 15), 60, "Pecho apoyado. Abre los brazos con los codos suaves. Poco peso: es para la postura."),
        ("Curl Polea Baja Cuerda", _C, (12, 15), 60, "Codos quietos junto al cuerpo. Sube sin columpiarte y baja lento.")]),
    5: ("Cuerpo Completo C (Suave)", [
        _PRENSA, _REMO, _PECHO, _ISQUIOS, _ABRE,
        ("Elevaciones Laterales en Maquina", _C, (12, 15), 60, "Sube los codos hasta la altura del hombro, no más. Poco peso y sin encoger el cuello."),
        _PALLOF]),
}
CARDIO = {2: "Bicicleta Estatica", 4: "Caminata en Banda"}
# minutos por semana del ciclo: se sube de 5 en 5 (OMS: la meta a meses es 150 min por semana)
_MIN_CARDIO = {1: (10, 15), 2: (15, 20), 3: (20, 25), 4: (25, 30)}
_NOTA_CARDIO = ("A un ritmo en el que puedas platicar. {extra}Termina con 3 min más lento: si paras de golpe, la presión puede bajar "
                "y marearte.")


def plan_semanal(cfg: dict, ciclo: int = 0) -> list[Fila]:
    """La semana completa. Primer ciclo: 1 serie la semana 1 (aprender las maquinas) y 2
    despues. Del segundo en adelante, 3 en los ejercicios grandes."""
    primero = ciclo <= 0
    filas: list[Fila] = []
    for dia, (nombre, ejercicios) in SEMANA.items():
        for orden, (ej, bloque, (lo, hi), descanso, nota) in enumerate(ejercicios, 1):
            despues = 2 if primero or bloque != _B else 3
            for semanas, series in (((1,), 1 if primero else 2), ((2, 3, 4), despues)):
                filas.append(Fila(dia, nombre, bloque, orden, ej, TECNICA, series, lo, hi, descanso, None, nota, semanas=semanas))
    for dia, ej in CARDIO.items():
        extra = "Sin inclinación. " if ej == "Caminata en Banda" else "Asiento alto y poca resistencia. "
        for sem, (lo, hi) in _MIN_CARDIO.items():
            mas = 0 if primero else 15
            filas.append(Fila(dia, "Cardio Suave", "Cardio", 1, ej, "Zona 2", 1, lo + mas, hi + mas, None, None,
                              _NOTA_CARDIO.format(extra=extra), semanas=(sem,)))
    for dia in (6, 7):
        filas.append(Fila(dia, "Descanso Activo", "Descanso", 1, "Descanso Activo", None, 0, None, None, None, None,
                          "Camina de 10 a 20 min a tu paso. Si hay baile o zumba, cuenta como tu actividad del día: a tu ritmo y sin saltos."))
    filas.sort(key=lambda f: (f.dia, f.orden))
    return filas


def es_suave(tecnica: str | None) -> bool:
    return "suave" in (tecnica or "").lower()


def siguiente_peso(lp: tuple | None, fila: Fila, semana: int) -> float | None:
    """El peso de esta semana desde la ultima marca `lp` = (kg, reps, rpe): una placa mas solo
    si completo las repeticiones y le sobraron 3 o mas; una menos si le costo mucho. No pasa
    por el modelo de fuerza, que con pocos datos da saltos mas grandes."""
    if lp is None or not lp[0] or lp[0] <= 0:
        return None
    peso, reps, rpe = lp
    if semana == 5:                                    # semana ligera: lo mismo, con menos series
        return peso
    if reps < (fila.reps_min or 1) or rpe >= 9:
        return max(PLACA, peso - PLACA)
    return peso + PLACA if reps >= (fila.reps_max or 15) and rpe <= RPE_SUBE else peso


def nota_primera_vez(nota: str | None) -> str:
    """Sin historial no se inventa un peso: se dice como encontrarlo."""
    return f"Primera vez: usa la placa más ligera. Si al terminar te sobran más de 5, sube una. {nota or ''}".strip()


# maquinas y poleas que no van en este perfil: cargan la columna o la doblan con peso
_EVITAR = frozenset({"Hack Squat (Maquina)", "Extensiones Lumbares en Maquina", "Hiperextension Inversa",
                     "Crunch en Polea Alta", "Encogimientos en Polea"})


def permitido(ej) -> bool:
    """Con que se puede cambiar un ejercicio (te dolio o pusiste "usar siempre")."""
    return ej.equipo in ("maquina", "polea") and ej.nombre not in _EVITAR
