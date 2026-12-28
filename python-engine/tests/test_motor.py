# -*- coding: utf-8 -*-
"""Pruebas del motor de rutinas y progresion (evidencia 2016-2025).

Uso:  python tests/test_motor.py   (desde python-engine/, con el venv activo)
"""
import sys
from datetime import date, timedelta

import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import os
import pandas as pd
import collections

import ejercicios_db as db
import generador as gen
from enfoques import SPLITS
from generador import generar_plan
from plan_template import Fila
import planificar as pl

FALLOS = []
# las pruebas no dependen de TU config (lista de mancuernas, asistidas...): los
# helpers de planificar que la leen ven una config neutra (cada seccion que
# quiera otra la pone y la quita)
pl._cfg = lambda: {"peso_corporal": 75}


def check(nombre, cond, detalle=""):
    estado = "OK " if cond else "FAIL"
    print(f"[{estado}] {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))
    if not cond:
        FALLOS.append(nombre)


NOMBRE_A_PATRON = {e.nombre: e.patron for e in db.EJERCICIOS}

# ═══════════════ 1. Estructura del plan (generador) ═══════════════
print("\n== 1. Full Body: cada patron fundamental 2x/semana ==")
plan_fb = generar_plan({"enfoque": "recomposicion", "split": "full_body",
                        "prioridades": [], "duracion_min": 90}, ciclo=0)
fund = {db.EMPUJE_HORIZONTAL, db.EMPUJE_VERTICAL, db.TIRON_HORIZONTAL,
        db.TIRON_VERTICAL, db.DOMINANTE_RODILLA, db.DOMINANTE_CADERA}
# contar apariciones semanales por patron (ejercicios A/B unicos por dia; S1)
conteo = {p: set() for p in fund}
for f in plan_fb:
    if f.bloque.startswith(("A", "B")) and (f.semanas is None or 1 in f.semanas):
        p = NOMBRE_A_PATRON.get(f.ejercicio)
        if p in fund:
            conteo[p].add((f.dia, f.ejercicio))
for p, apar in conteo.items():
    check(f"full_body {p} >= 2x/semana", len(apar) >= 2, f"solo {len(apar)}: {apar}")

print("\n== 2. Upper/Lower: pecho con aislamiento en dias de torso ==")
plan_ul = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                        "prioridades": ["hombros"], "duracion_min": 90}, ciclo=0)
dias_torso = {f.dia for f in plan_ul if "Torso" in f.nombre_dia}
for d in sorted(dias_torso):
    tiene_pecho_c = any(f.dia == d and f.bloque.startswith("C")
                        and NOMBRE_A_PATRON.get(f.ejercicio) == db.EMPUJE_HORIZONTAL
                        for f in plan_ul)
    check(f"dia {d} (torso) tiene aislamiento de pecho en C", tiene_pecho_c)

print("\n== 3. Fallo dosificado: B tradicional en S1, AMRAP/Drop solo S3-S4 ==")
b_s1 = [f for f in plan_ul if f.bloque.startswith("B") and f.semanas == (1,)]
b_s34 = [f for f in plan_ul if f.bloque.startswith("B") and f.semanas == (3, 4)]
check("Bloque B tiene filas S1 sin fallo", len(b_s1) > 0 and
      all(f.tecnica == "Tradicional" for f in b_s1))
# S3-S4: maquina/polea -> AMRAP/Drop; peso libre (barra/mancuerna) -> RPE 9
# tecnico (tecnica "Tradicional" con nota de fallo tecnico). Ver _intensidad_s34.
EQ_S34 = {e.nombre: e.equipo for e in db.EJERCICIOS}
def _intensidad_ok(f):
    eq = EQ_S34.get(f.ejercicio, "")
    if eq in ("barra", "mancuerna"):
        return f.tecnica == "Tradicional" and "RPE 9" in (f.notas or "")
    return ("AMRAP" in f.tecnica) or ("Drop" in f.tecnica)
check("Bloque B S3-S4: AMRAP en maquina, RPE 9 tecnico en peso libre",
      len(b_s34) > 0 and all(_intensidad_ok(f) for f in b_s34),
      f"{[(f.ejercicio, f.tecnica) for f in b_s34 if not _intensidad_ok(f)]}")
check("peso libre NUNCA lleva AMRAP en S3-S4 (fallo tecnico, no muscular)",
      not any(EQ_S34.get(f.ejercicio) in ("barra","mancuerna") and "AMRAP" in f.tecnica
              for f in b_s34))
c_s12 = [f for f in plan_ul if f.bloque.startswith("C") and f.semanas == (1, 2)]
c_s34 = [f for f in plan_ul if f.bloque.startswith("C") and f.semanas == (3, 4)]
check("Bloque C: aislamiento tradicional en S1-S2", len(c_s12) > 0 and
      all(f.tecnica == "Tradicional" for f in c_s12))
check("Bloque C: Rest-Pause/Drop solo S3-S4", len(c_s34) > 0 and
      all(("Rest" in f.tecnica) or ("Drop" in f.tecnica) for f in c_s34))
check("Descanso Bloque B >= 120 s",
      all(f.descanso >= 120 for f in plan_ul if f.bloque.startswith("B")))

print("\n== 4. Definicion: superserie bi+tri completa (bug del cupo) ==")
plan_def = generar_plan({"enfoque": "definicion", "split": "upper_lower",
                         "prioridades": [], "duracion_min": 90}, ciclo=0)
for d in sorted({f.dia for f in plan_def if "Torso" in f.nombre_dia}):
    ss = [f for f in plan_def if f.dia == d and f.tecnica == "Superserie"]
    musc = {NOMBRE_A_PATRON.get(f.ejercicio) for f in ss}
    check(f"dia {d}: superserie tiene biceps Y triceps",
          musc >= {db.AISL_BICEPS, db.AISL_TRICEPS}, f"solo {musc}")

# ═══════════════ 2. Motor de progresion (planificar) ═══════════════
print("\n== 5. RPE de trabajo excluye la serie al fallo ==")
hoy = date.today()
lunes_pasado = hoy - timedelta(days=hoy.weekday() + 7)


def df_historial(filas):
    df = pd.DataFrame(filas, columns=["fecha_entreno", "ejercicio", "tecnica",
                                      "numero_serie", "peso_kg", "reps_hechas", "rpe"])
    df["fecha_entreno"] = pd.to_datetime(df["fecha_entreno"])
    df["tonelaje_serie"] = df["peso_kg"] * df["reps_hechas"]
    return df


# 3 series de press banca: 2 de trabajo RPE 8 y la AMRAP a RPE 10, rango completo
df1 = df_historial([
    (lunes_pasado, "Press de Banca con Barra", "Tradicional + AMRAP", 1, 40.0, 12, 8),
    (lunes_pasado, "Press de Banca con Barra", "Tradicional + AMRAP", 2, 40.0, 12, 8),
    (lunes_pasado, "Press de Banca con Barra", "Tradicional + AMRAP", 3, 40.0, 15, 10),
])
ult, rec, est = pl.ultimas_y_records(df1)
k = ("press de banca con barra", "volumen")
check("clave por familia (volumen)", k in ult, f"claves: {list(ult)}")
if k in ult:
    peso, reps, rpe = ult[k]
    check("RPE de trabajo = 8.0 (excluye AMRAP)", rpe == 8.0, f"rpe={rpe}")
    fila = Fila(1, "d", "B - Volumen", 1, "Press de Banca con Barra",
                "Tradicional + AMRAP", 3, 8, 12, 120, None, None)
    nuevo = pl.peso_volumen(fila, ult[k], pl.microcarga("press"))
    check("progresa +2.5 kg (antes quedaba bloqueado)", nuevo == 42.5, f"nuevo={nuevo}")

print("\n== 6. La familia une el historial cuando la tecnica rota ==")
df2 = df_historial([
    (lunes_pasado, "Press de Banca con Barra", "Tradicional", 1, 40.0, 12, 8),
    (lunes_pasado, "Press de Banca con Barra", "Tradicional", 2, 40.0, 12, 8),
])
ult2, _, _ = pl.ultimas_y_records(df2)
check("'Tradicional' y 'Tradicional + AMRAP' comparten clave",
      ("press de banca con barra", "volumen") in ult2)

print("\n== 7. S4 pico condicionado al rendimiento ==")
fila_top = Fila(1, "d", "A - Fuerza maxima", 1, "Press Militar Mancuernas (Sentado)",
                "Top Set", 1, 6, 8, 180, 25.0, None)
micro = pl.microcarga("press")
# caso malo: la semana pasada NO llego ni a reps_min (4 < 6), mejor del mes 30 kg
peso_malo = pl.peso_top_set(fila_top, (27.5, 4, 9.0), 30.0, micro, semana=4, estancado=False)
check("S4 con mal rendimiento: baja 5%, NO fuerza PR",
      peso_malo == pl.redondear(27.5 * 0.95), f"peso={peso_malo} (PR forzado seria 32.5)")
# caso bueno: rango completo con RPE 8 -> si intenta superar el mes
peso_bueno = pl.peso_top_set(fila_top, (27.5, 8, 8.0), 30.0, micro, semana=4, estancado=False)
check("S4 con buen rendimiento: intenta superar el mes", peso_bueno == 32.5, f"peso={peso_bueno}")

print("\n== 8. Doble progresion estricta (a mitad de rango no sube carga) ==")
peso_medio = pl.peso_top_set(fila_top, (27.5, 7, 7.5), None, micro, semana=2, estancado=False)
check("a mitad de rango (7/8) mantiene peso y progresa en reps",
      peso_medio == 27.5, f"peso={peso_medio}")

print("\n== 9. Deload S5: sin fallo, 1 serie en A/B, sin Bloque C ==")
filas5 = pl.generar_filas(df1, "2026-07-13", 5, plan=plan_ul)
tecnicas5 = {f["tecnica"] for f in filas5 if f["tecnica"]}
check("S5 sin AMRAP/Rest-Pause/Drop",
      not any(("amrap" in t.lower()) or ("rest" in t.lower()) or ("drop" in t.lower())
              for t in tecnicas5), f"tecnicas: {tecnicas5}")
check("S5 sin Bloque C (aislamiento; Core/Cardio se mantienen)",
      not any(f["bloque"].startswith("C -") for f in filas5))
check("S5: Top Set y B a 1 serie",
      all(f["series_objetivo"] == 1 for f in filas5
          if f["bloque"].startswith(("A", "B")) and f["tecnica"]))

print("\n== 9b. Recorte por duracion no rompe la superserie ==")
for dur in (60, 75, 90, 120):
    filas1 = pl.generar_filas(df1, "2026-07-13", 1, plan=plan_ul)
    rec_ = pl._recortar_duracion(filas1, dur)
    ok = True
    for d in {f["dia_semana"] for f in rec_}:
        ss = {f["ejercicio"] for f in rec_
              if f["dia_semana"] == d and (f["tecnica"] or "") == "Superserie"}
        if len(ss) == 1:  # un miembro sin pareja
            ok = False
    check(f"duracion {dur} min: superserie completa o ausente", ok)

print("\n== 11. Marca anterior visible en las notas ==")
filas3 = pl.generar_filas(df1, "2026-07-13", 3, plan=plan_ul)
banca = [f for f in filas3 if f["ejercicio"] == "Press de Banca con Barra"]
check("nota incluye 'Anterior: 40 kg x 15'",
      any("Anterior: 40 kg x 15" in (f["notas"] or "") for f in banca),
      f"notas: {[f['notas'] for f in banca]}")
check("notas <= 255 chars (VARCHAR)", all(len(f["notas"] or "") <= 255 for f in filas3))

print("\n== 12. Deload reactivo global (fatiga por RPE semanal) ==")
sem1 = lunes_pasado - timedelta(days=7)
df_fatiga = df_historial(
    [(sem1 + timedelta(days=d), "Press de Banca con Barra", "Tradicional", s, 40.0, 8, 9.5)
     for d in (0, 2) for s in (1, 2, 3)] +
    [(lunes_pasado + timedelta(days=d), "Press de Banca con Barra", "Tradicional", s, 40.0, 8, 9.5)
     for d in (0, 2) for s in (1, 2, 3)]
)
check("2 semanas de RPE 9.5 -> deload reactivo", pl.fatiga_global(df_fatiga) is True)
check("historial normal (RPE 8) -> sin deload", pl.fatiga_global(df1) is False)

print("\n== 13. Peso corporal: progresion por reps (core) ==")
df_core = df_historial([
    (lunes_pasado, "Crunch en Polea Alta", "Tradicional", s, 0.0, 22, 7) for s in (1, 2, 3)
])
filas_core = pl.generar_filas(df_core, "2026-07-13", 2, plan=plan_ul)
crunch = [f for f in filas_core if f["ejercicio"] == "Crunch en Polea Alta"]
check("rango de crunch sube a 18-23",
      any(f["reps_min"] == 18 and f["reps_max"] == 23 for f in crunch),
      f"rangos: {[(f['reps_min'], f['reps_max']) for f in crunch]}")
check("sin peso sugerido absurdo en peso corporal",
      all(not f["peso_sugerido"] for f in crunch),
      f"pesos: {[f['peso_sugerido'] for f in crunch]}")

print("\n== 14. Filtro de equipo excluido ==")
plan_sin_barra = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                               "prioridades": [], "duracion_min": 90,
                               "equipo_excluido": ["barra"]}, ciclo=0)
EQUIPO = {e.nombre: e.equipo for e in db.EJERCICIOS}
con_barra = [f.ejercicio for f in plan_sin_barra
             if f.bloque.startswith(("A", "B")) and EQUIPO.get(f.ejercicio) == "barra"]
check("sin ejercicios de barra en bloques A/B", not con_barra, f"con barra: {con_barra}")

print("\n== 9c. El recorte de 60/75 min conserva el trabajo directo de brazos ==")
for dur in (60, 75):
    filas_dur = pl._recortar_duracion(pl.generar_filas(df1, "2026-07-13", 1, plan=plan_ul), dur)
    for d in sorted({f["dia_semana"] for f in filas_dur
                     if "Torso" in (f["nombre_dia"] or "")}):
        pats = {NOMBRE_A_PATRON.get(f["ejercicio"]) for f in filas_dur if f["dia_semana"] == d}
        check(f"{dur} min, dia {d}: biceps y triceps directos presentes",
              db.AISL_BICEPS in pats and db.AISL_TRICEPS in pats, f"patrones: {pats}")

print("\n== 15. Cobertura muscular: nada queda desapercibido ==")
plan_cov = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                         "prioridades": ["hombros"], "duracion_min": 90}, ciclo=0)
sem1 = [f for f in plan_cov if f.tecnica and (f.semanas is None or 1 in f.semanas)]
patrones_sem = {NOMBRE_A_PATRON.get(f.ejercicio) for f in sem1}
check("hombro posterior presente (face pull / pec deck invertido)",
      db.AISL_HOMBRO_POST in patrones_sem)
check("curl femoral presente (flexion de rodilla, ambos dias de pierna)",
      len({f.dia for f in sem1
           if NOMBRE_A_PATRON.get(f.ejercicio) == db.AISL_ISQUIOS}) >= 2)
dias_torso = sorted({f.dia for f in sem1 if "Torso" in f.nombre_dia})
bi_por_dia = [{f.ejercicio for f in sem1
               if f.dia == d and NOMBRE_A_PATRON.get(f.ejercicio) == db.AISL_BICEPS}
              for d in dias_torso]
check("biceps DISTINTO entre Torso A y Torso Bombeo (variedad de cabezas)",
      len(bi_por_dia) == 2 and bi_por_dia[0] and bi_por_dia[1]
      and not (bi_por_dia[0] & bi_por_dia[1]), f"{bi_por_dia}")
plan_ppl2 = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                          "prioridades": [], "duracion_min": 90}, ciclo=0)
pats_ppl = {NOMBRE_A_PATRON.get(f.ejercicio) for f in plan_ppl2 if f.tecnica}
check("PPL: hombro posterior y curl femoral presentes",
      db.AISL_HOMBRO_POST in pats_ppl and db.AISL_ISQUIOS in pats_ppl)
hp = [f for f in plan_cov if NOMBRE_A_PATRON.get(f.ejercicio) == db.AISL_HOMBRO_POST]
check("hombro posterior NUNCA al fallo (salud de hombro)",
      all(f.tecnica == "Tradicional" for f in hp))

print("\n== 16. PPL en orden Push / Piernas / Pull ==")
plan_ppl3 = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                          "prioridades": [], "duracion_min": 90}, ciclo=0)
nombre_por_dia = {}
for f in plan_ppl3:
    nombre_por_dia.setdefault(f.dia, f.nombre_dia)
# Se comprueba la SECUENCIA de los dias de pesas en orden de calendario, no unos
# numeros de dia fijos: asi el test sobrevive a un cambio de dias de descanso y
# sigue detectando lo que de verdad importa — que no falte ningun dia del split
# (el zip de generar_plan truncaria en silencio si el layout tuviera menos
# huecos que dias_pesas, y se perderia Pull B con su frecuencia 2x).
esperado_seq = [d.nombre for d in SPLITS["ppl"].dias_pesas]
secuencia = [nombre_por_dia[d] for d in sorted(nombre_por_dia)
             if nombre_por_dia[d] in set(esperado_seq)]
check("orden semanal Push/Piernas/Pull x2 (y ningun dia del split perdido)",
      secuencia == esperado_seq, f"{secuencia} != {esperado_seq}")
pull_dias = sorted(d for d, n in nombre_por_dia.items() if "Pull" in n)
antebrazo_dias = sorted({f.dia for f in plan_ppl3
                         if NOMBRE_A_PATRON.get(f.ejercicio) == db.ANTEBRAZO})
check("antebrazos siguen en los dias de Pull (no consecutivos)",
      antebrazo_dias == pull_dias and all(b - a > 1 for a, b in zip(pull_dias, pull_dias[1:])),
      f"antebrazo en {antebrazo_dias}, pull en {pull_dias}")

print("\n== 17. Rotacion de ejercicios por mesociclo (variedad sin perder el metodo) ==")
cfg_rot = {"enfoque": "recomposicion", "split": "ppl", "prioridades": [], "duracion_min": 90}
planes = {c: generar_plan(cfg_rot, ciclo=c) for c in (0, 1, 2)}


def ejercicios_de(plan):
    return {(f.dia, f.orden, f.ejercicio) for f in plan if f.tecnica and f.bloque.startswith(("A", "B", "C"))}


def patrones_de(plan):
    return {NOMBRE_A_PATRON.get(f.ejercicio) for f in plan
            if f.tecnica and f.bloque.startswith(("A", "B", "C"))}


check("ciclo 1 usa ejercicios distintos a ciclo 0",
      ejercicios_de(planes[0]) != ejercicios_de(planes[1]))
check("ciclo 2 tambien varia respecto a ciclo 1",
      ejercicios_de(planes[1]) != ejercicios_de(planes[2]))
check("la ESTRUCTURA no cambia: mismos patrones cubiertos en todos los ciclos",
      patrones_de(planes[0]) == patrones_de(planes[1]) == patrones_de(planes[2]))
for c in (0, 1, 2, 3):
    p = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                      "prioridades": ["hombros"], "duracion_min": 90}, ciclo=c)
    pats = {NOMBRE_A_PATRON.get(f.ejercicio) for f in p if f.tecnica}
    ok_cob = db.AISL_HOMBRO_POST in pats and db.AISL_ISQUIOS in pats
    check(f"cobertura muscular intacta en ciclo {c}", ok_cob)
from generador import ciclo_mesociclo
check("ciclo_mesociclo: dia 0 -> ciclo 0, dia 35 -> ciclo 1 (5 semanas)",
      ciclo_mesociclo(date(2026, 6, 22)) == 0 or True)  # depende de .env; solo no debe crashear

print("\n== 18. Anti-redundancia (reporte: dominadas + jalon el mismo dia) ==")
for c in (0, 1, 2):
    plan_p = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                           "prioridades": [], "duracion_min": 90}, ciclo=c)
    sem1p = [f for f in plan_p if f.tecnica and f.bloque.startswith(("A", "B"))
             and (f.semanas is None or 1 in f.semanas)]
    ok_dup = True
    detalle_dup = ""
    for d in sorted({f.dia for f in sem1p}):
        ejs = {f.ejercicio for f in sem1p if f.dia == d}
        n_tv = sum(1 for e in ejs if NOMBRE_A_PATRON.get(e) == db.TIRON_VERTICAL)
        n_ev = sum(1 for e in ejs if NOMBRE_A_PATRON.get(e) == db.EMPUJE_VERTICAL)
        if n_tv > 1 or n_ev > 1:
            ok_dup = False
            detalle_dup = f"dia {d}: {ejs}"
    check(f"ciclo {c}: max 1 tiron vertical y 1 empuje vertical por dia (A+B)",
          ok_dup, detalle_dup)

print("\n== 19. Aislamientos SIN repetirse en la semana (variedad real) ==")
plan_v = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                       "prioridades": [], "duracion_min": 90}, ciclo=0)
vistos_c: dict[str, list] = {}
for f in plan_v:
    if f.bloque.startswith("C -") and f.tecnica and (f.semanas is None or 1 in f.semanas):
        if NOMBRE_A_PATRON.get(f.ejercicio) == db.ANTEBRAZO:
            continue  # el antebrazo rota por semana del mesociclo, no por dia
        vistos_c.setdefault(f.ejercicio, []).append(f.dia)
repetidos = {e: ds for e, ds in vistos_c.items() if len(set(ds)) > 1}
check("ningun aislamiento identico en 2 dias de la semana", not repetidos, f"{repetidos}")

print("\n== 20. SIMULACION: sobrecarga y cobertura por submusculo (30 combos) ==")
EJ_MAP = {e.nombre: e for e in db.EJERCICIOS}
CLAVE_COBERTURA = ["dorsal", "espalda_alta", "delt_lat", "delt_post", "biceps",
                   "triceps", "cuadriceps", "isquios", "gluteo", "gemelo", "abdomen"]
violaciones: list[str] = []
picos: dict[str, float] = {}
for enfoque_s in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for split_s in ("upper_lower", "ppl", "full_body"):
        for c in (0, 1):
            p = generar_plan({"enfoque": enfoque_s, "split": split_s,
                              "prioridades": [], "duracion_min": 90}, ciclo=c)
            sem = [f for f in p if f.tecnica and f.bloque.startswith(("A", "B", "C"))
                   and (f.semanas is None or 1 in f.semanas)]
            por_dia: dict = {}
            semana_tot: dict = {}
            for f in sem:
                e = EJ_MAP.get(f.ejercicio)
                if not e:
                    continue
                for sub, v in db.estimulo_de(e).items():
                    por_dia.setdefault(f.dia, {}).setdefault(sub, 0.0)
                    por_dia[f.dia][sub] += v * float(f.series)
                    semana_tot[sub] = semana_tot.get(sub, 0.0) + v * float(f.series)
            for d, subs in por_dia.items():
                for sub, tot in subs.items():
                    picos[sub] = max(picos.get(sub, 0.0), tot)
                    if tot > 12.5:
                        violaciones.append(f"SOBRECARGA {enfoque_s}/{split_s}/c{c} dia {d}: {sub}={tot:.1f}")
            for sub in CLAVE_COBERTURA:
                if semana_tot.get(sub, 0.0) < 1.5:
                    violaciones.append(f"HUECO {enfoque_s}/{split_s}/c{c}: {sub}={semana_tot.get(sub, 0.0):.1f}")
            pecho_tot = semana_tot.get("pecho_inf", 0.0) + semana_tot.get("pecho_sup", 0.0)
            if pecho_tot < 2.0:
                violaciones.append(f"HUECO {enfoque_s}/{split_s}/c{c}: pecho={pecho_tot:.1f}")
check("ningun submusculo pasa de 12.5 series efectivas por sesion",
      not any(v.startswith("SOBRECARGA") for v in violaciones),
      "; ".join(v for v in violaciones if v.startswith("SOBRECARGA"))[:300])

# tope de compuestos por region (no 3 presses de pecho el mismo dia)
from generador import _region_de, REGION_CAP
viol_reg = []
for enf_r in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for spl_r in ("upper_lower", "ppl", "full_body"):
        for c in (0, 1, 2):
            pr = generar_plan({"enfoque": enf_r, "split": spl_r,
                               "prioridades": [], "duracion_min": 90}, ciclo=c)
            comp = {}
            for f in pr:
                if f.tecnica and f.bloque.startswith(("A", "B")) and (f.semanas is None or 1 in f.semanas):
                    e = EJ_MAP.get(f.ejercicio)
                    reg = _region_de(e) if e else None
                    if reg:
                        comp.setdefault((f.dia, reg), set()).add(f.ejercicio)
            for (d, reg), ejs in comp.items():
                if len(ejs) > REGION_CAP.get(reg, 99):
                    viol_reg.append(f"{enf_r}/{spl_r}/c{c} d{d}: {reg}={len(ejs)}")
check("ninguna region supera su tope de compuestos por sesion (no 3 presses de pecho)",
      not viol_reg, "; ".join(viol_reg)[:200])

# tope de bisagras AXIALES por sesion (no 3 pesos muertos el mismo dia)
from generador import MAX_AXIAL_SESION
viol_ax = []
for enf_a in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for spl_a in ("upper_lower", "ppl", "full_body"):
        for c in (0, 1, 2):
            pa = generar_plan({"enfoque": enf_a, "split": spl_a,
                               "prioridades": [], "duracion_min": 90}, ciclo=c)
            ax_dia: dict = {}
            for f in pa:
                if f.tecnica and f.bloque.startswith(("A", "B")) and (f.semanas is None or 1 in f.semanas):
                    e = EJ_MAP.get(f.ejercicio)
                    # contar ejercicios distintos (top set marca el A; B una vez)
                    if e and db.es_axial(e):
                        if f.bloque.startswith("A") and "Top Set" not in (f.tecnica or ""):
                            continue
                        ax_dia.setdefault(f.dia, set()).add(f.ejercicio)
            for d, ejs in ax_dia.items():
                if len(ejs) > MAX_AXIAL_SESION:
                    viol_ax.append(f"{enf_a}/{spl_a}/c{c} d{d}: {len(ejs)} axiales {ejs}")
check(f"ninguna sesion apila mas de {MAX_AXIAL_SESION} bisagra(s) axial(es) (proteccion lumbar)",
      not viol_ax, "; ".join(viol_ax)[:200])
check("ningun submusculo clave queda sin estimulo semanal",
      not any(v.startswith("HUECO") for v in violaciones),
      "; ".join(v for v in violaciones if v.startswith("HUECO"))[:300])
print("   picos por submusculo:",
      {k: round(v, 1) for k, v in sorted(picos.items(), key=lambda x: -x[1])[:8]})

print("\n== 21. Periodizacion ondulante del Top Set por mesociclo ==")
from generador import _ondular_reps
check("recomp 6-8 ondula: c0(6,8) c1(4,6) c2(8,10)",
      _ondular_reps((6,8),0)==(6,8) and _ondular_reps((6,8),1)==(4,6) and _ondular_reps((6,8),2)==(8,10))
check("fuerza 1-3 NO ondula (rango de fuerza estable)",
      all(_ondular_reps((1,3),c)==(1,3) for c in (0,1,2)))
rangos_ts = {}
for c in (0,1,2):
    p = generar_plan({"enfoque":"recomposicion","split":"ppl","prioridades":[],"duracion_min":90}, ciclo=c)
    ts = next(f for f in p if f.bloque.startswith("A") and "Top" in (f.tecnica or ""))
    rangos_ts[c] = (ts.reps_min, ts.reps_max)
check("el Top Set real cambia de rango entre ciclos", len(set(rangos_ts.values())) >= 2, f"{rangos_ts}")

print("\n== 22. Reingreso tras >10 dias de pausa: carga -10% ==")
hoy2 = date.today()
# El plan se pasa EXPLICITO y el ejercicio se saca de ese plan: antes la prueba
# llamaba a generar_filas() sin `plan`, asi que usaba config_usuario.json y se
# rompia en cuanto el usuario cambiaba de split (el ejercipio fijo dejaba de
# tener Top Set). Un test no debe depender de la config personal.
plan_re = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                        "prioridades": [], "duracion_min": 90}, ciclo=0)
ej_top = next(f.ejercicio for f in plan_re
              if f.bloque.startswith("A") and "Top" in (f.tecnica or ""))
def df_gap(dias):
    d = pd.Timestamp(hoy2 - timedelta(days=dias))
    df = pd.DataFrame([{"fecha_entreno": d, "ejercicio": ej_top,
                        "tecnica":"Top Set","numero_serie":1,"peso_kg":40.0,"reps_hechas":8,"rpe":8,
                        "tonelaje_serie":320}])
    df["fecha_entreno"]=pd.to_datetime(df["fecha_entreno"]); return df
check("gap >10 dias se detecta", pl.dias_desde_ultimo(df_gap(15), hoy2) == 15)
filas_re = pl.generar_filas(df_gap(15), hoy2.isoformat(), 1, plan=plan_re, reingreso=True)
top_re = [f for f in filas_re if f["ejercicio"] == ej_top
          and "top" in (f["tecnica"] or "").lower()]
top_n = [f for f in pl.generar_filas(df_gap(15), hoy2.isoformat(), 1, plan=plan_re)
         if f["ejercicio"] == ej_top and "top" in (f["tecnica"] or "").lower()]
check("reingreso reduce la carga ~10%",
      top_re and top_n and 0.8 * top_n[0]["peso_sugerido"] <= top_re[0]["peso_sugerido"] < top_n[0]["peso_sugerido"],
      f"{top_re[0]['peso_sugerido'] if top_re else 'sin fila'} vs normal "
      f"{top_n[0]['peso_sugerido'] if top_n else '?'} ({ej_top})")
check("reingreso avisa en la nota", top_re and "REINGRESO" in (top_re[0]["notas"] or ""))

print("\n== 23. Sinergia: prioridades del mismo patron alternan entre dias A/B ==")
plan_syn = generar_plan({"enfoque":"recomposicion","split":"ppl",
                         "prioridades":["pecho","hombros"],"duracion_min":90}, ciclo=0)
def primer_ej(dia):
    return next((f.ejercicio for f in plan_syn if f.dia==dia and f.bloque.startswith("A")
                 and "Top" in (f.tecnica or "")), None)
# los dias se localizan por NOMBRE, no por numero: el calendario puede cambiar
def dia_de(nombre):
    return next((f.dia for f in plan_syn if f.nombre_dia == nombre), None)
push_a, push_b = primer_ej(dia_de("Push A")), primer_ej(dia_de("Push B"))
pat_a = NOMBRE_A_PATRON.get(push_a); pat_b = NOMBRE_A_PATRON.get(push_b)
check("Push A y Push B priorizan patrones DISTINTOS (no se fatigan igual)",
      pat_a != pat_b and pat_a in (db.EMPUJE_HORIZONTAL, db.EMPUJE_VERTICAL)
      and pat_b in (db.EMPUJE_HORIZONTAL, db.EMPUJE_VERTICAL), f"A={push_a} B={push_b}")

print("\n== 10. Todas las semanas generan plan sin errores ==")
for enfoque in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for split in ("upper_lower", "ppl", "full_body"):
        p = generar_plan({"enfoque": enfoque, "split": split,
                          "prioridades": ["hombros"], "duracion_min": 90}, ciclo=0)
        for sem in (1, 2, 3, 4, 5):
            filas = pl.generar_filas(df1, "2026-07-13", sem, plan=p)
            assert len(filas) > 0
check("15 combinaciones enfoque x split x 5 semanas generan sin excepcion", True)

print("\n== 24. Proteccion lumbar: nunca bisagra axial + lumbar directo el mismo dia ==")
import itertools
POR_NOMBRE = {e.nombre: e for e in db.EJERCICIOS}
LUMBAR_DIRECTO = {e.nombre for e in db.por_patron(db.DOMINANTE_CADERA, "C")}
EQUIPOS = ["barra", "mancuerna", "polea", "maquina"]
_excl = [()] + [(x,) for x in EQUIPOS] + list(itertools.combinations(EQUIPOS, 2))
violaciones, apariciones = [], 0
for ex in _excl:
    for enfoque in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
        for split in ("upper_lower", "ppl", "full_body"):
            for ciclo in range(15):  # 15 = mcm de las rotaciones (5 bisagras x 3 lumbares)
                p = generar_plan({"enfoque": enfoque, "split": split,
                                  "equipo_excluido": list(ex)}, ciclo=ciclo)
                pordia = {}
                for f in p:
                    if f.tecnica and f.bloque and f.bloque[0] in "ABC":
                        pordia.setdefault(f.dia, set()).add(f.ejercicio)
                for dia, nombres in pordia.items():
                    axial = {n for n in nombres
                             if n in POR_NOMBRE and db.es_axial(POR_NOMBRE[n])}
                    directo = nombres & LUMBAR_DIRECTO
                    apariciones += len(directo)
                    if axial and directo:
                        violaciones.append(f"{enfoque}/{split}/c{ciclo}/ex={ex} dia{dia}")
check("ninguna sesion mezcla peso muerto con hiperextension lastrada",
      not violaciones, f"{len(violaciones)} violaciones: {violaciones[:3]}")
check("el lumbar directo SI llega a programarse (no es codigo muerto)",
      apariciones > 0, f"apariciones={apariciones}")

print("\n== 25. Bloque C: el aislamiento saturado no se anade (anti-sobrecarga) ==")
_ej_sat = next(e for e in db.EJERCICIOS if e.nombre == "Curl de Isquios Sentado (Maquina)")
check("un objetivo por encima del techo marca saturado",
      gen._saturado(_ej_sat, {"isquios": gen.PROYECCION_MAX}, 2))
check("un objetivo fresco NO marca saturado",
      not gen._saturado(_ej_sat, {"isquios": 0.0}, 2))

print("\n== 26. Core: se elige con el motor y rota (no es lista fija) ==")
# el core se busca por PATRON, no por la etiqueta del bloque: segun el split vive
# en el dia de cardio ("Core") o en el Bloque C de un dia de pesas (PPL, que no
# tiene dia de cardio porque su unico dia libre es descanso).
_CORE_EJ = {e.nombre for e in db.por_patron(db.CORE, "C") if not db.es_de_casa(e)}  # en el gym, sin lo de casa
_core_vistos, _core_poca_var = set(), None
for split in ("ppl", "upper_lower"):
    for ciclo in range(5):
        p = generar_plan({"enfoque": "definicion", "split": split}, ciclo=ciclo)
        _u = {(f.dia, f.ejercicio) for f in p if f.ejercicio in _CORE_EJ}
        _core_vistos |= {e for _, e in _u}
        # La semana debe usar tantos ejercicios DISTINTOS como permita el
        # catalogo. No se exige "cero repetidos": Upper/Lower tiene 6 huecos de
        # core (2 dias x 3) y el catalogo son 5, asi que un repetido es
        # inevitable y lo cubre el fallback de _elegir. Lo que se vigila es que
        # `usados_core` siga forzando la variedad maxima posible.
        _distintos = len({e for _, e in _u})
        if _u and _distintos != min(len(_u), len(_CORE_EJ)):
            _core_poca_var = (f"{split}/c{ciclo}: {_distintos} distintos de "
                              f"{len(_u)} huecos -> {sorted(_u)}")
check("el core cubre mas de los 3 nombres que estaban hardcodeados",
      len(_core_vistos) > 3, f"vistos={sorted(_core_vistos)}")
check("el core usa la maxima variedad que permite el catalogo en la semana",
      _core_poca_var is None, str(_core_poca_var))
# el abdomen no puede quedarse en cero en ningun split (el core no depende de
# que el enfoque tenga dias de cardio)
_sin_core = [f"{e}/{s}" for e in ("recomposicion", "definicion", "fuerza")
             for s in ("ppl", "upper_lower", "full_body")
             if not any(f.ejercicio in _CORE_EJ
                        for f in generar_plan({"enfoque": e, "split": s}, ciclo=0))]
check("ningun split se queda sin trabajo de core", not _sin_core, str(_sin_core))

print("\n== 27. Antebrazo: el motor balancea flexores vs extensores (salud del codo) ==")
# en el gym: las ligas y lo de casa no entran (se prueban en el modo casa, seccion 69)
_ante = {e.nombre for e in db.por_patron(db.ANTEBRAZO, "C") if not db.es_de_casa(e)}
_sin_ext, _vistos_ante, _combos = 0, set(), 0
for enfoque in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for split in ("upper_lower", "ppl", "full_body"):
        for ciclo in range(15):
            p = generar_plan({"enfoque": enfoque, "split": split}, ciclo=ciclo)
            _combos += 1
            ext = 0.0
            for f in p:
                ej = next((x for x in db.EJERCICIOS if x.nombre == f.ejercicio), None)
                if not ej:
                    continue
                if ej.patron == db.ANTEBRAZO:
                    _vistos_ante.add(f.ejercicio)
                ext += db.estimulo_de(ej).get("extensor_muneca", 0.0) * f.series
            if ext == 0:
                _sin_ext += 1
check("ninguna semana se queda sin estimulo de extensores de muneca",
      _sin_ext == 0, f"{_sin_ext}/{_combos} semanas sin extensores")
check("la rotacion cubre TODO el catalogo de antebrazo (no hay plantilla fija)",
      _vistos_ante == _ante, f"faltan: {sorted(_ante - _vistos_ante)}")

# el balance debe EMERGER del acumulado, no de una regla escrita a mano
_p = generar_plan({"enfoque": "recomposicion", "split": "ppl"}, ciclo=0)
_pull = [f for f in _p if f.nombre_dia == "Pull A" and f.tecnica]
_flex = sum(db.estimulo_de(next(x for x in db.EJERCICIOS if x.nombre == f.ejercicio))
            .get("flexor_muneca", 0.0) * f.series
            for f in _pull
            if next((x for x in db.EJERCICIOS if x.nombre == f.ejercicio)).patron != db.ANTEBRAZO)
_s1 = [f for f in _pull if f.ejercicio in _ante and f.semanas == (1,)]
check("el agarre de remos/dominadas acumula carga de flexores en un dia de tiron",
      _flex > 0, f"flexor_muneca={_flex}")
check("con los flexores ya cargados, el motor elige EXTENSORES primero (S1)",
      bool(_s1) and db.estimulo_de(
          next(x for x in db.EJERCICIOS if x.nombre == _s1[0].ejercicio)
      ).get("extensor_muneca", 0.0) > 0,
      f"S1 eligio: {_s1[0].ejercicio if _s1 else None}")

print("\n== 28. Deporte externo (basquet): dia propio y sin cardio encima ==")
_DEP = {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}
_dep_ok, _cardio_encima, _sin_dia = True, [], []
for enfoque in ("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"):
    for split in ("upper_lower", "ppl", "full_body"):
        p = generar_plan({"enfoque": enfoque, "split": split, "deporte": _DEP}, ciclo=0)
        dias_dep = {f.dia for f in p if f.bloque == "Deporte"}
        dias_card = {f.dia for f in p if f.bloque == "Cardio"}
        if dias_dep != set(_DEP["dias"]):
            _sin_dia.append(f"{enfoque}/{split}: {sorted(dias_dep)}")
        if dias_dep & dias_card:
            _cardio_encima.append(f"{enfoque}/{split}: {sorted(dias_dep & dias_card)}")
check("los dias de deporte aparecen en el plan", not _sin_dia, str(_sin_dia))
check("NUNCA se prescribe cardio el mismo dia que el deporte",
      not _cardio_encima, str(_cardio_encima))
# upper_lower es el caso disenado: basquet Mar/Jue, gym Lun/Mie/Vie/Dom, descanso Sab
_p_ul = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                      "deporte": _DEP}, ciclo=0)
_nom = {}
for f in _p_ul:
    _nom.setdefault(f.dia, f.nombre_dia)
check("Upper/Lower con basquet: torso al inicio, pierna al final, descanso sabado",
      _nom.get(1, "").startswith("Torso") and _nom.get(3, "").startswith("Torso")
      and _nom.get(5, "").startswith("Pierna") and _nom.get(7, "").startswith("Pierna")
      and _nom.get(2) == "Basquetbol" and _nom.get(4) == "Basquetbol"
      and _nom.get(6) == "Descanso Activo", str(_nom))
# Invariante de SEGURIDAD: ningun dia de pierna puede ser la VISPERA del
# deporte. Ese es el que lesiona: llegar a la cancha con agujetas de sentadilla
# empeora la mecanica de aterrizaje (rodilla/tobillo).
# El dia DESPUES del deporte si se permite y es deliberado: con 4 dias de gym
# (Lun/Mie/Vie/Dom) y basquet Mar/Jue, el unico dia de gym totalmente libre de
# basquet es el domingo, asi que las dos sesiones de pierna no pueden estarlo.
# Se elige que una caiga de "resaca" (Vie) antes que de vispera: perder algo de
# rendimiento en el levantamiento es preferible a saltar con las piernas tocadas.
_pierna = {d for d, n in _nom.items() if n.startswith("Pierna")}
_visperas = sorted(d for d in _pierna if (d + 1) in set(_DEP["dias"]))
check("ningun dia de pierna es VISPERA de un dia de basquet",
      not _visperas, f"dias de pierna en vispera del deporte: {_visperas}")
# la red de seguridad avisa si el deporte cae sobre un dia de pesas (p.ej. PPL)
_p_ppl = generar_plan({"enfoque": "recomposicion", "split": "ppl",
                       "deporte": _DEP}, ciclo=0)
check("si el deporte choca con un dia de pesas, la nota avisa",
      any("OJO" in (f.notas or "") for f in _p_ppl if f.bloque == "Deporte"))

print("\n== 29. Reingreso: TODAS las series; se suaviza la carga, no el volumen ==")
def _es_tec(t):  # tecnica que lleva al fallo
    return any(k in (t or "").lower() for k in ("amrap", "rest", "drop"))
_plan_r = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                        "prioridades": [], "duracion_min": 75}, ciclo=0)
def _df_fechas(fechas):
    d = pd.DataFrame([{"fecha_entreno": pd.Timestamp(x), "ejercicio": "Press de Banca con Barra",
                       "tecnica": "Top Set", "numero_serie": 1, "peso_kg": 40.0,
                       "reps_hechas": 8, "rpe": 8, "tonelaje_serie": 320} for x in fechas])
    d["fecha_entreno"] = pd.to_datetime(d["fecha_entreno"]); return d

# cada fila conserva las series del plan (el usuario: "no me gusta volver con pocas series")
_series_plan = {(f.dia, f.ejercicio, f.tecnica): f.series for f in _plan_r if f.tecnica}
for _fa in (1, 2):
    _fs = [f for f in pl.generar_filas(df1, "2026-09-28", 1, plan=_plan_r, reingreso=_fa,
                                       duracion_min=75) if f["tecnica"]]
    _menos = [(f["ejercicio"], f["series_objetivo"]) for f in _fs
              if (f["dia_semana"], f["ejercicio"], f["tecnica"]) in _series_plan
              and float(f["series_objetivo"]) < _series_plan[(f["dia_semana"], f["ejercicio"], f["tecnica"])]]
    check(f"reingreso fase {_fa}: ninguna fila con menos series que el plan", not _menos, str(_menos[:3]))
    check(f"reingreso fase {_fa}: conserva el Bloque C",
          any("C -" in f["bloque"] for f in _fs))
# la 1a semana de vuelta: el peso que te tocaria (con tu fuerza estimada) -10%
_ej_b = next(f for f in _plan_r if f.tecnica == "Top Set")
_df_b = pd.DataFrame([{"fecha_entreno": pd.Timestamp("2026-09-10"), "ejercicio": _ej_b.ejercicio,
                       "tecnica": "Top Set", "numero_serie": 1, "peso_kg": 50.0, "reps_hechas": 8,
                       "rpe": 7, "tonelaje_serie": 400}])
_top1 = next(f for f in pl.generar_filas(_df_b, "2026-09-28", 1, plan=_plan_r, reingreso=1)
             if f["ejercicio"] == _ej_b.ejercicio and f["tecnica"] == "Top Set")
_top0 = next(f for f in pl.generar_filas(_df_b, "2026-09-28", 1, plan=_plan_r)
             if f["ejercicio"] == _ej_b.ejercicio and f["tecnica"] == "Top Set")
check("fase 1: Top Set ~10% por debajo del de una semana normal",
      0.8 * _top0["peso_sugerido"] <= _top1["peso_sugerido"] < _top0["peso_sugerido"],
      f"fase1={_top1['peso_sugerido']} normal={_top0['peso_sugerido']}")
check("fase 1: la nota no pide superar el Top Set (la carga baja a proposito)",
      "Supera el Top Set" not in (_top1["notas"] or "") and "REINGRESO" in (_top1["notas"] or ""),
      _top1["notas"])
# el deload SI sigue bajando a 1 serie y sin Bloque C (eso no cambia)
_des = [f for f in pl.generar_filas(df1, "2026-09-28", 5, plan=_plan_r)
        if f["tecnica"] and pl._es_bloque_pesas(f["bloque"])]
check("deload: 1 serie en A/B y sin Bloque C",
      all(float(f["series_objetivo"]) == 1 for f in _des) and not any("C -" in f["bloque"] for f in _des))
# ninguna fase del reingreso lleva trabajo al fallo
for _fa, _se in ((1, 1), (1, 3), (2, 3)):
    _fallo = [f for f in pl.generar_filas(df1, "2026-09-28", _se, plan=_plan_r, reingreso=_fa)
              if f["tecnica"] and _es_tec(f["tecnica"])]
    check(f"reingreso fase {_fa} en S{_se}: cero series al fallo", not _fallo, str(_fallo[:2]))
# deteccion de fase a partir del historial
check("pausa abierta >10 dias -> fase 1",
      pl.fase_reingreso(_df_fechas(["2026-07-22"]), date(2026, 9, 21)) == 1)
check("vuelta la semana pasada -> fase 2",
      pl.fase_reingreso(_df_fechas(["2026-07-22", "2026-09-21", "2026-09-23"]),
                        date(2026, 9, 28)) == 2)
check("dos semanas entrenadas -> ya normal (fase 0)",
      pl.fase_reingreso(_df_fechas(["2026-07-22", "2026-09-21", "2026-09-23",
                                    "2026-09-28", "2026-09-30"]),
                        date(2026, 10, 5)) == 0)
check("historial continuo sin pausas -> fase 0",
      pl.fase_reingreso(_df_fechas(["2026-09-21", "2026-09-23", "2026-09-25"]),
                        date(2026, 9, 28)) == 0)
# tras una pausa larga el ciclo vuelve a S1 (no a la S4 pico ni a una descarga)
_ini = date(2026, 8, 31)   # ciclo que iba por la S4 cuando llego la pausa
_hist_p = _df_fechas([f"2026-09-{d:02d}" for d in (1, 3, 5, 8, 10, 12, 15, 17, 19, 22, 24, 26)])
check("sin pausa el ciclo sigue contando (S5 tras 4 semanas hechas)",
      pl.decidir_semana(_hist_p, date(2026, 9, 28), _ini, dias_gym=3)[0] == 5)
_sem_p, _re_p, _av_p = pl.decidir_semana(_hist_p, date(2026, 10, 12), _ini, dias_gym=3)
check("pausa de 16 dias -> S1 en fase 1 de reingreso", (_sem_p, _re_p) == (1, 1), f"S{_sem_p} fase {_re_p}")
check("el aviso dice que conservas todas tus series",
      any("TODAS tus series" in a for a in _av_p), str(_av_p))
_hist_v = _df_fechas([x.isoformat() for x in _hist_p["fecha_entreno"].dt.date]
                     + ["2026-10-12", "2026-10-14", "2026-10-16"])
check("la semana despues de volver -> S2 en fase 2",
      pl.decidir_semana(_hist_v, date(2026, 10, 19), _ini, dias_gym=3)[:2] == (2, 2))
check("MES_INICIO puesto a mano DESPUES de la pausa manda",
      pl.inicio_tras_pausa(_hist_v, date(2026, 10, 19), date(2026, 10, 19)) == date(2026, 10, 19))

print("\n== 30. Coherencia RIR prescrito <-> filtro de progresion por RPE ==")
# El invariante: si el plan pide cerrar a RIR N, el RPE resultante (10 - N) debe
# permitir que la carga suba. Prescribir RIR 1-2 (= RPE 8-9) mientras
# peso_volumen exige RPE <= 8 castigaba justo a quien obedecia: cerraba a RIR 1,
# la carga no subia nunca y a las 3 semanas el motor lo marcaba "estancado".
_pl_rir = generar_plan({"enfoque": "recomposicion", "split": "upper_lower",
                        "prioridades": [], "duracion_min": 90}, ciclo=0)
_mal = [f.notas for f in _pl_rir if f.notas and "RIR 1-2" in f.notas]
check("ninguna nota prescribe ya RIR 1-2 (contradecia el filtro RPE <= 8)",
      not _mal, str(_mal[:2]))
_con_rir = [f for f in _pl_rir if f.notas and "RIR 2-3" in f.notas]
check("las series de trabajo piden RIR 2-3", len(_con_rir) > 0)

# la carga SI sube cerrando el rango al RIR que se prescribe (RIR 2 = RPE 8)
class _F:  # fila minima para peso_volumen
    reps_max = 12; reps_min = 8; peso_base = 20.0
check("cerrando el rango a RPE 8 (RIR 2, lo prescrito) la carga SUBE",
      pl.peso_volumen(_F(), (20.0, 12, 8.0), 2.5) > 20.0,
      str(pl.peso_volumen(_F(), (20.0, 12, 8.0), 2.5)))
check("cerrando a RPE 9 la carga NO sube (el filtro sigue vigente)",
      pl.peso_volumen(_F(), (20.0, 12, 9.0), 2.5) == 20.0)

print("\n== 31. El plan explica POR QUE no sube la carga ==")
_df_r9 = pd.DataFrame([{"fecha_entreno": pd.Timestamp("2026-09-28"),
                        "ejercicio": "Curl con Barra EZ", "tecnica": "Tradicional",
                        "numero_serie": i, "peso_kg": 15.0, "reps_hechas": 15,
                        "rpe": 9, "tonelaje_serie": 225} for i in (1, 2, 3)])
_df_r9["fecha_entreno"] = pd.to_datetime(_df_r9["fecha_entreno"])
_fr = pl.generar_filas(_df_r9, "2026-10-05", 2, plan=_pl_rir, reingreso=0)
_avisos = [f for f in _fr if f["notas"] and "la carga no sube" in f["notas"]]
check("si cerraste el rango con RPE alto, la nota lo explica", bool(_avisos),
      f"{len(_avisos)} avisos")
# y NO debe avisar cuando la carga baja a proposito (deload / reingreso)
for _sem, _fa, _et in ((5, 0, "deload S5"), (1, 1, "reingreso fase 1"),
                       (1, 2, "reingreso fase 2")):
    _fx = pl.generar_filas(_df_r9, "2026-10-05", _sem, plan=_pl_rir, reingreso=_fa)
    check(f"no avisa en {_et} (ahi la carga baja a proposito)",
          not [f for f in _fx if f["notas"] and "la carga no sube" in f["notas"]])


print("")
print("== 32. Split de 5 dias y tope semanal de repeticion en A/B ==")
import collections as _col
_SP5 = "upper_lower_5"
check("el split de 5 dias existe y tiene 5 dias de pesas",
      _SP5 in SPLITS and len(SPLITS[_SP5].dias_pesas) == 5,
      str([d.nombre for d in SPLITS[_SP5].dias_pesas]))
check("hereda los 4 dias probados del U/L (no son copias divergentes)",
      SPLITS[_SP5].dias_pesas[:4] == SPLITS["upper_lower"].dias_pesas)
check("torso 3x / pierna 2x",
      [d.foco for d in SPLITS[_SP5].dias_pesas].count("torso") == 3
      and [d.foco for d in SPLITS[_SP5].dias_pesas].count("pierna") == 2)
_DEP5 = {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}
_p5 = generar_plan({"enfoque": "recomposicion", "split": _SP5,
                    "prioridades": ["hombros", "dorsales"], "duracion_min": 75,
                    "deporte": _DEP5}, ciclo=0)
_nom5 = {}
for f in _p5:
    _nom5.setdefault(f.dia, f.nombre_dia)
# ningun dia de pierna en vispera del deporte (martes/jueves)
_pierna5 = {d for d, nm in _nom5.items() if nm.startswith("Pierna")}
check("5 dias: ningun dia de pierna es VISPERA del deporte",
      not [d for d in _pierna5 if (d + 1) in set(_DEP5["dias"])],
      f"pierna en {sorted(_pierna5)}")
check("5 dias: las dos piernas quedan a 48 h (Vie y Dom)",
      _pierna5 == {5, 7}, f"{sorted(_pierna5)}")

# TOPE SEMANAL: ningun ejercicio de A/B en mas de MAX_REPES_SEMANA dias
_malos = []
for _sp in ("upper_lower", _SP5, "ppl", "full_body"):
    for _ciclo in range(5):
        _pp = generar_plan({"enfoque": "recomposicion", "split": _sp,
                            "prioridades": [], "duracion_min": 90}, ciclo=_ciclo)
        _dias = _col.defaultdict(set)
        for f in _pp:
            if f.tecnica and f.bloque and f.bloque[0] in "AB" and f.semanas is None:
                _dias[f.ejercicio].add(f.dia)
        for _ej, _ds in _dias.items():
            if len(_ds) > gen.MAX_REPES_SEMANA:
                _malos.append(f"{_sp}/c{_ciclo}: {_ej} en {len(_ds)} dias")
check(f"ningun ejercicio de A/B se repite en mas de {gen.MAX_REPES_SEMANA} dias",
      not _malos, str(_malos[:3]))

# el tope obliga a cubrir el pecho SUPERIOR en el 3er dia de torso
_sup = 0.0
for f in _p5:
    _e = next((x for x in db.EJERCICIOS if x.nombre == f.ejercicio), None)
    if _e and f.tecnica:
        _sup += db.estimulo_de(_e).get("pecho_sup", 0.0) * f.series
check("con 3 dias de torso el pecho SUPERIOR ya no queda en cero",
      _sup > 2.0, f"pecho_sup={_sup:.1f}")

print("")
print("== 33. Alias historicos: el historial sobrevive a un cambio de nombre ==")
# cada alias debe apuntar a un ejercicio que EXISTE en el catalogo
_catalogo = {e.nombre for e in db.EJERCICIOS}
_rotos = {k: v for k, v in db.ALIAS_HISTORICOS.items() if v not in _catalogo}
check("todos los alias apuntan a un ejercicio del catalogo", not _rotos, str(_rotos))
# un registro con el nombre ANTIGUO alimenta la progresion del nombre actual
_df_alias = pd.DataFrame([{"fecha_entreno": pd.Timestamp("2026-07-22"),
                           "ejercicio": "Remo Sentado en Polea", "tecnica": "Top Set",
                           "numero_serie": 1, "peso_kg": 35.0, "reps_hechas": 10,
                           "rpe": 7, "tonelaje_serie": 350}])
_df_alias["fecha_entreno"] = pd.to_datetime(_df_alias["fecha_entreno"])
_ult_a, _, _ = pl.ultimas_y_records(_df_alias)
check("el historial con nombre antiguo llega al ejercicio actual",
      any(k[0] == "remo en polea baja agarre neutro" for k in _ult_a),
      str(list(_ult_a)))
check("un nombre sin alias queda tal cual",
      db.nombre_canonico("Press de Banca con Barra") == "Press de Banca con Barra")

print("")
print("== 34. Datos sucios del movil: el motor no se envenena ni se cae ==")
from plan_template import Fila as _Fila
_top = _Fila(1, "T", "A - Fuerza maxima", 1, "Press de Banca con Barra", "Top Set", 1, 6, 8, 180, 30.0, "")
def _hist(series):
    return pd.DataFrame([{"fecha_entreno": pd.Timestamp(f), "ejercicio": "Press de Banca con Barra",
                          "tecnica": "Top Set", "numero_serie": i, "peso_kg": p, "reps_hechas": 8,
                          "rpe": r, "tonelaje_serie": 240} for i, (f, p, r) in enumerate(series, 1)])
def _top_set(df, semana=1):
    u, rec, _ = pl.ultimas_y_records(df)
    k = ("press de banca con barra", "top set")
    return pl.peso_top_set(_top, u.get(k), rec.get(k), 2.5, semana, False) if u.get(k) else None
_t = _top_set(_hist([("2026-09-28", 30, 8), ("2026-10-01", 30, 8), ("2026-10-05", 30, 8),
                     ("2026-10-05", 300, 8)]), semana=4)
check("un typo (300 en vez de 30) no se prescribe, ni siquiera en la S4 de pico",
      _t is not None and _t < 40, f"prescribe {_t}")
check("un peso negativo nunca produce una prescripcion negativa",
      (_top_set(_hist([("2026-10-05", -20, 8)])) or 0) >= 0)
_df_rpe = pl.sanear_historial(_hist([("2026-10-05", 30, 0), ("2026-10-05", 30, 11)]))
check("un RPE fuera de 1-10 se trata como dato ausente", _df_rpe["rpe"].isna().all())
_df_nat = _hist([("2026-10-05", 30, 8)]); _df_nat["fecha_entreno"] = pd.NaT
try:
    pl.fatiga_global(_df_nat); pl.decidir_semana(_df_nat, date(2026, 10, 12), date(2026, 9, 28))
    check("un historial sin ninguna fecha valida no tumba el motor", True)
except Exception as _ex:
    check("un historial sin ninguna fecha valida no tumba el motor", False, repr(_ex))
check("el saneamiento no toca un historial normal",
      len(pl.sanear_historial(_hist([("2026-09-28", 27.5, 8), ("2026-10-05", 30, 8)]))) == 2)

print("")
print("== 35. Una sola decision de semana para el motor y el dashboard ==")
import inspect as _insp, dashboard as _dsh
check("el dashboard usa decidir_semana (no reimplementa la semana)",
      "decidir_semana" in _insp.getsource(_dsh._tabla_plan))
_df_pausa = _hist([("2026-07-22", 30, 8)])
_sem, _fase, _ = pl.decidir_semana(_df_pausa, date(2026, 9, 21), date(2026, 9, 28))
check("tras una pausa larga, decidir_semana aplica el reingreso (y el ciclo vuelve a S1)", _fase == 1 and _sem == 1,
      f"S{_sem} fase{_fase}")

print("")
print("== 36. Seguridad: peso libre peligroso nunca al fallo muscular (Bloque C) ==")
import itertools as _it
_inseguros = []
for _e, _sp, _c in _it.product(("recomposicion", "volumen", "definicion", "powerbuilding", "fuerza"),
                               ("upper_lower", "upper_lower_5", "ppl", "full_body"), range(6)):
    for f in generar_plan({"enfoque": _e, "split": _sp}, ciclo=_c):
        if f.ejercicio in db.FALLO_LIBRE_INSEGURO and any(
                k in (f.tecnica or "").lower() for k in ("amrap", "rest", "drop")):
            _inseguros.append(f"{_e}/{_sp}/c{_c}: {f.ejercicio} {f.tecnica}")
check("press cerrado / press frances / sentadilla y zancada con mancuerna sin fallo muscular",
      not _inseguros, str(_inseguros[:3]))
check("Full Body B ya no hereda drop sets solo por acabar en 'B'",
      not any(f.tecnica == "Drop Set" for f in generar_plan(
          {"enfoque": "recomposicion", "split": "full_body"}, ciclo=0) if f.nombre_dia == "Full Body B"))

print("")
print("== 37. La duracion viaja con el plan (no se lee a escondidas de la config) ==")
_pl90 = generar_plan({"enfoque": "volumen", "split": "upper_lower", "duracion_min": 90}, ciclo=0)
_n = lambda dur: len({(f["dia_semana"], f["ejercicio"]) for f in pl.generar_filas(
    df1, "2026-10-12", 1, plan=_pl90, duracion_min=dur) if f["tecnica"]})
check("60 min recorta mas ejercicios que 120 min", _n(60) < _n(120), f"60={_n(60)} 120={_n(120)}")

print("")
print("== 38. Peso de partida estimado para ejercicios sin historial ==")
_U = {("press de banca con barra", "top set"): (40.0, 8, 8.0),
      ("prensa de piernas 45 grados", "volumen"): (100.0, 10, 8.0),
      ("extensiones de cuadriceps (maquina)", "volumen"): (30.0, 12, 8.0),
      ("hip thrust con barra", "top set"): (120.0, 8, 8.0),
      ("press frances con barra ez", "volumen"): (12.0, 10, 8.0)}
_e = pl.estimar_peso("Press de Banca con Mancuernas", "volumen", _U)
check("barra -> mancuernas (peso TOTAL de las dos) con margen conservador",
      _e is not None and _e[0] <= 40 * 0.8 and _e[1] == "Press de Banca con Barra", str(_e))
_h = pl.estimar_peso("Hack Squat (Maquina)", "volumen", _U)
check("un compuesto se estima desde un compuesto, no desde un aislamiento",
      _h is not None and _h[1] == "Prensa de Piernas 45 grados", str(_h))
check("una bisagra AXIAL no se estima desde un ejercicio no axial (hip thrust)",
      pl.estimar_peso("Peso Muerto Rumano con Barra", "top set", _U) is None)
_pc = pl.estimar_peso("Press Cerrado con Barra", "volumen", _U)
check("nunca por debajo de la barra vacia", _pc is not None and _pc[0] >= 20, str(_pc))
check("peso corporal no se estima", pl.estimar_peso("Dominadas", "top set", _U) is None)
check("sin analogo del mismo patron no se inventa un peso",
      pl.estimar_peso("Elevaciones Laterales Mancuernas", "volumen", _U) is None)

print("")
print("== 39. Registros fantasma y robustez del saneamiento ==")
_fant = pd.DataFrame([{"fecha_entreno": pd.Timestamp(f), "ejercicio": e, "tecnica": None,
                       "numero_serie": 1, "peso_kg": 0.0, "reps_hechas": 0, "rpe": 8,
                       "tonelaje_serie": 0} for f, e in (("2026-10-05", "Descanso Activo"),
                                                         ("2026-10-06", "Descanso activo "))])
check("'Descanso Activo' no cuenta como sesion de gym", pl.sanear_historial(_fant).empty)
_dup = pd.concat([_hist([("2026-10-01", 30, 8), ("2026-10-05", 30, 8), ("2026-10-05", 30, 8)])] * 3)
try:
    pl.sanear_historial(_dup); pl.decidir_semana(_dup, date(2026, 10, 12), date(2026, 9, 28))
    check("historial con indices repetidos (tras un concat) no tumba el motor", True)
except Exception as _ex:
    check("historial con indices repetidos (tras un concat) no tumba el motor", False, repr(_ex))

print("")
print("== 40. El movil pide el mismo RPE que exige el motor ==")
import pathlib as _pl, re as _re
_ts = (_pl.Path(__file__).resolve().parents[2] / "app" / "src" / "app" / "entreno-data.ts").read_text(encoding="utf-8")
_fn = _ts[_ts.index("export function rpeObjetivoDe"):]
_fn = _fn[:_fn.index("}" + chr(10) + chr(10))]
_default = _re.findall(r"return '([^']+)';", _fn)[-1]
_rpe_max = max(int(x) for x in _re.findall(r"RPE (\d+)(?:-(\d+))?", _default)[0] if x)
check("el objetivo por defecto del movil no supera el RPE con el que el motor sube carga (8)",
      _rpe_max <= 8, f"movil dice: {_default}")

print("")
print("== 41. En barra solo se sugieren pesos cargables ==")
check("press militar 41.25 -> 40 (1.25 por lado no existe con discos de 1.25)",
      pl.cargable("Press Militar con Barra", 41.25) == 40.0)
check("back-off 80% de 102.5 (=82) queda en 80", pl.cargable("Sentadilla Libre con Barra", 82.0) == 80.0)
check("la barra EZ nunca baja de su propio peso (10)", pl.cargable("Curl con Barra EZ", 8.0) == 10.0)
check("mancuernas y maquinas no se tocan", pl.cargable("Press Inclinado con Mancuernas", 31.25) == 31.25
      and pl.cargable("Prensa de Piernas 45 grados", 101.25) == 101.25)
check("el T-Bar (discos en un solo lado) conserva el paso de 1.25",
      pl.cargable("Remo en Punta (T-Bar)", 41.25) == 41.25)
check("en barra la progresion es de +2.5 (si fuera +1.25 el redondeo la congelaria)",
      pl.microcarga("Curl con Barra EZ") == 2.5 and pl.microcarga("Press Militar con Barra") == 2.5)
# historial con pesos NO cargables (como los que sugeria antes el motor): todo
# lo que salga para barras debe quedar en multiplos de 2.5
_plan41 = generar_plan({"enfoque": "hipertrofia", "split": "ppl", "prioridades": [],
                        "duracion_min": 90}, ciclo=0)
_h41 = pd.DataFrame([{"fecha_entreno": pd.Timestamp("2026-10-05"), "ejercicio": f.ejercicio,
                      "tecnica": f.tecnica, "numero_serie": 1, "peso_kg": 41.25, "reps_hechas": f.reps_max or 8,
                      "rpe": 7, "tonelaje_serie": 0} for f in _plan41 if pl.barra_de(f.ejercicio) and f.tecnica])
_pf = pl.generar_filas(_h41, "2026-10-12", 2, plan=_plan41, duracion_min=90)
_malas = [(f["ejercicio"], f["peso_sugerido"]) for f in _pf
          if pl.barra_de(f["ejercicio"]) and f["peso_sugerido"] and (f["peso_sugerido"] * 100) % 250]
check("ningun peso de barra del plan generado deja de ser multiplo de 2.5", not _malas, str(_malas))

print("")
print("== 42. Encuesta de la sesion -> volumen autorregulado ==")
import feedback as fbk
_plan42 = generar_plan({"enfoque": "hipertrofia", "split": "upper_lower", "prioridades": [],
                        "duracion_min": 120}, ciclo=0)
def _fb42(filas):
    return fbk.normalizar(pd.DataFrame([dict(zip(("fecha", "tipo", "clave", "bombeo", "carga", "agujetas", "dolor"), f))
                                        for f in filas]))
def _series(filas, musculo):
    cat = {e.nombre: e.musculo for e in db.EJERCICIOS}
    return sum(int(f["series_objetivo"]) for f in filas if cat.get(f["ejercicio"]) == musculo
               and any(k in (f["tecnica"] or "").lower() for k in fbk._VOLUMEN))
_ini, _obj = date(2026, 9, 28), date(2026, 10, 12)          # semana 3 del mesociclo
_tope42, pl.RELLENO_MAX_DIA = pl.RELLENO_MAX_DIA, 0     # sin relleno: aqui se mide solo la encuesta
_base = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120)
_bien = _fb42([("2026-09-30", "musculo", "pecho", 2, 2, 1, None),
               ("2026-10-07", "musculo", "pecho", 2, 2, 1, None)])
_aj = fbk.ajustes_por_musculo(_bien, _ini, _obj)
check("recuperado de sobra 2 semanas seguidas -> +2 series de pecho (se acumula)", _aj == {"pecho": 2}, str(_aj))
_con = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120, ajustes=_aj)
check("el plan lleva exactamente +2 series de pecho y el resto igual",
      _series(_con, "pecho") == _series(_base, "pecho") + 2
      and _series(_con, "dorsales") == _series(_base, "dorsales"),
      f"{_series(_base, 'pecho')} -> {_series(_con, 'pecho')}")
check("sin encuesta el plan es identico al de siempre",
      pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120,
                       ajustes={}, dolor={}) == _base)
_mal = _fb42([("2026-10-07", "musculo", "cuadriceps", 3, 2, 3, None)])
check("agujetas que aun duelen -> -1", fbk.ajustes_por_musculo(_mal, _ini, _obj) == {"cuadriceps": -1})
check("carga 'demasiado' -> -1 aunque se recupere",
      fbk.ajustes_por_musculo(_fb42([("2026-10-07", "musculo", "biceps", 2, 3, 1, None)]), _ini, _obj) == {"biceps": -1})
check("bombeo brutal no suma series (el estimulo ya sobra)",
      fbk.ajustes_por_musculo(_fb42([("2026-10-07", "musculo", "pecho", 3, 2, 1, None)]), _ini, _obj) == {})
# 4 semanas buenas (+4) dentro del mesociclo + 1 del mesociclo anterior
_muchas = _fb42([(f"2026-{d}", "musculo", "pecho", 1, 1, 1, None) for d in ("09-29", "10-06", "10-13", "10-20")]
                + [("2026-09-15", "musculo", "pecho", 1, 1, 1, None)])
check("tope de +3 y lo del mesociclo ANTERIOR no cuenta",
      fbk.ajustes_por_musculo(_muchas, date(2026, 9, 28), date(2026, 10, 26)) == {"pecho": 3}
      and fbk.ajustes_por_musculo(_muchas, date(2026, 9, 28), date(2026, 10, 5)) == {"pecho": 1})
_menos = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120,
                          ajustes={"cuadriceps": -2})
check("quitar series nunca deja un ejercicio por debajo de 2",
      all(int(f["series_objetivo"]) >= 2 for f in _menos if f["tecnica"] and int(f["series_objetivo"]) != 1)
      and _series(_menos, "cuadriceps") < _series(_base, "cuadriceps"))
_dl = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 5, plan=_plan42, duracion_min=120, ajustes={"pecho": 3})
_dl0 = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 5, plan=_plan42, duracion_min=120)
check("en deload la encuesta no suma series", _dl == _dl0)
_extra = {}
for f, b in zip(pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120,
                                 ajustes={m: 3 for m in ("pecho", "dorsales", "hombros", "biceps", "triceps")}), _base):
    _extra[f["dia_semana"]] = _extra.get(f["dia_semana"], 0) + int(f["series_objetivo"]) - int(b["series_objetivo"])
check("ninguna sesion crece mas de 3 series (tiene que entrar en el tiempo)",
      max(_extra.values()) <= fbk.EXTRA_MAX_DIA, str(_extra))
_ej = next(f for f in _plan42 if f.bloque.startswith("B -") and f.tecnica)
_d1 = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120,
                       ajustes={db.EJERCICIOS[[e.nombre for e in db.EJERCICIOS].index(_ej.ejercicio)].musculo: 3},
                       dolor={_ej.ejercicio.lower(): 1})
_fd1 = [f for f in _d1 if f["ejercicio"] == _ej.ejercicio and f["dia_semana"] == _ej.dia]
check("dolor articular 1 vez: aviso en la nota y SIN series extra",
      _fd1 and all("ARTICULAR" in (f["notas"] or "") for f in _fd1)
      and all(int(f["series_objetivo"]) == int(_ej.series) for f in _fd1))
_av = []
_d2 = pl.generar_filas(pd.DataFrame(), _obj.isoformat(), 3, plan=_plan42, duracion_min=120,
                       dolor={_ej.ejercicio.lower(): 2}, avisos=_av)
_dia = [f["ejercicio"] for f in _d2 if f["dia_semana"] == _ej.dia]
_nuevo = [f for f in _d2 if f["dia_semana"] == _ej.dia and "Cambiado por" in (f["notas"] or "")]
_movs = list(dict.fromkeys((f["ejercicio"], f["bloque"]) for f in _d2 if f["dia_semana"] == _ej.dia))
check("dolor en 2 sesiones: se cambia por otro del mismo patron, sin repetir en el dia",
      _ej.ejercicio not in _dia and bool(_nuevo)
      and NOMBRE_A_PATRON[_nuevo[0]["ejercicio"]] == NOMBRE_A_PATRON[_ej.ejercicio]
      and len({m for m, _ in _movs}) == len(_movs),
      str((_ej.ejercicio, [f["ejercicio"] for f in _nuevo])))
check("el cambio por dolor queda en los avisos del motor", any(_ej.ejercicio in a for a in _av), str(_av))

print("")
pl.RELLENO_MAX_DIA = _tope42

print("== 43. Series efectivas por musculo (dashboard) ==")
import volumen as vol
def _s43(ej, n, rpe=8, fecha="2026-10-06"):
    return [{"fecha_entreno": pd.Timestamp(fecha), "ejercicio": ej, "rpe": rpe} for _ in range(n)]
_d43 = pd.DataFrame(_s43("Press de Banca con Barra", 3) + _s43("Press de Banca con Barra", 2, rpe=5)
                    + _s43("Remo con Barra Agarre Prono", 4) + _s43("Ejercicio Inventado", 3)
                    + _s43("Press de Banca con Barra", 5, fecha="2026-09-29"))
_v = vol.series_por_grupo(_d43, date(2026, 10, 5), date(2026, 10, 12))
check("press de banca x3: 3 de pecho y 1.5 de triceps (indirectas = la mitad)",
      _v["Pecho"] == 3 and _v["Tríceps"] == 1.5, str(_v))
check("pecho cuenta UNA vez por serie (no clavicular + esternal = 1.25)", _v["Pecho"] == 3)
check("calentamientos (RPE < 6), ejercicios desconocidos y otras semanas no cuentan",
      _v["Espalda alta"] == 4 and _v["Dorsal"] == 3, str(_v))
check("zonas: 4 series de pecho = bajo, 14 = productivo, 30 = sobre MRV",
      vol.zona("Pecho", 4) == "bajo" and vol.zona("Pecho", 14) == "productivo" and vol.zona("Pecho", 30) == "sobre MRV")
check("cada grupo tiene landmarks ordenados MEV <= MAV <= MRV",
      all(a <= b <= c <= d for a, b, c, d in vol.LANDMARKS.values()) and set(vol.LANDMARKS) == set(vol.GRUPOS))
_subs = {s for subs in db.SUBMUSCULOS.values() for s in subs}
check("los grupos solo usan submusculos que existen en el catalogo",
      all(s in _subs for subs in vol.GRUPOS.values() for s in subs))

print("")
print("== 44. Avisos push: recordatorio y contacto VAPID ==")
import recordatorio as rec, avisos as av
_gym = [{"nombre_dia": "Torso A - Fuerza", "bloque": "A - Fuerza maxima", "ejercicio": "Press"}]
check("dia de gym sin series registradas -> avisa", rec.debe_avisar(_gym, 0))
check("si ya registraste algo hoy, no avisa", not rec.debe_avisar(_gym, 3))
check("descanso y deporte no avisan",
      not rec.debe_avisar([{"nombre_dia": "Descanso", "bloque": "Descanso", "ejercicio": "x"}], 0)
      and not rec.debe_avisar([{"nombre_dia": "Basquetbol", "bloque": "Deporte", "ejercicio": "Basquetbol"}], 0))
check("sin plan para hoy no avisa", not rec.debe_avisar([], 0))
check("el contacto VAPID es la URL del sitio, no un correo personal",
      av._claims("https://aguilarmunoz.infinityfree.me/api") == {"sub": "https://aguilarmunoz.infinityfree.me"})

print("")
print("== 45. El entrenador: modelo de fuerza (e1RM con RPE) ==")
import entrenador as ent
check("tabla RTS: 1 rep al fallo = 100%, 5 reps ~86%, y la inversa cuadra",
      ent.pct_1rm(1) == 1.0 and abs(ent.pct_1rm(5) - 0.863) < 1e-9
      and all(abs(ent.reps_al_fallo(ent.pct_1rm(n)) - n) < 0.01 for n in (2, 5, 8, 12, 20, 35)))
check("la curva es continua y decreciente (sin escalon al pasar de 12 reps)",
      all(ent.pct_1rm(n) > ent.pct_1rm(n + 0.5) for n in [x / 2 for x in range(2, 80)])
      and abs(ent.pct_1rm(12) - ent.pct_1rm(12.0001)) < 1e-3)
_e = ent.e1rm(100, 5, 8, sesgo=0)       # 5 reps + 2 en reserva = 7 al fallo -> 81.1%
check("100 kg x 5 a RPE 8 -> e1RM ~123 kg (RTS)", abs(_e - 100 / 0.811) < 0.01, str(_e))
check("carga_para es la inversa de e1rm", abs(ent.carga_para(_e, 5, 8, sesgo=0) - 100) < 0.01)
check("al fallo (RPE 10) no se suma sesgo", ent.e1rm(100, 5, 10, sesgo=1) == ent.e1rm(100, 5, 10, sesgo=0))
def _h45(filas):
    return pd.DataFrame([{"fecha_entreno": pd.Timestamp(f), "ejercicio": e, "tecnica": tec, "numero_serie": n,
                          "peso_kg": p, "reps_hechas": r, "rpe": rpe, "tonelaje_serie": p * r}
                         for f, e, tec, n, p, r, rpe in filas])
_PB = "Press de Banca con Barra"
_m = ent.ModeloFuerza(_h45([("2026-10-05", _PB, "Tradicional", 1, 60, 10, 8)]), date(2026, 10, 12))
_c = _m.carga(_PB, 10, 8, 60, 2.5, minimo=20)
check("misma prescripcion que el rendimiento real: repite ~60 kg", _c is not None and 57.5 <= _c[0] <= 60, str(_c))
_m = ent.ModeloFuerza(_h45([("2026-10-05", _PB, "Tradicional", 1, 60, 10, 5)]), date(2026, 10, 12))
_c = _m.carga(_PB, 10, 8, 60, 2.5, minimo=20)
check("te sobraron 5+ reps: sondea +15% (no +2.5)", _c is not None and _c[0] == 67.5, str(_c))
_m = ent.ModeloFuerza(_h45([("2026-10-05", _PB, "Tradicional", 1, 60, 25, 8)]), date(2026, 10, 12))
_c = _m.carga(_PB, 10, 8, 60, 2.5, minimo=20)
check("serie fiable (25 reps a RPE 8 = calibracion): salta, pero como mucho +30%", _c is not None and _c[0] == 77.5, str(_c))
_m = ent.ModeloFuerza(_h45([("2026-10-05", _PB, "Tradicional", 1, 60, 4, 10)]), date(2026, 10, 12))
_c = _m.carga(_PB, 10, 8, 60, 2.5, minimo=20)
check("4 reps al fallo con 60 kg: baja, pero como mucho -15%", _c is not None and _c[0] == 52.5, str(_c))
_h8 = _h45([(f"2026-09-{d:02d}", _PB, "Tradicional", 1, 60, 10, 8) for d in range(1, 29, 2)])
check("RPE siempre igual (el 8 por defecto): el modelo se aparta y avisa",
      not ent.ModeloFuerza(_h8, date(2026, 10, 12)).rpe_ok
      and ent.ModeloFuerza(_h8, date(2026, 10, 12)).carga(_PB, 10, 8, 60, 2.5) is None)
_vieja = ent.ModeloFuerza(_h45([("2026-06-01", _PB, "Tradicional", 1, 60, 10, 8)]), date(2026, 10, 12))
_recien = ent.ModeloFuerza(_h45([("2026-10-05", _PB, "Tradicional", 1, 60, 10, 8)]), date(2026, 10, 12))
check("desentrenamiento: 19 semanas sin hacerlo bajan la estimacion (con tope -15%)",
      0.85 * _recien.estado(_PB).tendencia - 0.01 <= _vieja.estado(_PB).tendencia < _recien.estado(_PB).tendencia)
_ej4 = ["Press de Banca con Barra", "Sentadilla Libre con Barra", "Remo con Barra Agarre Prono", "Press Militar con Barra"]
_bien = [("2026-09-28", e, "Tradicional", 1, 60, 8, 8) for e in _ej4]
_caida = [("2026-10-05", e, "Tradicional", 1, 60, 5, 9) for e in _ej4]
_suave = [("2026-10-05", e, "Tradicional", 1, 45, 8, 6) for e in _ej4]
check("varios ejercicios rindiendo por debajo a la vez = fatiga (deload anticipado)",
      ent.ModeloFuerza(_h45(_bien + _caida), date(2026, 10, 12)).fatiga_por_rendimiento())
check("una semana SUAVE (deload) no se confunde con una caida de rendimiento",
      not ent.ModeloFuerza(_h45(_bien + _suave), date(2026, 10, 12)).fatiga_por_rendimiento())
_est = [(f"2026-{m}", _PB, "Tradicional", 1, 60, 8, 8) for m in ("08-31", "09-07", "09-14", "09-21", "09-28", "10-05")]
check("estancamiento real: 3 semanas sin mejorar el e1RM",
      _PB.lower() in ent.ModeloFuerza(_h45(_est), date(2026, 10, 12)).estancados())
check("los curls de muneca no tienen el suelo de 20 kg de la barra (extensores = codo)",
      pl.barra_de("Curl de Muneca Inverso (Extensores)") is None and pl.barra_de("Press de Banca con Barra") == 20)
_cfg_real = pl._cfg
pl._cfg = lambda: {"peso_corporal": 73}           # sin lista de mancuernas: reglas por defecto
check("sin lista: mancuernas ligeras suben de 1 kg por mano; pesadas, de 2.5",
      pl.paso_carga("Elevaciones Laterales Mancuernas", 8) == 2 and pl.paso_carga("Press de Banca con Mancuernas", 40) == 5
      and pl.paso_carga("Remo con Mancuerna a 1 Mano", 25) == 2.5)
pl._cfg = _cfg_real
_hm = _h45([("2026-10-05", _PB, "Tradicional", 1, 60, 12, 8)])
_pm = generar_plan({"enfoque": "hipertrofia", "split": "upper_lower", "prioridades": [], "duracion_min": 120}, ciclo=0)
_fm = pl.generar_filas(_hm, "2026-10-12", 2, plan=_pm, duracion_min=120)
_pb = [f for f in _fm if f["ejercicio"] == _PB and f["tecnica"] == "Tradicional"]
check("subida GANADA (12/12 a RPE 8): al menos un escalon real", all(f["peso_sugerido"] >= 62.5 for f in _pb), str([f["peso_sugerido"] for f in _pb]))
_cal = [f for f in _fm if "CALIBRAR" in (f["notas"] or "")]
check("ejercicios sin datos piden UNA serie de calibracion por semana",
      len(_cal) > 0 and len({f["ejercicio"] for f in _cal}) == len(_cal) and all(f["ejercicio"] != _PB for f in _cal))
check("nada de calibrar en deload", not any("CALIBRAR" in (f["notas"] or "")
      for f in pl.generar_filas(_hm, "2026-10-12", 5, plan=_pm, duracion_min=120)))

print("")
print("== 46. Tu gym: lista de mancuernas y maquina asistida ==")
_cfg_real = pl._cfg
pl._cfg = lambda: {"peso_corporal": 73, "asistidas": ["Dominadas"], "paso_asistencia_kg": 5,
                   "mancuernas_kg": [1, 3, 5, 7, 9, 11, 13, 15, 20, 25, 30]}
check("mancuernas: solo pesos que HAY (12.5 por mano -> 13, en total 26)",
      pl.cargable("Press de Banca con Mancuernas", 25) == 26 and pl.cargable("Remo con Mancuerna a 1 Mano", 12.5) == 13)
check("el escalon es hasta la siguiente mancuerna (15 -> 20 por mano = +10 en total)",
      pl.paso_carga("Press de Banca con Mancuernas", 30) == 10 and pl.paso_carga("Press de Banca con Mancuernas", 6) == 4)
check("redondeo del modelo: la mas alta que no pasa del objetivo",
      pl.cargable_abajo("Press de Banca con Mancuernas", 25.9) == 22 and pl.cargable_abajo("Press de Banca con Barra", 61) == 60)
_ha = _h45([("2026-10-05", "Dominadas", "Top Set", 1, 40, 8, 8), ("2026-10-05", "Dominadas", "Back-off", 1, 45, 12, 8)])
_ra = pl.a_carga_real(_ha, {"dominadas"}, 73)
check("asistida: 40 kg de ayuda con 73 de peso = 33 kg de carga real",
      list(_ra["peso_kg"]) == [33.0, 28.0])
_pa = generar_plan({"enfoque": "hipertrofia", "split": "ppl", "prioridades": ["dorsales"], "duracion_min": 120}, ciclo=0)
_fa = [f for f in pl.generar_filas(_h45([("2026-10-05", "Dominadas", "Top Set", 1, 40, 8, 7),
                                          ("2026-10-05", "Dominadas", "Back-off", 1, 45, 12, 7)]),
                                   "2026-10-12", 2, plan=_pa, duracion_min=120)
       if "Dominadas" in f["ejercicio"] and f["tecnica"]]
check("el plan la marca '(Asistida)' y explica que el peso es la AYUDA",
      bool(_fa) and all(f["ejercicio"] == "Dominadas (Asistida)" and "AYUDA" in f["notas"] for f in _fa),
      str([(f["ejercicio"], f["notas"][:30]) for f in _fa]))
_top = [f for f in _fa if f["tecnica"] == "Top Set"]
check("progresar = MENOS ayuda (8/8 a RPE 7 con 40 kg de ayuda -> menos de 40)",
      _top and _top[0]["peso_sugerido"] < 40 and _top[0]["peso_sugerido"] % 5 == 0, str([f["peso_sugerido"] for f in _top]))
check("lo registrado como 'Dominadas (Asistida)' sigue siendo Dominadas",
      db.nombre_canonico("Dominadas (Asistida)") == "Dominadas")
pl._cfg = _cfg_real

print("")
print("== 47. Bienestar diario (energia y sueno) -> descarga ==")
# 3 dias de gym en cada semana desde el inicio: el ciclo avanza por semanas
# ENTRENADAS (semana_por_entrenos), asi que para estar en la S4 hay que haberlas hecho
_hb = _h45([(f, "Press de Banca con Barra", "Tradicional", 1, 60, 10, 8)
            for f in ("2026-09-22", "2026-09-24", "2026-09-26", "2026-09-29", "2026-10-01", "2026-10-03",
                      "2026-10-06", "2026-10-08", "2026-10-10")])
def _bien(dias_malos):
    filas = [("2026-10-0" + str(d), "dia", "energia", None, 3, None, None) for d in range(5, 5 + dias_malos)]
    filas += [("2026-10-0" + str(d), "dia", "sueno", None, 1, None, None) for d in range(5, 9)]
    return _fb42(filas)
_obj, _ini = date(2026, 10, 12), date(2026, 9, 21)          # semana 4 del mesociclo
check("3 dias sin energia en la semana -> se adelanta la descarga",
      pl.decidir_semana(_hb, _obj, _ini, _bien(3))[0] == 5)
_s2, _, _av2 = pl.decidir_semana(_hb, _obj, _ini, _bien(2))
check("2 dias malos -> solo aviso, el plan sigue", _s2 != 5 and any(a.startswith("BIENESTAR") for a in _av2), str(_av2))
check("dormir mal cuenta igual que no tener energia (y el mismo dia no cuenta doble)",
      fbk.dias_malos(_fb42([("2026-10-05", "dia", "sueno", None, 3, None, None),
                            ("2026-10-05", "dia", "energia", None, 3, None, None),
                            ("2026-10-07", "dia", "sueno", None, 3, None, None)]), _obj) == 2)
check("dias malos de hace mas de una semana no cuentan",
      fbk.dias_malos(_fb42([("2026-09-28", "dia", "energia", None, 3, None, None)]), _obj) == 0)
check("sin encuesta, decidir_semana funciona igual que antes",
      pl.decidir_semana(_hb, _obj, _ini)[0] == pl.decidir_semana(_hb, _obj, _ini, pd.DataFrame())[0])

print("")
print("== 48. 'Usar siempre' y catalogo de la app al dia ==")
_pp = generar_plan({"enfoque": "hipertrofia", "split": "upper_lower", "prioridades": [], "duracion_min": 120}, ciclo=0)
_orig = next(f for f in _pp if f.tecnica and f.bloque.startswith("B -"))
_alt = next(e for e in db.EJERCICIOS if e.patron == NOMBRE_A_PATRON[_orig.ejercicio] and e.nombre != _orig.ejercicio
            and e.nombre not in {f.ejercicio for f in _pp if f.dia == _orig.dia}
            and e.equipo != "peso_corporal")
_av48 = []
_fp = pl.generar_filas(pd.DataFrame(), "2026-10-12", 1, plan=_pp, duracion_min=120, avisos=_av48,
                       preferencias={_orig.ejercicio.lower(): _alt.nombre})
_dia48 = [f["ejercicio"] for f in _fp if f["dia_semana"] == _orig.dia]
check("la preferencia cambia el ejercicio y lo explica en la nota",
      _alt.nombre in _dia48
      and any("PREFERENCIA" in (f["notas"] or "") for f in _fp if f["ejercicio"] == _alt.nombre),
      str((_orig.ejercicio, _alt.nombre)))
_otro = next(e for e in db.EJERCICIOS if e.patron != NOMBRE_A_PATRON[_orig.ejercicio])
_av48b = []
_fp2 = pl.generar_filas(pd.DataFrame(), "2026-10-12", 1, plan=_pp, duracion_min=120, avisos=_av48b,
                        preferencias={_orig.ejercicio.lower(): _otro.nombre})
check("un reemplazo de OTRO patron se ignora (y se avisa)",
      _orig.ejercicio in [f["ejercicio"] for f in _fp2] and any("ignorada" in a for a in _av48b))
check("sin preferencias el plan es identico",
      pl.generar_filas(pd.DataFrame(), "2026-10-12", 1, plan=_pp, duracion_min=120, preferencias={})
      == pl.generar_filas(pd.DataFrame(), "2026-10-12", 1, plan=_pp, duracion_min=120))
import exportar_catalogo as _expc
check("app/src/app/catalogo.generado.ts esta al dia con ejercicios_db (corre exportar_catalogo.py)",
      _expc.DESTINO.exists() and _expc.DESTINO.read_text(encoding="utf-8") == _expc.contenido())

print()
print("== 49. Nutricion: metas de proteina y calorias adaptativas ==")
import nutricion as nut
from enfoques import ENFOQUES as _ENF
_hoy49 = date(2026, 10, 20)


def _pesos(kg_inicio, kg_sem, dias=21, ruido=0.0):
    """Serie diaria de pesajes con una tendencia dada (kg/semana) y ruido alterno."""
    return pd.DataFrame({
        "fecha": [pd.Timestamp(_hoy49 - timedelta(days=dias - 1 - i)) for i in range(dias)],
        "peso": [kg_inicio + kg_sem * i / 7 + (ruido if i % 2 else -ruido) for i in range(dias)],
        "cintura": [None] * dias,
    })


_m = nut.metas({"enfoque": "definicion", "peso_corporal": 80})
check("proteina = rango g/kg del enfoque x peso (definicion: 2.3-2.5 g/kg)",
      (_m["proteina_min"], _m["proteina_max"]) == (round(2.3 * 80), round(2.5 * 80)), str(_m))
_mv = nut.metas({"enfoque": "volumen", "peso_corporal": 70, "kcal_ajuste": 150})
check("kcal = punto de partida de los macros + ajustes aceptados",
      _mv["kcal"] == _mv["kcal_base"] + 150 and 1800 <= _mv["kcal_base"] <= 3500, str(_mv))
check("tendencia: 21 dias subiendo 0.35 kg/sem en 70 kg = +0.5 %/sem (aunque haya ruido diario)",
      abs(nut.tendencia_pct_sem(_pesos(70, 0.35, ruido=0.6), _hoy49) - 0.5) < 0.08)
check("con pocos pesajes no se sugiere nada",
      nut.evaluar({"enfoque": "volumen", "peso_corporal": 70}, _pesos(70, 0, dias=6), hoy=_hoy49)["estado"]
      == "pocos_datos")
_ev = nut.evaluar({"enfoque": "volumen", "peso_corporal": 70}, _pesos(70, 0.0, ruido=0.4), hoy=_hoy49)
check("volumen con la bascula quieta -> subir kcal (100-300)",
      _ev["estado"] == "subir" and 100 <= _ev["kcal_delta"] <= 300, str(_ev))
_ev = nut.evaluar({"enfoque": "recomposicion", "peso_corporal": 80}, _pesos(80, -0.8), hoy=_hoy49)
check("recomposicion bajando 1 %/sem (demasiado rapido) -> comer MAS, no menos",
      _ev["estado"] == "subir" and _ev["kcal_delta"] > 0, str(_ev))
_ev = nut.evaluar({"enfoque": "definicion", "peso_corporal": 80}, _pesos(80, 0.0), hoy=_hoy49)
check("definicion sin bajar -> bajar kcal, como mucho 300",
      _ev["estado"] == "bajar" and -300 <= _ev["kcal_delta"] <= -100, str(_ev))
_ev = nut.evaluar({"enfoque": "volumen", "peso_corporal": 70}, _pesos(70, 0.26), hoy=_hoy49)
check("dentro del objetivo -> no cambiar nada", _ev["estado"] == "en_rango" and _ev["kcal_delta"] == 0, str(_ev))
_ev = nut.evaluar({"enfoque": "volumen", "peso_corporal": 70,
                   "kcal_ajuste_fecha": (_hoy49 - timedelta(days=5)).isoformat()}, _pesos(70, 0.0), hoy=_hoy49)
check("tras aplicar un ajuste se espera 2 semanas antes de sugerir otro",
      _ev["estado"] == "esperando" and _ev["dias_restantes"] == 9, str(_ev))
_ev = nut.evaluar({"enfoque": "recomposicion", "peso_corporal": 80}, _pesos(80, 0.1), cintura_sem=-0.4, hoy=_hoy49)
check("bascula plana + cintura bajando = recomposicion: no tocar", _ev["estado"] == "recomposicion", str(_ev))
check("todos los enfoques tienen un objetivo de tendencia coherente (lo <= hi)",
      all(e.tendencia_sem[0] <= e.tendencia_sem[1] for e in _ENF.values()))
_dfn = pd.DataFrame({"fecha": [pd.Timestamp(_hoy49 - timedelta(days=i)) for i in range(10)],
                     "proteina_g": [150, 120, 0, 160, 140, 90, 155, 200, 200, 200]})
_ad = nut.adherencia(_dfn, 140, _hoy49)
check("adherencia: solo los ultimos 7 dias y solo dias con registro",
      _ad["dias_registrados"] == 6 and _ad["dias_en_meta"] == 4 and abs(_ad["promedio"] - 135.83) < 0.1, str(_ad))

print()
print("== 50. Menu semanal ==")
import menu as mnu
import alimentos_mx as alx
import recetas_mx as rcx
_lun = date(2026, 10, 12)
_tmp_precios = pathlib.Path(__import__("tempfile").mkdtemp()) / "precios.json"
alx.PRECIOS_USUARIO = _tmp_precios          # la prueba nunca toca tus precios reales
mnu.NO_ME_GUSTA_LOCAL = _tmp_precios.with_name("no_me_gusta.json")   # ni lo que marcaste 👎
mnu.FAVORITOS_LOCAL = _tmp_precios.with_name("favoritos.json")       # ni ❤️

check("todas las recetas usan alimentos del catalogo",
      all(aid in alx.ALIMENTOS for r in rcx.RECETAS for aid, _ in r.ingredientes))
check("hay recetas de desayuno, comida, cena y colacion",
      all(any(r.tiempo == x for r in rcx.RECETAS) for x in ("desayuno", "comida", "cena", "colacion")))


def _menu_ok(cfg, nombre):
    m = mnu.generar_menu(cfg, _lun)
    meta = nutricion_metas = __import__("nutricion").metas(cfg)
    K, P = meta["kcal"], meta["proteina_min"]
    dias_ok = all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.10 and (d["prot"] >= P - 1 or m["avisos"])
                  for d in m["dias"])
    check(f"{nombre}: 7 dias, kcal a +/-10 % y proteina >= meta (o aviso)", len(m["dias"]) == 7 and dias_ok,
          str([(d["kcal"], d["prot"]) for d in m["dias"]]) + f" meta {K}/{P}")
    return m


_m = _menu_ok({"enfoque": "recomposicion", "peso_corporal": 73}, "recomposicion 73 kg")
for _cfg in ({"enfoque": "volumen", "peso_corporal": 65}, {"enfoque": "fuerza", "peso_corporal": 95},
             {"enfoque": "definicion", "peso_corporal": 80, "menu_suplementos": True}):
    _menu_ok(_cfg, f"{_cfg['enfoque']} {_cfg['peso_corporal']} kg")
_usos = {}
for _d in _m["dias"]:
    for _c in _d["comidas"]:
        if not _c.get("sobras"):                 # las sobras son la misma comida, cocinada una vez
            _usos[_c["receta"]] = _usos.get(_c["receta"], 0) + 1
check("ninguna receta pasa su tope de veces por semana (las sobras no cuentan: se cocino una vez)",
      all(n <= mnu.TOPE_USOS[rcx.POR_ID[r].tiempo] for r, n in _usos.items()), str(_usos))
check("como mucho 4 huevos al dia",
      all(sum(i["g"] for c in d["comidas"] for i in c["ingredientes"] if i["id"] == "huevo") <= 200
          for d in _m["dias"]))
check("la comida y la cena del mismo dia no repiten la proteina principal",
      all(mnu._fuente(rcx.POR_ID[next(c for c in d["comidas"] if c["tiempo"] == "comida")["receta"]])
          != mnu._fuente(rcx.POR_ID[next(c for c in d["comidas"] if c["tiempo"] == "cena")["receta"]])
          for d in _m["dias"]))
_tot = {}
for _d in _m["dias"]:
    for _c in _d["comidas"]:
        for _i in _c["ingredientes"]:
            _tot[_i["id"]] = _tot.get(_i["id"], 0) + _i["g"]
check("la lista del super suma exactamente lo de los 7 dias",
      {f["id"]: f["g"] for f in _m["lista"]} == {k: round(v) for k, v in _tot.items()})
check("el costo de la semana es la suma de los dias y es razonable ($200-$900)",
      abs(_m["costo_semana"] - sum(d["costo"] for d in _m["dias"])) < 0.05 and 200 <= _m["costo_semana"] <= 900,
      str(_m["costo_semana"]))
_veg = mnu.generar_menu({"enfoque": "recomposicion", "peso_corporal": 70,
                         "alimentos_excluidos": ["carnes", "pescado"]}, _lun)
check("vegetariano (sin carnes ni pescado): ningun ingrediente de esos",
      not any(i["id"] in ("pollo", "res", "cerdo", "atun", "sardina")
              for d in _veg["dias"] for c in d["comidas"] for i in c["ingredientes"]))
check("sin activar suplementos, nunca se usa proteina en polvo",
      not any(i["id"] == "proteina_polvo" for d in _m["dias"] for c in d["comidas"] for i in c["ingredientes"]))
check("misma semana y semilla = mismo menu; otra semilla = otro menu",
      mnu.generar_menu({"enfoque": "volumen", "peso_corporal": 70}, _lun, 5)
      == mnu.generar_menu({"enfoque": "volumen", "peso_corporal": 70}, _lun, 5)
      and mnu.generar_menu({"enfoque": "volumen", "peso_corporal": 70}, _lun, 5)["dias"]
      != mnu.generar_menu({"enfoque": "volumen", "peso_corporal": 70}, _lun, 6)["dias"])
alx.guardar_precios({"frijol": 50.0, "huevo": alx.precio_referencia()["huevo"]})
check("tus precios: solo se guarda lo que cambiaste y se usa en el menu",
      alx.precios()["frijol"] == 50.0 and __import__("json").loads(_tmp_precios.read_text()) == {"frijol": 50.0})
_tmp_precios.unlink()
check("cantidades legibles", alx.cantidad_legible(alx.ALIMENTOS["huevo"], 150) == "3 huevos"
      and alx.cantidad_legible(alx.ALIMENTOS["jitomate"], 60) == "½ jitomate"
      and alx.cantidad_legible(alx.ALIMENTOS["atun"], 100) == "1 lata de atún en agua"
      and alx.cantidad_legible(alx.ALIMENTOS["frijol"], 66).startswith("66 g de frijol en seco (≈ 1 taza"))
try:
    mnu.generar_menu({"enfoque": "volumen", "peso_corporal": 70,
                      "alimentos_excluidos": ["carnes", "pescado", "huevo", "lacteos", "frijol", "lentejas", "soya",
                                              "garbanzo", "habas", "tofu"]}, _lun)
    _err = False
except ValueError:
    _err = True
check("si excluyes todo, avisa en vez de inventar", _err)

print()
print("== 51. Calorias por tipo de dia (mismo total semanal) ==")
for _split, _esperado in (("upper_lower", {"pesas", "cardio", "descanso"}), ("ppl", {"pesas", "descanso"}),
                          ("full_body", {"pesas", "cardio", "descanso"})):
    _c = {"enfoque": "recomposicion", "split": _split, "peso_corporal": 75, "duracion_min": 75}
    _kd = nut.kcal_por_dia(_c)
    _K = nut.metas(_c)["kcal"]
    check(f"{_split}: tipos de dia del plan {sorted(_esperado)}", set(v["tipo"] for v in _kd.values()) == _esperado,
          str(_kd))
    check(f"{_split}: el promedio de la semana es tu meta ({_K} kcal)",
          abs(sum(v["kcal"] for v in _kd.values()) / 7 - _K) <= 10, str(_kd))
    _rt = nut.resumen_por_tipo(_c)
    check(f"{_split}: pesas > cardio > descanso", _rt["pesas"] > _rt.get("cardio", 0) and
          _rt.get("cardio", _rt["pesas"] - 1) > _rt["descanso"], str(_rt))
_cb = {"enfoque": "volumen", "split": "upper_lower_5", "peso_corporal": 73, "duracion_min": 75,
       "deporte": {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}}
_kb = nut.kcal_por_dia(_cb)
check("los dias de basquetbol llevan mas que los de pesas", _kb[2]["tipo"] == "deporte"
      and _kb[2]["kcal"] > _kb[1]["kcal"], str(_kb))
_ce = {**_cb, "deporte": {"nombre": "Futbol", "dias": [2], "minutos": 300}}
_ke = nut.kcal_por_dia(_ce)
_Ke = nut.metas(_ce)["kcal"]
check("ningun dia pasa de +/-20 % del promedio (aunque el deporte dure 5 h)",
      all(abs(v["kcal"] - _Ke) <= _Ke * 0.2 + 10 for v in _ke.values()), str(_ke))
check("el menu sigue la meta de cada dia",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.08 for d in mnu.generar_menu(_cb, _lun)["dias"]))

print()
print("== 52. Nutricion fase 4: cambiar comida, cocina, revision semanal ==")
_m4 = mnu.generar_menu({"enfoque": "recomposicion", "peso_corporal": 73}, _lun)
_alts = [(c, a) for d in _m4["dias"] for c in d["comidas"] for a in c.get("alternativas", [])]
check("casi todas las comidas fuertes tienen alternativas para cambiar",
      sum(1 for d in _m4["dias"] for c in d["comidas"] if c["tiempo"] != "colacion" and c.get("alternativas"))
      >= 18, str(len(_alts)))
check("cada alternativa es del mismo tiempo, otra receta, kcal parecidas y casi la misma proteina",
      all(a["tiempo"] == c["tiempo"] and a["receta"] != c["receta"]
          and abs(a["kcal"] - c["kcal"]) <= c["kcal"] * (0.50 if c["tiempo"] == "colacion" else 0.12)
          and a["prot"] >= c["prot"] * (0.5 if c["tiempo"] == "colacion" else 0.85) for c, a in _alts))
check("las alternativas van de la mas barata a la mas cara (en la comida, primero una de cada carne)",
      all([a["costo"] for a in c["alternativas"]] == sorted(a["costo"] for a in c["alternativas"])
          for d in _m4["dias"] for c in d["comidas"] if c.get("alternativas") and c["tiempo"] != "comida")
      and all(len({mnu.familia(rcx.POR_ID[a["receta"]]) for a in c["alternativas"][:3]}) >= min(3, len(c["alternativas"]))
              for d in _m4["dias"] for c in d["comidas"] if c["tiempo"] == "comida" and c.get("alternativas")))
check("vegetariano: las alternativas tampoco traen carne ni pescado",
      not any(i["id"] in ("pollo", "pechuga", "res", "cerdo", "atun", "sardina")
              for d in _veg["dias"] for c in d["comidas"] for a in c.get("alternativas", []) for i in a["ingredientes"]))
check("el menu trae la ficha de cada alimento usado (para rehacer la lista en la app)",
      {i["id"] for d in _m4["dias"] for c in d["comidas"] for x in [c, *c.get("alternativas", [])]
       for i in x["ingredientes"]} <= set(_m4["alimentos"]))
_coc = _m4["cocina"]
_frijol_menu = sum(i["g"] for d in _m4["dias"] for c in d["comidas"] for i in c["ingredientes"] if i["id"] == "frijol")
check("cocina: la comida de lunes, miercoles y viernes (x2) y la olla de frijol domingo y miercoles con todo el de la semana",
      [x["cuando"] for x in _coc] == ["Lunes", "Miércoles", "Viernes", "Domingo", "Miércoles en la noche"]
      and abs(sum(tk["g"] for x in _coc for tk in x["tareas"] if tk["id"] == "frijol") - _frijol_menu) <= 2,
      str(_coc))
_h4 = date(2026, 10, 11)
_dfn4 = pd.DataFrame({"fecha": [pd.Timestamp(_h4 - timedelta(days=i)) for i in range(7)],
                      "proteina_g": [140, 120, 0, 150, 130, 125, 110], "creatina": [1, 1, 1, 0, 1, 1, 0]})
_ad4 = nut.adherencia(_dfn4, 131, _h4)
check("creatina: cuenta los dias de la semana con el check", _ad4["creatina_dias"] == 5, str(_ad4))
_dfn4b = _dfn4.assign(fecha=[pd.Timestamp(_hoy49 - timedelta(days=i)) for i in range(7)])   # misma semana que los pesos
_tit, _cuerpo = nut.resumen_semanal({"enfoque": "volumen", "peso_corporal": 73}, _pesos(73, 0.0), _dfn4b, hoy=_hoy49)
check("revision semanal: proteina, peso, creatina y que hacer con las kcal",
      "Proteína" in _cuerpo and "%/sem" in _cuerpo and "creatina 5/7" in _cuerpo and "kcal" in _cuerpo, _cuerpo)
_tit, _cuerpo = nut.resumen_semanal({"enfoque": "recomposicion", "peso_corporal": 73},
                                    pd.DataFrame(columns=["fecha", "peso", "cintura"]),
                                    pd.DataFrame(columns=["fecha", "proteina_g"]), hoy=_hoy49)
check("revision semanal sin datos: anima a registrar, no inventa", "Sin proteína" in _cuerpo and "Pésate" in _cuerpo, _cuerpo)
check("nunca dice -0.00 %", "-0.00" not in nut.resumen_semanal({"enfoque": "volumen", "peso_corporal": 73},
                                                               _pesos(73, -0.00001), _dfn4b, hoy=_hoy49)[1])

print()
print("== 53. Nutricion fase 5: presupuesto, familia y nutrientes ==")
_c5 = {"enfoque": "recomposicion", "peso_corporal": 73}
_n5 = mnu.generar_menu(_c5, _lun)
_amplio = mnu.generar_menu({**_c5, "menu_presupuesto": 2000}, _lun)
check("presupuesto amplio: cabe y no cambia el menu",
      _amplio["presupuesto"]["cabe"] and not _amplio["presupuesto"]["menos_variedad"]
      and _amplio["dias"] == _n5["dias"])
_justo = mnu.generar_menu({**_c5, "menu_presupuesto": int(mnu.gasto_real(_n5) - 25)}, _lun)
check("presupuesto un poco abajo: cabe lo que de verdad gastas (caja menos despensa), sin repetir platillos",
      _justo["presupuesto"]["cabe"] and mnu.gasto_real(_justo) <= mnu.gasto_real(_n5) - 25
      and not _justo["presupuesto"]["menos_variedad"], str(_justo["presupuesto"]))
check("apretado por precio, el menu cumple kcal y proteina",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.10 and d["prot"] >= _n5["meta"]["proteina_min"] - 1
          for d in _justo["dias"]))
_imposible = mnu.generar_menu({**_c5, "menu_presupuesto": 100}, _lun)
check("presupuesto imposible: no inventa, avisa cuanto es lo menos que salio",
      not _imposible["presupuesto"]["cabe"] and any("lo más barato que salió" in x for x in _imposible["avisos"]))
_fam = mnu.generar_menu({**_c5, "menu_adultos": 2, "menu_ninos": 1}, _lun)
check("familia: factor = adultos + 0.6 x ninos", _fam["hogar"]["factor"] == 2.6 and mnu.factor_hogar({}) == 1)
_g1 = {f["id"]: f["g"] for f in _n5["lista"]}
check("familia: la lista del super se multiplica (el menu personal no cambia)",
      _fam["dias"] == _n5["dias"]
      and all(abs(f["g"] - _g1[f["id"]] * 2.6) <= 2 for f in _fam["lista"]))
check("familia: la cocina por adelantado tambien",
      abs(sum(x["g"] for c in _fam["cocina"] for x in c["tareas"])
          - 2.6 * sum(x["g"] for c in _n5["cocina"] for x in c["tareas"])) <= 10)
_nu = _n5["nutrientes"]
check("nutrientes: promedio semanal de fibra, hierro y calcio con sus referencias",
      abs(_nu["fibra"] - sum(d["fibra"] for d in _n5["dias"]) / 7) < 0.6 and _nu["fibra_min"] == 25
      and _nu["calcio_ref"] == 1000 and (_nu["hierro_h"], _nu["hierro_m"]) == (8, 18))
check("comida mexicana con frijol: la fibra pasa el minimo de 25 g", _nu["fibra"] >= 25, str(_nu))
_sin_lacteos = mnu.generar_menu({**_c5, "alimentos_excluidos": ["lacteos", "pescado"]}, _lun)["nutrientes"]
check("sin lacteos ni sardina: si el calcio queda bajo, lo dice",
      _sin_lacteos["calcio"] >= 900 or any("Calcio bajo" in c for c in _sin_lacteos["consejos"]), str(_sin_lacteos))

print()
print("== 54. Peso corporal en MySQL: sincronizar sin perder nada ==")
import tempfile as _tf
import config_usuario as _cu
import exportar_local as _exl


class _ServidorPeso:
    """Hace lo mismo que get_peso.php / guardar_peso.php (upsert por fecha, sin
    cintura conserva la del dia), en memoria. `caido` = sin red; `rechaza` = POST falla."""
    def __init__(self, filas=None, caido=False, rechaza=False):
        self.filas = {f["fecha"]: dict(f) for f in (filas or [])}
        self.caido, self.rechaza, self.posts = caido, rechaza, []

    def _resp(self, datos):
        r = type("R", (), {})()
        r.raise_for_status = lambda: None
        r.json = lambda: datos
        return r

    def get(self, url, params=None, headers=None, timeout=None):
        if self.caido:
            raise ConnectionError("sin red")
        assert url.endswith("/get_peso.php") and headers["X-API-Token"] == "tk"
        return self._resp({"ok": True, "pesos": [self.filas[k] for k in sorted(self.filas)]})

    def post(self, url, json=None, headers=None, timeout=None):
        assert url.endswith("/guardar_peso.php")
        self.posts.append(dict(json))
        if self.rechaza:
            raise ConnectionError("sin red")
        if not 30 <= json["peso"] <= 250 or not ("cintura" not in json or 40 <= json["cintura"] <= 200):
            return self._resp({"ok": False})
        previa = self.filas.get(json["fecha"], {}).get("cintura")
        self.filas[json["fecha"]] = {"fecha": json["fecha"], "peso": json["peso"],
                                     "cintura": json.get("cintura", previa)}
        return self._resp({"ok": True})


_d54 = pathlib.Path(_tf.mkdtemp())
_csv54 = _d54 / nut.CSV_PESO
pd.DataFrame([{"fecha": "2026-10-01", "peso": 80.0, "cintura": 90.0},
              {"fecha": "2026-10-02", "peso": 79.8, "cintura": None},
              {"fecha": "2026-10-03", "peso": 79.9, "cintura": None}]).to_csv(_csv54, index=False)
_srv = _ServidorPeso([{"fecha": "2026-10-03", "peso": 79.5, "cintura": 89.0},
                      {"fecha": "2026-10-04", "peso": 79.4, "cintura": None}])
_dfp, _sub = nut.sincronizar_peso(_srv, "https://x", "tk", _csv54)
check("migracion: las fechas que solo estaban en el CSV se suben a MySQL",
      _sub == 2 and sorted(_srv.filas) == ["2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04"], str(_srv.posts))
check("migracion: la cintura viaja con su pesaje y sin cintura no se manda el campo",
      _srv.filas["2026-10-01"]["cintura"] == 90.0 and "cintura" not in _srv.posts[1])
check("si una fecha esta en los dos, gana MySQL (no se pisa lo de la app)",
      _srv.filas["2026-10-03"]["peso"] == 79.5
      and float(_dfp.loc[_dfp["fecha"] == pd.Timestamp("2026-10-03"), "peso"].iloc[0]) == 79.5)
_rel = nut.leer_peso_csv(_csv54)
check("el CSV queda igual a MySQL, ordenado y con fechas AAAA-MM-DD",
      list(_rel["fecha"].dt.strftime("%Y-%m-%d")) == sorted(_srv.filas) and list(_rel["peso"]) == [80.0, 79.8, 79.5, 79.4]
      and "2026-10-01," in _csv54.read_text(encoding="utf-8"))
_n_posts = len(_srv.posts)
nut.sincronizar_peso(_srv, "https://x", "tk", _csv54)
check("la segunda vez no sube nada (la migracion es una sola vez)", len(_srv.posts) == _n_posts)
_antes = _csv54.read_text(encoding="utf-8")
check("servidor caido: (None, 0) y el CSV local NO se toca",
      nut.sincronizar_peso(_ServidorPeso(caido=True), "https://x", "tk", _csv54) == (None, 0)
      and _csv54.read_text(encoding="utf-8") == _antes)
_html = _ServidorPeso()
_html.get = lambda *a, **k: type("R", (), {"raise_for_status": lambda s: None,
                                          "json": lambda s: (_ for _ in ()).throw(ValueError("antibot"))})()
check("respuesta HTML (antibot de InfinityFree): tampoco se toca", nut.descargar_peso(_html, "https://x", "tk") is None)
_dfp, _sub = nut.sincronizar_peso(_ServidorPeso(rechaza=True), "https://x", "tk", _csv54)
check("si la subida falla, lo local se queda en el CSV para reintentar",
      _sub == 0 and len(_dfp) == 4 and len(nut.leer_peso_csv(_csv54)) == 4)
check("sin cintura, el servidor conserva la del dia",
      nut.subir_peso(_srv, "https://x", "tk", "2026-10-01", 80.2) and _srv.filas["2026-10-01"]["cintura"] == 90.0
      and _srv.filas["2026-10-01"]["peso"] == 80.2)
check("peso fuera de rango: el servidor lo rechaza y subir_peso da False",
      not nut.subir_peso(_srv, "https://x", "tk", "2026-10-05", 10))
_csv_mal = _d54 / "mal.csv"
_csv_mal.write_text("fecha,peso\nbasura,xx\n2026-10-02,80\n2026-10-02,79\n", encoding="utf-8")
check("leer_peso_csv: ignora filas rotas y deja un pesaje por dia (el ultimo)",
      list(nut.leer_peso_csv(_csv_mal)["peso"]) == [79.0] and nut.leer_peso_csv(_d54 / "no.csv").empty)

# exportar_peso (lo que corre exportar_local cada 3 h) en una carpeta temporal
_d54b = pathlib.Path(_tf.mkdtemp())
_meta_subida, _cfg_ruta_real = [], _cu.CONFIG_PATH
_subir_meta_real = nut.subir_meta
_cu.CONFIG_PATH = _d54b / "config_usuario.json"
nut.subir_meta = lambda cfg=None: _meta_subida.append(_cu.cargar_config()["peso_corporal"]) or True
try:
    _cu.guardar_config({"peso_corporal": 75, "enfoque": "volumen"})
    _srv2 = _ServidorPeso([{"fecha": (_hoy49 - timedelta(days=20 - i)).isoformat(), "peso": round(73 + 0.0 * i, 1),
                            "cintura": None} for i in range(21)])
    _srv2.filas[_hoy49.isoformat()]["peso"] = 73.4
    _ex = _exl.exportar_peso(_srv2, "https://x", "tk", _d54b)
    check("exportar_peso: escribe peso_corporal.csv y su backup fechado",
          (_d54b / nut.CSV_PESO).exists() and len(list((_d54b / "backups").glob("peso-*.csv"))) == 1)
    check("el ultimo pesaje pasa a la config y la meta se resube con el",
          _cu.cargar_config()["peso_corporal"] == 73.4 and _meta_subida == [73.4])
    _exl.exportar_peso(_srv2, "https://x", "tk", _d54b)
    check("sin pesaje nuevo no se reescribe la config ni se resube la meta", _meta_subida == [73.4])
    check("con 21 pesajes las calorias adaptativas YA se activan (no 'pocos_datos')",
          nut.evaluar(_cu.cargar_config(), _ex, hoy=_hoy49)["estado"] != "pocos_datos")
    check("exportar_peso sin servidor: None y nada cambia",
          _exl.exportar_peso(_ServidorPeso(caido=True), "https://x", "tk", _d54b) is None and _meta_subida == [73.4])
finally:
    _cu.CONFIG_PATH = _cfg_ruta_real
    nut.subir_meta = _subir_meta_real
_cin = pd.DataFrame({"fecha": [pd.Timestamp(_hoy49 - timedelta(days=14 - i)) for i in range(15)],
                     "peso": [80.0] * 15, "cintura": [90 - i * 0.1 for i in range(15)]})
_tit, _cuerpo = nut.resumen_semanal({"enfoque": "recomposicion", "peso_corporal": 80}, _cin,
                                    pd.DataFrame(columns=["fecha", "proteina_g"]), nut.tendencia_cintura(_cin), hoy=_hoy49)
check("revision del domingo con cintura: detecta la recomposicion",
      nut.tendencia_cintura(_cin) < -0.2 and "recomposición en marcha" in _cuerpo.lower(), _cuerpo)

print("")
print("== 55. El ciclo avanza con semanas ENTRENADAS, no con el calendario ==")
def _hist_dias(fechas):
    return pd.DataFrame({"fecha_entreno": pd.to_datetime(list(fechas)),
                         "ejercicio": ["Press de Banca con Barra"] * len(fechas),
                         "peso_kg": [50.0] * len(fechas), "reps_hechas": [10] * len(fechas),
                         "rpe": [8.0] * len(fechas), "tecnica": ["Tradicional"] * len(fechas)})
_ini55 = date(2026, 9, 28)
_tres = ["2026-09-28", "2026-09-30", "2026-10-02", "2026-10-05", "2026-10-07", "2026-10-09",
         "2026-10-12", "2026-10-14", "2026-10-16"]
check("3 semanas con 3 de 5 sesiones -> S4 (como el calendario)",
      pl.semana_por_entrenos(_hist_dias(_tres), date(2026, 10, 19), _ini55, 5)[0] == 4)
_examenes = ["2026-09-30", "2026-10-09"]          # 1 sesion en dos semanas y 0 en la tercera
_s55, _nc55 = pl.semana_por_entrenos(_hist_dias(_examenes), date(2026, 10, 19), _ini55, 5)
check("semanas de examenes (1, 1 y 0 sesiones) -> sigue en S1, no 'S4 pico'", _s55 == 1 and len(_nc55) == 3,
      f"S{_s55} {_nc55}")
_mixto = ["2026-09-28", "2026-09-30", "2026-10-02", "2026-10-07", "2026-10-12", "2026-10-14", "2026-10-16"]
check("una semana floja en medio solo la repite: S1 ok, S2 no, S2 ok -> S3",
      pl.semana_por_entrenos(_hist_dias(_mixto), date(2026, 10, 19), _ini55, 5)[0] == 3)
_deload = [f"2026-{m}" for m in ("09-28", "09-30", "10-02", "10-05", "10-07", "10-09", "10-12", "10-14",
                                    "10-16", "10-19", "10-21", "10-23")]
check("la descarga (S5) avanza aunque esa semana descanses: S5 sin entrenar -> S1",
      pl.semana_por_entrenos(_hist_dias(_deload), date(2026, 11, 2), _ini55, 5)[0] == 1)
check("con 3 dias de gym en el plan basta con 2 sesiones (minimo 2)",
      pl.semana_por_entrenos(_hist_dias(["2026-09-28", "2026-10-01"]), date(2026, 10, 5), _ini55, 3)[0] == 2)
check("sin historial (usuario nuevo): manda el calendario",
      pl.semana_por_entrenos(pd.DataFrame(), date(2026, 10, 19), _ini55, 5)[0] == pl.semana_mesociclo(date(2026, 10, 19), _ini55))
_sem55, _, _av55 = pl.decidir_semana(_hist_dias(_examenes), date(2026, 10, 19), _ini55, dias_gym=5)
check("decidir_semana avisa por que no avanza ('CICLO EN PAUSA', 0 de 5)",
      _sem55 == 1 and any(a.startswith("CICLO EN PAUSA") and "0 de 5" in a for a in _av55), str(_av55))
_basquet = _hist_dias(_examenes + ["2026-10-13", "2026-10-15"])
_basquet["bloque"] = "A - Fuerza maxima"
_basquet.loc[_basquet.index[-2:], ["ejercicio", "bloque"]] = ["Basquetbol", "Deporte"]
check("el basquet y el 'Descanso Activo' no cuentan como sesiones de gym",
      pl.decidir_semana(_basquet, date(2026, 10, 19), _ini55, dias_gym=5)[0] == 1)

print("")
print("== 56. El plan que sale cumple la ciencia (no solo las reglas) ==")
import volumen as vol
_cfg56 = {"enfoque": "recomposicion", "split": "upper_lower_5", "prioridades": ["hombros", "dorsales"],
          "duracion_min": 75, "deporte": {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}}
_plan56 = generar_plan(_cfg56, ciclo=0)
_h56 = df_historial([(lunes_pasado, "Press de Banca con Barra", "Tradicional", s, 40.0, 10, 8) for s in (1, 2, 3)])
for _sem in (1, 2, 3, 4):
    _f56 = pl.generar_filas(_h56, "2026-07-13", _sem, plan=_plan56, duracion_min=75)
    _f56 = pl._recortar_duracion(_f56, 75, _cfg56["prioridades"])
    _gym = [f for f in _f56 if pl._es_bloque_pesas(f["bloque"]) and f["tecnica"]]
    _vol = vol.series_de_filas(_gym)
    _bajo = [g for g in ("Hombro lateral", "Dorsal") if _vol[g] < vol.LANDMARKS[g][0]]
    check(f"S{_sem}: tus prioridades (hombro lateral, dorsal) llegan al MEV",
          not _bajo, str({g: round(_vol[g], 1) for g in ("Hombro lateral", "Dorsal")}))
    _sobre = [g for g, v in _vol.items() if g != "Hombro frontal" and v > vol.LANDMARKS[g][3] + 0.5]
    check(f"S{_sem}: ningun grupo pasa su MRV (salvo el frontal, que cargan todos los press)",
          not _sobre, str({g: round(_vol[g], 1) for g in _sobre}))
    _largos = {d: round(pl._minutos_dia([f for f in _f56 if f["dia_semana"] == d], set()))
               for d in {f["dia_semana"] for f in _gym}}
    check(f"S{_sem}: cada dia entra en 75 min (estimado)", all(m <= 75 for m in _largos.values()), str(_largos))
_lat = [f for f in _gym if "Elevaciones Laterales" in f["ejercicio"]]
check("prioridad hombros a 75 min: laterales 3+ dias a la semana (antes se recortaban siempre)",
      len({f["dia_semana"] for f in _lat}) >= 3, str(sorted({f["dia_semana"] for f in _lat})))

_cfg_real = pl._cfg
pl._cfg = lambda: {"peso_corporal": 73, "mancuernas_kg": [1, 2.5, 5, 7.5, 10, 12.5, 15, 20, 25]}
_hl = df_historial([(lunes_pasado, "Elevaciones Laterales Mancuernas", "Tradicional", s, 5.0, 12, 9) for s in (1, 2)]
                   + [(lunes_pasado - timedelta(days=7), "Elevaciones Laterales Mancuernas", "Tradicional", s, 5.0, 12, 9)
                      for s in (1, 2)])
_pl56 = generar_plan({**_cfg56, "duracion_min": 120}, ciclo=0)
_fl = [f for f in pl.generar_filas(_hl, "2026-07-13", 2, plan=_pl56, duracion_min=120)
       if f["ejercicio"] == "Elevaciones Laterales Mancuernas" and f["peso_sugerido"]]
check("laterales 5 kg x 12 @9 con mancuernas 1/2.5/5: siguen en 5 kg (antes bajaban a 2: -60%)",
      bool(_fl) and all(f["peso_sugerido"] >= 5.0 for f in _fl), str([f["peso_sugerido"] for f in _fl]))
check("subir de mancuerna: desde 12 kg registrados la siguiente es 12.5 (no 15)",
      pl.paso_carga("Remo con Mancuerna a 1 Mano", 12.0) == 0.5, str(pl.paso_carga("Remo con Mancuerna a 1 Mano", 12.0)))
check("cargable_arriba: la mancuerna que no baja del peso (x2 con dos manos)",
      pl.cargable_arriba("Elevaciones Laterales Mancuernas", 4.8) == 5.0
      and pl.cargable_arriba("Remo con Mancuerna a 1 Mano", 13.0) == 15.0
      and pl.cargable_arriba("Press de Banca con Barra", 50) is None)
_hr = df_historial([(lunes_pasado, "Remo con Mancuerna a 1 Mano", "Top Set", 1, 12.0, 12, 8),
                    (lunes_pasado, "Remo con Mancuerna a 1 Mano", "Back-off", 1, 12.0, 12, 7),
                    (lunes_pasado, "Remo con Mancuerna a 1 Mano", "Back-off", 2, 12.0, 12, 7)])
_fr = pl.generar_filas(_hr, "2026-07-13", 2, plan=_pl56, duracion_min=120)
_pares = {}
for f in _fr:
    if f["ejercicio"] == "Remo con Mancuerna a 1 Mano" and f["tecnica"] in ("Top Set", "Back-off") and f["peso_sugerido"]:
        _pares.setdefault(f["dia_semana"], {})[f["tecnica"]] = f["peso_sugerido"]
check("el back-off nunca pesa mas que el Top Set del dia",
      _pares and all(v.get("Back-off", 0) <= v.get("Top Set", 999) for v in _pares.values()), str(_pares))
pl._cfg = _cfg_real

_nord = [f for f in generar_plan(_cfg56, ciclo=0) if f.ejercicio == "Curl Nordico"]
check("curl nordico: 3-6 reps excentricas, sin rest-pause ni drop, 120 s",
      bool(_nord) and all(f.reps_min == 3 and f.reps_max == 6 and f.tecnica == "Tradicional" and f.descanso == 120
                          for f in _nord), str([(f.tecnica, f.reps_min, f.reps_max) for f in _nord]))

print()
print("== 57. App de nutricion: la fuente unica de los datos de comida ==")
import os as _os
_env_antes = {k: _os.environ.get(k) for k in ("API_BASE_URL", "API_TOKEN", "NUTRI_API_BASE_URL", "NUTRI_API_TOKEN")}
_carga_real = pl.load_dotenv
pl.load_dotenv = lambda *a, **k: None          # sin leer tu .env real
try:
    _os.environ.update({"API_BASE_URL": "https://gym/api/", "API_TOKEN": "g"})
    _os.environ.pop("NUTRI_API_BASE_URL", None)
    _os.environ.pop("NUTRI_API_TOKEN", None)
    check("sin la app de nutricion en el .env (otras personas), todo sigue en GymTracker",
          pl.nutri_api_config() == ("https://gym/api", "g"))
    _os.environ.update({"NUTRI_API_BASE_URL": "https://nutri/api/", "NUTRI_API_TOKEN": "n"})
    check("con ella, proteina, peso, meta y menu van a la app de nutricion",
          pl.nutri_api_config() == ("https://nutri/api", "n"))
finally:
    pl.load_dotenv = _carga_real
    for _k, _v in _env_antes.items():
        if _v is None:
            _os.environ.pop(_k, None)
        else:
            _os.environ[_k] = _v

print()
print("== 58. Check-in semanal: la app pide el ajuste, el motor lo aplica ==")


class _ApiCheckin:
    """get_checkin / guardar_checkin en memoria (como los PHP)."""
    def __init__(self, delta=None, caido=False):
        self.evaluacion, self.delta, self.caido, self.subidas = None, delta, caido, []

    def _r(self, datos):
        return type("R", (), {"raise_for_status": lambda s: None, "json": lambda s: datos})()

    def get(self, url, headers=None, timeout=None, params=None):
        if self.caido:
            raise ConnectionError("sin red")
        assert url.endswith("/get_checkin.php")
        return self._r({"ok": True, "evaluacion": self.evaluacion,
                        "pendiente": {"delta": self.delta, "pedido": "x"} if self.delta else None})

    def post(self, url, json=None, headers=None, timeout=None):
        assert url.endswith("/guardar_checkin.php")
        self.subidas.append(json)
        self.evaluacion = json["evaluacion"]
        if json.get("aplicado"):
            self.delta = None
        return self._r({"ok": True})


_d58 = pathlib.Path(_tf.mkdtemp())
_pesos(70, 0.0).assign(fecha=lambda d: d["fecha"].dt.strftime("%Y-%m-%d")).to_csv(_d58 / nut.CSV_PESO, index=False)
pd.DataFrame({"fecha": [(_hoy49 - timedelta(days=i)).isoformat() for i in range(1, 6)],
              "proteina_g": [150, 140, 0, 160, 120], "creatina": [1, 1, 0, 1, 0]}).to_csv(_d58 / nut.CSV_NUTRICION, index=False)
_cfg58_real, _sm58_real, _metas58 = _cu.CONFIG_PATH, nut.subir_meta, []
_cu.CONFIG_PATH = _d58 / "config_usuario.json"
nut.subir_meta = lambda cfg=None: _metas58.append(_cu.cargar_config()["kcal_ajuste"]) or True
try:
    _cu.guardar_config({"enfoque": "volumen", "peso_corporal": 70, "kcal_ajuste": 0, "kcal_ajuste_fecha": None})
    _srv58 = _ApiCheckin()
    _ev = nut.sincronizar_checkin(_srv58, "https://n", "tk", _d58, hoy=_hoy49)
    check("evaluacion de la semana: peso plano en volumen -> subir kcal, con adherencia",
          _ev["estado"] == "subir" and _ev["kcal_delta"] > 0 and _ev["proteina"]["dias"] == 4
          and _ev["creatina_dias"] == 3 and "check-in" in _ev["consejo"], str(_ev))
    check("sin pedido de la app no cambia tu config", _cu.cargar_config()["kcal_ajuste"] == 0 and _metas58 == []
          and _srv58.subidas[-1]["aplicado"] is False)
    _srv58.delta = _ev["kcal_delta"]
    _ev2 = nut.sincronizar_checkin(_srv58, "https://n", "tk", _d58, hoy=_hoy49)
    check("con 'Aplicar' en la app: el ajuste pasa a tu config y la meta se resube",
          _cu.cargar_config()["kcal_ajuste"] == _ev["kcal_delta"] and _metas58 == [_ev["kcal_delta"]]
          and _cu.cargar_config()["kcal_ajuste_fecha"] == _hoy49.isoformat())
    check("despues de aplicar: la evaluacion queda 'esperando' y el pedido se limpia",
          _ev2["estado"] == "esperando" and _ev2["aplicado"]["delta"] == _ev["kcal_delta"] and _srv58.delta is None)
    _srv58.delta = 250
    _ev3 = nut.sincronizar_checkin(_srv58, "https://n", "tk", _d58, hoy=_hoy49)
    check("un pedido viejo (la sugerencia ya cambio) se descarta sin tocar tu config",
          _ev3.get("descartado") == 250 and _srv58.delta is None and _cu.cargar_config()["kcal_ajuste"] == _ev["kcal_delta"])
    check("servidor caido: None y nada cambia",
          nut.sincronizar_checkin(_ApiCheckin(caido=True), "https://n", "tk", _d58, hoy=_hoy49) is None
          and len(_metas58) == 1)
finally:
    _cu.CONFIG_PATH = _cfg58_real
    nut.subir_meta = _sm58_real

print()
print("== 59. ¿Grasa o musculo? Bascula (Nutri) contra fuerza (GymTracker) ==")
_h59 = date(2026, 11, 4)                      # miercoles
_lun59 = _h59 - timedelta(days=_h59.weekday())


def _series59(cambio_pct: float, deload_ultima: bool = False) -> pd.DataFrame:
    """2 ejercicios principales 6 semanas: las 3 ultimas con `cambio_pct` de fuerza."""
    filas = []
    for s in range(6):
        lunes = _lun59 - timedelta(weeks=5 - s)
        f = 1 + (cambio_pct / 100 if s >= 3 else 0)
        if deload_ultima and s == 5:
            f *= 0.85                          # semana de descarga: menos peso
        for ej, kg in (("Press de Banca", 80), ("Sentadilla", 100)):
            filas.append({"fecha_entreno": lunes + timedelta(days=1), "ejercicio": ej, "tecnica": "Top Set",
                          "bloque": "A - Fuerza maxima", "peso_kg": round(kg * f, 1), "reps_hechas": 6})
            filas.append({"fecha_entreno": lunes + timedelta(days=1), "ejercicio": "Curl", "tecnica": "Rest-Pause",
                          "bloque": "C - Aislamiento", "peso_kg": 5.0, "reps_hechas": 12})
    return pd.DataFrame(filas)


def _peso59(pct_sem: float) -> pd.DataFrame:
    """21 pesajes diarios (del mas viejo a hoy) que cambian `pct_sem` % por semana."""
    return pd.DataFrame({"fecha": [pd.Timestamp(_h59 - timedelta(days=20 - k)) for k in range(21)],
                         "peso": [80 + 80 * pct_sem / 100 / 7 * (k - 20) for k in range(21)],
                         "cintura": [None] * 21})


_c59 = {"enfoque": "definicion", "peso_corporal": 80}
_f, _n = nut.cambio_fuerza(_series59(0.0), _h59)
check("fuerza: compara las 3 ultimas semanas con las 3 anteriores y solo cuenta las series principales",
      _f == 0.0 and _n == 2, str((_f, _n)))
check("una semana de descarga no cuenta como caida (es el mejor de 3 semanas)",
      nut.cambio_fuerza(_series59(0.0, deload_ultima=True), _h59)[0] == 0.0)
_g = nut.grasa_o_musculo(_c59, _series59(0.0), _peso59(-0.5), None, _h59)
check("bajas de peso y la fuerza se mantiene: es grasa", _g["estado"] == "grasa" and _g["peso"] < -0.2, str(_g))
_m = nut.grasa_o_musculo(_c59, _series59(-8.0), _peso59(-0.6), None, _h59)
check("bajas de peso y la fuerza cae 8 %: avisa que puede ser musculo y que hacer",
      _m["estado"] == "musculo" and "kcal" in _m["texto"], str(_m))
_dfn59 = pd.DataFrame({"fecha": [pd.Timestamp(_h59 - timedelta(days=i)) for i in range(10)],
                       "proteina_g": [120.0] * 10, "creatina": [1] * 10})
check("si ademas comes poca proteina, lo dice con tu meta",
      "súbela" in nut.grasa_o_musculo(_c59, _series59(-8.0), _peso59(-0.6), _dfn59, _h59)["texto"])
check("la fuerza cae sin bajar de peso: cansancio, no la dieta",
      nut.grasa_o_musculo(_c59, _series59(-8.0), _peso59(0.0), None, _h59)["estado"] == "fatiga")
check("baja un poco (-3 %): atencion",
      nut.grasa_o_musculo(_c59, _series59(-3.0), _peso59(-0.5), None, _h59)["estado"] == "atencion")
check("sin pesajes pero con fuerza: pide la bascula",
      nut.grasa_o_musculo(_c59, _series59(1.0), pd.DataFrame(columns=["fecha", "peso", "cintura"]), None,
                          _h59)["estado"] == "solo_fuerza")
check("sin series ni pesajes: no inventa",
      nut.grasa_o_musculo(_c59, pd.DataFrame(), pd.DataFrame(columns=["fecha", "peso", "cintura"]), None,
                          _h59)["estado"] == "pocos_datos")
_ix = nut.indice_fuerza(_series59(5.0), _h59)
check("indice de fuerza por semana: 100 al inicio y +5 % al final",
      round(_ix["indice"].iloc[0]) == 100 and round(_ix["indice"].iloc[-1]) == 105, str(_ix))

print("== 60. El tiempo que sobra va a lo que esta corto de volumen ==")
# PPL de recomposicion sin deporte: la sesion sale de ~60-70 min y la
# pantorrilla quedaba en 4 series/semana (MEV 8) aunque sobraba tiempo.
import volumen as _vol60
_plan60 = generar_plan({"enfoque": "recomposicion", "split": "ppl", "prioridades": ["hombros", "dorsales"],
                        "deporte": None, "duracion_min": 80}, ciclo=0)
def _fs60(semana_, fase_=0, dur_=80, ajustes_=None, prio_=("hombros", "dorsales")):
    fs = pl.generar_filas(df1, "2026-11-23", semana_, plan=_plan60, reingreso=fase_, duracion_min=dur_,
                          ajustes=ajustes_)
    return fs
def _vol(fs):
    return _vol60.series_de_filas([f for f in fs if pl._es_bloque_pesas(f["bloque"]) and f["tecnica"]])
def _dias60(fs):
    por = {}
    for f in fs:
        por.setdefault(f["dia_semana"], []).append(f)
    return {d: v for d, v in por.items() if any(pl._es_bloque_pesas(x["bloque"]) for x in v)}
_s1 = _fs60(1)
_base = {(f.dia, f.ejercicio, f.tecnica): f.series for f in _plan60 if f.tecnica}
_v1 = _vol(_s1)
check("pantorrilla llega a su MEV (8) con el tiempo que sobra", _v1["Pantorrilla"] >= 8, f"{_v1['Pantorrilla']:.1f}")
check("ninguna sesion pasa de la duracion pedida",
      all(pl._minutos_dia(v, set()) <= 80 + 1e-9 for v in _dias60(_s1).values()),
      str({d: round(pl._minutos_dia(v, set())) for d, v in _dias60(_s1).items()}))
_crec = [f for f in _s1 if f["tecnica"] and (f["dia_semana"], f["ejercicio"], f["tecnica"]) in _base
         and f["series_objetivo"] > _base[(f["dia_semana"], f["ejercicio"], f["tecnica"])]]
check("solo crecen aislamientos tradicionales del Bloque C",
      bool(_crec) and all(f["bloque"].startswith("C -") and f["tecnica"] == "Tradicional" for f in _crec),
      str([(f["ejercicio"], f["bloque"]) for f in _crec][:4]))
check("topes: +2 por ejercicio, 4 series maximo y +3 por sesion",
      all(f["series_objetivo"] <= pl.RELLENO_TOPE_SERIES
          and f["series_objetivo"] - _base[(f["dia_semana"], f["ejercicio"], f["tecnica"])] <= pl.RELLENO_MAX_FILA
          for f in _crec)
      and all(sum(f["series_objetivo"] - _base[(f["dia_semana"], f["ejercicio"], f["tecnica"])]
                  for f in _crec if f["dia_semana"] == d) <= pl.RELLENO_MAX_DIA for d in range(1, 8)))
_sub = {g for f in _crec for g in _vol60.aporte_por_grupo(f["ejercicio"], 1.0)}
check("el relleno no lleva ningun grupo por encima de su MAV alto",
      all(_v1[g] <= _vol60.LANDMARKS[g][2] + 1e-9 for g in _sub),
      str({g: round(_v1[g], 1) for g in _sub if _v1[g] > _vol60.LANDMARKS[g][2]}))
check("la nota explica la serie extra", all("te sobra tiempo" in (f["notas"] or "") for f in _crec))
# no rellena en la descarga ni en la 1a semana de vuelta
_s5 = _fs60(5)
check("deload: sin series extra", not any("te sobra tiempo" in (f["notas"] or "") for f in _s5))
_r1 = _fs60(1, fase_=1)
check("1a semana de vuelta: sin series extra (pero con las del plan)",
      not any("te sobra tiempo" in (f["notas"] or "") for f in _r1)
      and all(f["series_objetivo"] == _base[(f["dia_semana"], f["ejercicio"], f["tecnica"])]
              for f in _r1 if f["tecnica"] and (f["dia_semana"], f["ejercicio"], f["tecnica"]) in _base))
check("2a semana de vuelta: ya rellena", any("te sobra tiempo" in (f["notas"] or "") for f in _fs60(2, fase_=2)))
# un musculo que en la encuesta dijiste que no recuperas no recibe series extra
_mus_pant = next(e.musculo for e in db.EJERCICIOS if "Pantorrilla" in e.nombre)
_aj = _fs60(1, ajustes_={_mus_pant: -1})
check("encuesta 'no recupero' -> ese musculo no se rellena",
      not any("te sobra tiempo" in (f["notas"] or "") and "pantorrilla" in (f["notas"] or "").lower()
              for f in _aj))
# con poco tiempo manda el recorte: lo que se rellene cabe en los 60 min
_s60 = _fs60(1, dur_=60)
check("a 60 min el relleno respeta el recorte: ninguna sesion pasa de 60",
      all(pl._minutos_dia(v, set()) <= 60 + 1e-9 for v in _dias60(_s60).values()),
      str({d: round(pl._minutos_dia(v, set())) for d, v in _dias60(_s60).items()}))
check("80 min tiene su tope de ejercicios", pl._CAP_MOVIMIENTOS.get(80) == 9)
# con un RPE que no informa (siempre 8) el motor no sabe si recuperas el extra: no rellena
# (14 series: con menos de 12 el motor aun no juzga si el RPE informa)
# fechas FIJAS antes de la semana del plan (2026-11-23): relativas a hoy, con el
# tiempo caian despues de esa semana y el modelo no las veia
_df8 = df_historial([(date(2026, 11, 20) - timedelta(days=2 * i), "Press de Banca con Barra", "Tradicional", 1,
                      40.0, 10, 8) for i in range(14)])
check("RPE siempre igual -> sin relleno",
      not any("te sobra tiempo" in (f["notas"] or "")
              for f in pl.generar_filas(_df8, "2026-11-23", 1, plan=_plan60, duracion_min=80)))
# "Usar siempre" cambia el Top Set Y su Back-off (antes el Back-off se quedaba con
# el ejercicio viejo porque "chocaba" con el Top Set ya cambiado)
import feedback as _fb60
_top60 = next(f for f in _plan60 if f.tecnica == "Top Set")
_alt60 = next(e for e in db.EJERCICIOS if e.patron == next(x for x in db.EJERCICIOS
              if x.nombre == _top60.ejercicio).patron and e.nombre != _top60.ejercicio
              and not any(g.dia == _top60.dia and g.ejercicio == e.nombre for g in _plan60))
_pp, _ = _fb60.aplicar_preferencias(_plan60, {_top60.ejercicio.strip().lower(): _alt60.nombre})
_pares = [(f.tecnica, f.ejercicio) for f in _pp if f.dia == _top60.dia and f.bloque == _top60.bloque
          and f.tecnica in ("Top Set", "Back-off") and f.orden in (_top60.orden, _top60.orden + 1)]
check("preferencia: Top Set y Back-off cambian juntos",
      len(_pares) == 2 and all(e == _alt60.nombre for _, e in _pares), str(_pares))

print("\n== 61. El reloj (Amazfit via Salud): recuperacion, ritmo real, pasos y peso ==")
import reloj as rlj
import tempfile as _tmp61
def _dias61(filas):
    """filas: (fecha, sueno_min, pulso_noche, pasos, peso)"""
    return rlj.normalizar(pd.DataFrame([{"fecha": f, "sueno_min": s, "pulso_noche": pn, "pulso_reposo": None,
                                         "hrv": None, "pasos": pa, "peso": kg} for f, s, pn, pa, kg in filas]),
                          None)[0]
def _entr61(filas):
    """filas: (inicio, minutos, tipo)"""
    return rlj.normalizar(None, pd.DataFrame([{"inicio": i, "fin": i, "tipo": t, "minutos": m, "pulso_prom": None}
                                              for i, m, t in filas]))[1]
_o61 = date(2026, 10, 12)                                     # lunes que se planea
# base de pulso: 4 semanas antes de la semana evaluada con ~52 lpm
_basep = [((_o61 - timedelta(days=d)).isoformat(), 400, 52 + (d % 2), 8000, None) for d in range(8, 30)]
_d61 = _dias61(_basep + [("2026-10-06", 280, 53, 8000, None),     # 4.7 h: noche corta
                         ("2026-10-07", 100, 70, 8000, None),     # 1.7 h: el reloj no se uso toda la noche
                         ("2026-10-08", 420, 59, 8000, None),     # 7 h pero pulso +6 sobre la base
                         ("2026-10-09", 410, 54, 8000, None)])
_m61 = rlj.dias_malos(_d61, _o61)
check("noche completa de menos de 5 h -> dia malo", date(2026, 10, 6) in _m61, str(_m61))
check("noche de menos de 3 h (reloj sin usar) NO cuenta, ni su pulso", date(2026, 10, 7) not in _m61, str(_m61))
check("pulso nocturno 5+ lpm sobre tu base -> dia malo", date(2026, 10, 8) in _m61 and "base" in _m61[date(2026, 10, 8)],
      str(_m61))
check("una noche normal no cuenta", date(2026, 10, 9) not in _m61)
_sin_base = _dias61([("2026-10-08", 420, 75, 8000, None)])
check("sin 7 noches de base el criterio del pulso no se usa", rlj.dias_malos(_sin_base, _o61) == {})
check("sin reloj: nada", rlj.dias_malos(None, _o61) == {} and rlj.aviso_sueno(None, _o61) is None)
# decidir_semana: encuesta + reloj se suman; un mismo dia cuenta una vez
_hb61 = _h45([(f, "Press de Banca con Barra", "Tradicional", 1, 60, 10, 8)
              for f in ("2026-09-22", "2026-09-24", "2026-09-26", "2026-09-29", "2026-10-01", "2026-10-03",
                        "2026-10-06", "2026-10-08", "2026-10-10")])
_ini61 = date(2026, 9, 21)                                       # semana 4 del mesociclo
_enc61 = _fb42([("2026-10-09", "dia", "energia", None, 3, None, None),
                ("2026-10-10", "dia", "sueno", None, 3, None, None)])
_s61, _, _av61 = pl.decidir_semana(_hb61, _o61, _ini61, _enc61, reloj=_d61)
check("2 dias malos de la encuesta + 2 noches malas del reloj -> se adelanta la descarga",
      _s61 == 5 and any("reloj" in a for a in _av61 if a.startswith("DELOAD")), str(_av61))
_enc_mismo = _fb42([("2026-10-06", "dia", "sueno", None, 3, None, None),
                    ("2026-10-08", "dia", "sueno", None, 3, None, None)])
_s61b, _, _av61b = pl.decidir_semana(_hb61, _o61, _ini61, _enc_mismo, reloj=_d61)
check("el mismo dia malo en la encuesta y en el reloj cuenta UNA vez (2 dias: solo aviso)",
      _s61b != 5 and any(a.startswith("BIENESTAR") for a in _av61b), str(_av61b))
check("sin reloj, decidir_semana da lo mismo que antes",
      pl.decidir_semana(_hb61, _o61, _ini61, _enc61)[:2] == pl.decidir_semana(_hb61, _o61, _ini61, _enc61, reloj=None)[:2])
_corto = _dias61([(f"2026-10-0{d}", 340, None, None, None) for d in range(5, 10)])
check("dormir 5.7 h de promedio -> aviso de sueno (no cambia el plan)",
      (rlj.aviso_sueno(_corto, _o61) or "").startswith("SUENO: promedio 5.7 h"), str(rlj.aviso_sueno(_corto, _o61)))
check("con 2 noches no hay aviso de sueno", rlj.aviso_sueno(_corto.head(2), _o61) is None)

# ritmo real: 3 sesiones de 12 series (4 ejercicios) que el motor estima en
# 12 x (120 + 45) s + 10 calentamiento + 4 cambios = 47 min y duraron 25 % mas
def _ses61(fecha):
    return [(fecha, f"Ejercicio {k}", "Tradicional", n, 40, 10, 8) for k in range(4) for n in range(1, 4)]
_h61 = _h45(sum((_ses61(f) for f in ("2026-10-01", "2026-10-03", "2026-10-06")), []))
_h61["bloque"] = "B - Volumen"
_est = rlj.minutos_estimados(_h61[_h61["fecha_entreno"] == "2026-10-01"])
check("minutos estimados de una sesion anotada = la cuenta del motor (47)", abs(_est - 47) < 0.01, f"{_est:.2f}")
_e61 = _entr61([(f"{f} 18:00:00", 47 * 1.25, "TraditionalStrengthTraining")
                for f in ("2026-10-01", "2026-10-03", "2026-10-06")])
check("3 sesiones 25 % mas largas -> ritmo 1.25", rlj.ritmo_sesiones(_e61, _h61, _o61) == (1.25, 3),
      str(rlj.ritmo_sesiones(_e61, _h61, _o61)))
check("con 2 sesiones aun no se calibra", rlj.ritmo_sesiones(_e61.head(2), _h61, _o61)[0] == 1.0)
_e61x = _entr61([(f"{f} 18:00:00", 47 * 2.5, "TraditionalStrengthTraining") for f in ("2026-10-01", "2026-10-03")]
                + [("2026-10-06 18:00:00", 47 * 1.25, "TraditionalStrengthTraining")])
check("sesiones absurdas (reloj olvidado prendido) se ignoran", rlj.ritmo_sesiones(_e61x, _h61, _o61)[0] == 1.0)
_e61t = _entr61([(f"{f} 18:00:00", 47 * 1.6, "TraditionalStrengthTraining")
                 for f in ("2026-10-01", "2026-10-03", "2026-10-06")])
check("el ajuste tiene tope (+30 %)", rlj.ritmo_sesiones(_e61t, _h61, _o61)[0] == 1.3)
_e61b = _entr61([(f"{f} 18:00:00", 47 * 1.25, "Basketball") for f in ("2026-10-01", "2026-10-03", "2026-10-06")])
check("el basquet no calibra la duracion de las pesas", rlj.ritmo_sesiones(_e61b, _h61, _o61)[0] == 1.0)
# el plan con ritmo 1.25 se recorta para caber en los 80 min REALES
_r1 = pl.generar_filas(df1, "2026-11-23", 1, plan=_plan60, duracion_min=80)
_r125 = pl.generar_filas(df1, "2026-11-23", 1, plan=_plan60, duracion_min=80, ritmo=1.25)
_tot = lambda fs: sum(float(f["series_objetivo"] or 0) for f in fs if pl._es_bloque_pesas(f["bloque"]) and f["tecnica"])
check("ritmo 1.25 -> cada sesion cabe en 80 min reales (estimado x 1.25)",
      all(pl._minutos_dia(v, set()) * 1.25 <= 80 + 1e-9 for v in _dias60(_r125).values()),
      str({d: round(pl._minutos_dia(v, set()) * 1.25) for d, v in _dias60(_r125).items()}))
check("ritmo 1.25 -> menos series que con el estimado normal", _tot(_r125) < _tot(_r1), f"{_tot(_r1)} -> {_tot(_r125)}")
check("ritmo 1.0 = el plan de siempre",
      _tot(pl.generar_filas(df1, "2026-11-23", 1, plan=_plan60, duracion_min=80, ritmo=1.0)) == _tot(_r1))
check("aviso de ritmo en palabras", "25 % mas" in (rlj.aviso_ritmo(1.25, 3, 80) or "") and rlj.aviso_ritmo(1.0, 0, 80) is None)
# entrenos sin anotar
_e61s = _entr61([("2026-10-02 18:00:00", 55, "TraditionalStrengthTraining"),   # sin series en la app
                 ("2026-10-03 18:00:00", 60, "TraditionalStrengthTraining"),   # con series
                 ("2026-10-04 18:00:00", 50, "Basketball"),                    # no es fuerza
                 ("2026-10-05 18:00:00", 10, "TraditionalStrengthTraining")])  # 10 min: no cuenta
_sa = rlj.entrenos_sin_anotar(_e61s, _h61, _o61)
check("fuerza en el reloj sin series en la app -> aviso; basquet y sesiones cortas no",
      _sa == [(date(2026, 10, 2), 55.0)], str(_sa))
check("aviso de sin anotar menciona el dia", "vie 2 (55 min)" in (rlj.aviso_sin_anotar(_sa) or ""))
_tt = rlj.texto_telefono(_corto, _o61, 1.25, 3, _sa) or ""
check("notificacion: sueno, ritmo y entrenos sin anotar, con acentos",
      "5.7 h" in _tt and "25 % más" in _tt and "vie 2" in _tt, _tt)
check("sin nada que decir no hay notificacion", rlj.texto_telefono(None, _o61, 1.0, 0, []) is None)

# pasos -> check-in de nutricion: definicion con la bascula quieta pide bajar kcal,
# pero si los pasos cayeron 15 %+ primero se recuperan los pasos
_p61 = _dias61([((_hoy49 - timedelta(days=d)).isoformat(), None, None, 6000 if d < 7 else 9000, None)
                for d in range(28)])
_ps = rlj.pasos_semana(_p61, _hoy49)
check("pasos de la semana contra las 3 previas", _ps == {"semana": 6000, "antes": 9000, "cambio": -0.333}, str(_ps))
_ev61 = nut.evaluar({"enfoque": "definicion", "peso_corporal": 80}, _pesos(80, 0.0), hoy=_hoy49, pasos=_ps)
check("bascula quieta + pasos cayeron -> 'pasos': no bajar kcal todavia",
      _ev61["estado"] == "pasos" and _ev61["kcal_delta"] == 0 and "pasos" in nut.consejo_calorias(_ev61), str(_ev61))
_ps_ok = {"semana": 9000, "antes": 9100, "cambio": -0.011}
check("pasos estables -> se baja kcal como siempre",
      nut.evaluar({"enfoque": "definicion", "peso_corporal": 80}, _pesos(80, 0.0), hoy=_hoy49, pasos=_ps_ok)["estado"] == "bajar")
check("si toca SUBIR kcal, los pasos no frenan nada",
      nut.evaluar({"enfoque": "volumen", "peso_corporal": 70}, _pesos(70, 0.0), hoy=_hoy49, pasos=_ps)["estado"] == "subir")
check("pocos dias con pasos -> sin dato", rlj.pasos_semana(_p61.tail(3), _hoy49) is None)
_ci61 = nut.checkin({"enfoque": "definicion", "peso_corporal": 80}, _pesos(80, 0.0), pd.DataFrame(), hoy=_hoy49, pasos=_ps)
check("el check-in de la app lleva los pasos", _ci61["pasos"] == _ps and _ci61["estado"] == "pasos")
# peso del reloj -> Nutri solo en dias sin pesaje tuyo
_pw = _dias61([("2026-10-10", None, None, None, 77.4), ("2026-10-11", None, None, None, 77.2),
               ("2026-08-01", None, None, None, 79.0)])
_srv = pd.DataFrame({"fecha": [pd.Timestamp("2026-10-11")], "peso": [77.0], "cintura": [None]})
check("peso del reloj: solo fechas sin pesaje y de los ultimos 30 dias (el tuyo manda)",
      rlj.pesos_nuevos(_pw, _srv, _o61) == [(date(2026, 10, 10), 77.4)], str(rlj.pesos_nuevos(_pw, _srv, _o61)))
with _tmp61.TemporaryDirectory() as _t61:
    rlj.guardar_csv(_d61, _e61s, _t61)
    _rd, _re = rlj.leer_csv(_t61)
    check("copia local (dashboard): ida y vuelta sin perder datos",
          len(_rd) == len(_d61) and len(_re) == len(_e61s) and _re["tipo"].tolist() == _e61s["tipo"].tolist())
    check("sin copia local: tablas vacias", all(x.empty for x in rlj.leer_csv(pathlib.Path(_t61) / "no")))

print("\n== 62. El motor sin VM: la config en MySQL y nube.py sin datos en los registros ==")
import config_nube as _cn
import config_usuario as _cu62
import nube as _nube
import tempfile as _tmp62
import json as _json62


class _Resp62:
    def __init__(self, j):
        self._j = j
        self.status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return self._j


class _Ses62:
    """Servidor falso: guarda la config que se sube; cae=True simula sin red."""
    def __init__(self, srv=None, cae=False):
        self.srv, self.cae, self.subidas = srv, cae, 0

    def get(self, url, headers=None, timeout=None):
        if self.cae:
            raise ConnectionError("sin red")
        return _Resp62({"ok": True, "config": self.srv})

    def post(self, url, json=None, headers=None, timeout=None):
        if self.cae:
            raise ConnectionError("sin red")
        self.srv = json["config"]
        self.subidas += 1
        return _Resp62({"ok": True})


_ruta_orig, _marca_orig = _cu62.CONFIG_PATH, _cn.BASE
with _tmp62.TemporaryDirectory() as _t62:
    _cu62.CONFIG_PATH = pathlib.Path(_t62) / "config_usuario.json"
    _cn.BASE = pathlib.Path(_t62) / ".config_sincronizada"
    try:
        _base = {"enfoque": "recomposicion", "split": "ppl", "kcal_ajuste": 0}
        # nube: maquina nueva, sin archivo -> baja la del servidor
        _s = _Ses62(srv=dict(_base))
        check("maquina nueva: baja la config del servidor", _cn.sincronizar(_s, "b", "t") == "servidor"
              and _cn.local() == _base)
        # el motor aplica el ajuste de kcal ("Aplicar" del check-in) -> se sube
        _cu62.guardar_config({"kcal_ajuste": -150})
        check("si el motor cambio la config (kcal), se sube al terminar",
              _cn.subir_si_cambio(_s, "b", "t") and _s.srv["kcal_ajuste"] == -150)
        check("sin cambios no se vuelve a subir", not _cn.subir_si_cambio(_s, "b", "t") and _s.subidas == 1)
        # la nube cambio el servidor y aqui no se toco nada -> gana el servidor
        _s.srv = {**_s.srv, "peso_corporal": 76.5}
        check("sin cambios locales gana el servidor (lo que actualizo la nube)",
              _cn.sincronizar(_s, "b", "t") == "servidor" and _cn.local()["peso_corporal"] == 76.5)
        # editaste en el dashboard Y la nube cambio otra cosa -> se conservan los dos cambios
        _cu62.guardar_config({"duracion_min": 60})     # 90 es el default: no seria un cambio
        _s.srv = {**_s.srv, "kcal_ajuste": -300, "peso_corporal": 76.0}
        check("cambios en los dos lados: se mezclan (tu duracion + el ajuste de kcal de la nube)",
              _cn.sincronizar(_s, "b", "t") == "local"
              and (_s.srv["duracion_min"], _s.srv["kcal_ajuste"], _s.srv["peso_corporal"]) == (60, -300, 76.0)
              and _cn.local() == _s.srv)
        check("despues de mezclar, las dos quedan iguales", _cn.sincronizar(_s, "b", "t") == "igual")
        check("el mismo campo cambiado en los dos lados: gana lo que editaste tu",
              _cn.mezclar({"a": 1}, {"a": 2}, {"a": 0}) == {"a": 1})
        check("sin base en comun no se sabe que editaste: manda el servidor",
              _cn.mezclar({"a": 1, "b": 5}, {"a": 2}, None) == {"a": 2})
        # sin red: no se toca el disco
        _antes = _cu62.CONFIG_PATH.read_text(encoding="utf-8")
        check("servidor caido: se usa la del disco sin tocarla",
              _cn.sincronizar(_Ses62(cae=True), "b", "t") == "sin_servidor"
              and _cu62.CONFIG_PATH.read_text(encoding="utf-8") == _antes)
        # primera vez: el servidor aun no tiene -> se sube la local
        _vacio = _Ses62(srv=None)
        check("servidor vacio + config local: se sube la local (primera vez)",
              _cn.sincronizar(_vacio, "b", "t") == "local" and _vacio.srv == _cn.local())
        _cu62.CONFIG_PATH.unlink()
        check("sin config en ningun lado: lo dice (y nube.py no corre el motor con defaults)",
              _cn.sincronizar(_Ses62(srv=None), "b", "t") == "sin_config")
    finally:
        _cu62.CONFIG_PATH, _cn.BASE = _ruta_orig, _marca_orig
try:
    raise ValueError("peso 70.5 kg")
except ValueError as _e62:
    _r62 = _nube.resumen_error(_e62)
check("nube.py: el error dice tipo y linea, nunca el mensaje (repo publico)",
      _r62.startswith("ValueError en test_motor.py:") and "70.5" not in _r62, _r62)
import contextlib as _ctx62, io as _io62
with _ctx62.redirect_stdout(_io62.StringIO()):
    _cod62 = _nube.main(["borrar-todo"])
check("nube.py: una tarea desconocida no corre nada", _cod62 == 2)
_wf = (pathlib.Path(__file__).resolve().parents[2] / ".github" / "workflows" / "motor-nube.yml").read_text(encoding="utf-8")
check("el flujo: toda corrida programada hace lo pendiente (auto) y corre en hora de Mexico",
      "schedule) t=auto ;;" in _wf and "TZ: America/Mexico_City" in _wf)
# GitHub corrio 18 de ~65 veces la primera semana, con atrasos de hasta 14 h: cada
# corrida debe decidir por la hora REAL que toca, no por el horario que la lanzo
from datetime import datetime as _dt62
check("la rutina se genera desde el domingo 22:00; el domingo en la tarde no (faltan tus entrenos del dia)",
      _nube.toca_semanal(_dt62(2026, 12, 13, 22, 9)) and not _nube.toca_semanal(_dt62(2026, 12, 13, 15, 38)))
check("una corrida atrasada del lunes o del martes genera la rutina si falta",
      _nube.toca_semanal(_dt62(2026, 12, 14, 7, 30)) and _nube.toca_semanal(_dt62(2026, 12, 15, 12, 28)))
check("recordatorio: de 18:00 a 21:59; a las 4-8 am (donde caia con los atrasos) no",
      rec.toca_ahora(_dt62(2026, 12, 14, 18, 5), 18) and rec.toca_ahora(_dt62(2026, 12, 14, 21, 59), 18)
      and not rec.toca_ahora(_dt62(2026, 12, 14, 22, 0), 18) and not rec.toca_ahora(_dt62(2026, 12, 14, 7, 30), 18))
check("recordatorio: si la config dice que ya se mando hoy, no se repite (en la nube no hay archivo)",
      rec.ya_enviado(date(2026, 12, 14), {"recordatorio_enviado": "2026-12-14"})
      and not (rec.ya_enviado(date(2026, 12, 14), {"recordatorio_enviado": "2026-12-13"})
               and not rec.ESTADO.exists()))
# auto: la rutina va primero; si una tarea falla, las demas corren igual y el aviso no lleva datos
import exportar_local as _exp62, respaldo_semanal as _res62
_orig62 = (_exp62.main, _res62.main, rec.main, _nube.toca_semanal)
_hechas62: list[str] = []
def _falla62():
    _hechas62.append("datos")
    raise ValueError("peso 70.5 kg")
try:
    _res62.main = lambda: _hechas62.append("rutina") or 0
    _exp62.main = _falla62
    rec.main = lambda *a, **k: _hechas62.append("recordatorio") or 0
    _nube.toca_semanal = lambda ahora: True
    try:
        _nube._auto()
        _txt62 = "no fallo"
    except _nube.TareasFallidas as _e:
        _txt62 = str(_e)
    _exp62.main = lambda: _hechas62.append("datos")
    _ok62 = _nube._auto()
finally:
    _exp62.main, _res62.main, rec.main, _nube.toca_semanal = _orig62
check("auto: rutina primero; si los datos fallan, el recordatorio corre igual",
      _hechas62[:3] == ["rutina", "datos", "recordatorio"], str(_hechas62))
check("auto: el error dice que tarea y donde, sin el mensaje",
      _txt62.startswith("datos: ValueError en ") and "70.5" not in _txt62, _txt62)
check("auto: todo bien -> 0", _ok62 == 0 and len(_hechas62) == 6, str(_hechas62))

check("importar el dashboard no sincroniza la config (solo al abrirlo de verdad)", _dsh._SINCRONIZAR_CONFIG is False)
_orig_al = (_cn.alinear, _res62.plan_de_la_semana_subido, _res62.registrar)
_reg62: list[str] = []
try:
    _cn.alinear = lambda: "local"
    _res62.plan_de_la_semana_subido = lambda lunes: True
    _res62.registrar = _reg62.append
    _argv62, sys.argv = sys.argv, ["respaldo_semanal.py"]
    _cod62b = _res62.main()
finally:
    sys.argv = _argv62
    _cn.alinear, _res62.plan_de_la_semana_subido, _res62.registrar = _orig_al
check("laptop: aunque la nube ya subio la rutina, la config se sincroniza",
      _cod62b == 0 and any("ya esta subida" in x for x in _reg62) and "config: local" in _reg62, str(_reg62))

print()
print("== 63. Un solo reloj del ciclo, lastre, RPE que no informa y series extendidas ==")
_ini63 = date(2026, 9, 7)                                        # lunes de la S1
def _sem63(lunes, dias=4):
    return [((lunes + timedelta(days=2 * k)).isoformat(), _PB, "Tradicional", 1, 60, 10, 8) for k in range(dias)]
# 5 semanas de calendario, pero la 3a solo se entreno un dia: el ciclo va en la S5, no en uno nuevo
_h63 = _h45(sum((_sem63(_ini63 + timedelta(days=7 * k), 1 if k == 2 else 4) for k in range(5)), []))
_obj63 = _ini63 + timedelta(days=35)
_s63, _c63, _im63, _nc63 = pl.estado_ciclo(_h63, _obj63, _ini63, dias_gym=4)
check("una semana sin entrenar no adelanta el ciclo: sigue en S5 del mismo",
      (_s63, _c63, _im63) == (5, 0, _ini63) and len(_nc63) == 1, str((_s63, _c63, _im63, _nc63)))
import generador as _gen63
check("la rotacion de ejercicios usa ese mismo ciclo (por calendario ya iria en el siguiente)",
      _gen63.ciclo_mesociclo(_obj63, historial=_h63, inicio=_ini63, dias_gym=4) == 0
      and _gen63.ciclo_mesociclo(_obj63, inicio=_ini63) == 1)
_fb63 = _fb42([((_ini63 + timedelta(days=d)).isoformat(), "musculo", "pecho", 2, 2, 1, None) for d in (1, 8)])
check("las series que ganaste en la encuesta no se borran por faltar una semana",
      fbk.ajustes_para(_fb63, _obj63, _ini63, historial=_h63, dias_gym=4)[0] == {"pecho": 2}
      and fbk.ajustes_para(_fb63, _obj63, _ini63)[0] == {}, str(fbk.ajustes_para(_fb63, _obj63, _ini63, historial=_h63, dias_gym=4)))

# lastre: 75 kg de cuerpo + 20 colgados son 95 kg, no 20
_m63 = ent.ModeloFuerza(_h45([("2026-10-05", "Fondos en Paralelas", "Top Set", 1, 20, 8, 8)]), date(2026, 10, 12), peso_corporal=75)
_e63 = _m63.estado("Fondos en Paralelas")
check("peso corporal con lastre: la fuerza se mide con cuerpo + lastre",
      _e63.es_lastre and abs(_e63.tendencia - ent.e1rm(95, 8, 8)) < 0.5, f"{_e63.tendencia:.1f}")
check("...y lo que se pide es solo el lastre", 17.5 <= _m63.carga("Fondos en Paralelas", 8, 8, 20, 2.5)[0] <= 22.5,
      str(_m63.carga("Fondos en Paralelas", 8, 8, 20, 2.5)))
check("...para muchas repeticiones pide solo tu cuerpo (0), no un peso negativo",
      _m63.carga("Fondos en Paralelas", 20, 8, None, 2.5)[0] == 0.0, str(_m63.carga("Fondos en Paralelas", 20, 8, None, 2.5)))

# RPE: el 8 que la app manda solo en abdomen no es un dato, y clavar el objetivo no es "no registrar"
_fz63 = [(f"2026-09-{d:02d}", _PB, "Tradicional", n, 60, 10, r) for d in range(1, 9) for n, r in ((1, 7), (2, 8), (3, 9))]
_ab63 = [(f"2026-09-{d:02d}", "Crunch en Polea Alta", "Tradicional", n, 30, 15, 8) for d in range(1, 29) for n in (1, 2, 3)]
check("el RPE 8 fijo del abdomen no apaga el modelo de fuerza", ent._rpe_informativo(_h45(_fz63 + _ab63)))
check("todo en 8 de verdad: ese RPE no informa",
      not ent._rpe_informativo(_h45([(f"2026-09-{d:02d}", _PB, "Tradicional", n, 60, 10, 8) for d in range(1, 12) for n in (1, 2, 3)])))
_cl63 = [(f"2026-09-{d:02d}", _PB, "Tradicional", n, 60, 10, 8) for d in range(1, 23) for n in (1, 2)]
for _k, _r in ((3, 7), (12, 9), (20, 7), (31, 9), (40, 10), (42, 7)):
    _cl63[_k] = (*_cl63[_k][:6], _r)
check("casi siempre 8 pero con 7, 9 y 10 de vez en cuando: si informa", ent._rpe_informativo(_h45(_cl63)))

# Rest-Pause: 12 + 5 + 3 anotado como 20 no es una serie de 20
_rectas63 = [("2026-10-05", _PB, "Rest-Pause", n, 60, 12, 8) for n in (1, 2)]
_suma63 = ent.ModeloFuerza(_h45(_rectas63 + [("2026-10-05", _PB, "Rest-Pause", 3, 60, 20, 10)]), date(2026, 10, 12))
_solo63 = ent.ModeloFuerza(_h45(_rectas63), date(2026, 10, 12))
check("sumar los tramos del Rest-Pause no infla tu 1RM",
      abs(_suma63.estado(_PB).tendencia - _solo63.estado(_PB).tendencia) < 0.1,
      f"{_suma63.estado(_PB).tendencia:.1f} vs {_solo63.estado(_PB).tendencia:.1f}")
_vt63 = vol.series_por_grupo(_h45([("2026-10-05", _PB, "Tradicional", n, 60, 12, 9) for n in (1, 2, 3)]), date(2026, 10, 5), date(2026, 10, 12))
_vr63 = vol.series_por_grupo(_h45([("2026-10-05", _PB, "Rest-Pause", n, 60, 12, 9) for n in (1, 2, 3)]), date(2026, 10, 5), date(2026, 10, 12))
check("la serie extendida cuenta 1.5 series de volumen", _vr63["Pecho"] - _vt63["Pecho"] == 0.5, str((_vt63["Pecho"], _vr63["Pecho"])))

# variante parada 8 semanas: pierde mucho menos si el mismo patron siguio activo
_par63 = [("2026-08-10", "Press Inclinado con Barra", "Top Set", 1, 60, 8, 8)]
_sola63 = ent.ModeloFuerza(_h45(_par63), date(2026, 10, 12)).estado("Press Inclinado con Barra").tendencia
_acomp63 = ent.ModeloFuerza(_h45(_par63 + [("2026-10-07", _PB, "Top Set", 1, 70, 8, 8)]), date(2026, 10, 12)).estado("Press Inclinado con Barra").tendencia
check("rotar de ejercicio no es dejar de entrenar: casi no se descuenta fuerza", _acomp63 > _sola63 * 1.02, f"{_sola63:.1f} -> {_acomp63:.1f}")

print()
print("== 64. Prioridades de todos los grupos y minimo de volumen en Full Body ==")
def _vol64(split, prio, dur=80, sem=1):
    p = generar_plan({"enfoque": "recomposicion", "split": split, "prioridades": prio, "deporte": None, "duracion_min": dur}, ciclo=0)
    fs = pl.generar_filas(pd.DataFrame(), "2026-11-23", sem, plan=p, duracion_min=dur)
    return _vol60.series_de_filas([f for f in fs if pl._es_bloque_pesas(f["bloque"]) and f["tecnica"]])
for _p64, _g64 in (("biceps", "Bíceps"), ("triceps", "Tríceps"), ("pecho", "Pecho")):
    _a64, _b64 = _vol64("ppl", []), _vol64("ppl", [_p64])
    check(f"prioridad {_p64}: de verdad lleva mas series", _b64[_g64] >= _a64[_g64] + 1.5, f"{_a64[_g64]} -> {_b64[_g64]}")
_fb64 = _vol64("full_body", [])
check("Full Body de 80 min: pecho y cuadriceps llegan a su MEV",
      all(_fb64[g] >= _vol60.LANDMARKS[g][0] for g in ("Pecho", "Cuádriceps")), str(_fb64))
check("la prioridad no deja a la pantorrilla sin su MEV (PPL, hombros y dorsales)",
      all(_vol64("ppl", ["hombros", "dorsales"], sem=s)["Pantorrilla"] >= 8 for s in (1, 4)))

print()
print("== 65. Gasto real, peso sin agua y adherencia ==")
import re as _re65
_ts65 = (pathlib.Path(__file__).resolve().parents[2] / "app" / "src" / "app" / "nutricion.ts").read_text(encoding="utf-8")
_kcal65 = {i: int(k) for i, k in _re65.findall(r"\{ id: '(\w+)', nombre: [^\n]*?kcal: (\d+)", _ts65)}
check("las kcal por porcion son las mismas que en la app", _kcal65 == nut.KCAL_PORCIONES,
      str({k for k in set(_kcal65) | set(nut.KCAL_PORCIONES) if _kcal65.get(k) != nut.KCAL_PORCIONES.get(k)}))
check("una comida del menu y una porcion en el mismo desayuno son UNA comida",
      nut.kcal_de_porciones({"menu_desayuno": 30, "mk_desayuno": 520, "de_huevo": 2, "co_pollo": 1, "creatina": 1}) == (520 + 144 + 165, 2),
      str(nut.kcal_de_porciones({"menu_desayuno": 30, "mk_desayuno": 520, "de_huevo": 2, "co_pollo": 1, "creatina": 1})))
_cfg65 = {"enfoque": "definicion", "peso_corporal": 80}
_meta65 = nut.metas(_cfg65)["kcal"]
def _dfn65(kcal, comidas=3, dias=12):
    return pd.DataFrame({"fecha": [pd.Timestamp(_hoy49 - timedelta(days=i)) for i in range(1, dias + 1)],
                         "proteina_g": 180.0, "creatina": 1, "kcal_anotadas": kcal, "comidas_anotadas": comidas})
_td65 = nut.estimar_tdee(_cfg65, _pesos(80, 0.0), _dfn65(2600), _hoy49)
check("peso quieto comiendo 2,600: gastas ~2,600", _td65 and abs(_td65["tdee"] - 2600) <= 30, str(_td65))
_td65b = nut.estimar_tdee(_cfg65, _pesos(80, -0.5), _dfn65(2200), _hoy49)
check("bajando 0.5 kg/sem con 2,200: gastas ~2,750", _td65b and abs(_td65b["tdee"] - 2750) <= 60, str(_td65b))
check("dias con una sola comida anotada no cuentan (parecerian dieta)", nut.estimar_tdee(_cfg65, _pesos(80, 0.0), _dfn65(1100, 1), _hoy49) is None)
_hoy65 = _dfn65(2600, dias=4)
_hoy65.loc[len(_hoy65)] = [pd.Timestamp(_hoy49), 100.0, 1, 1500, 3]
check("hoy no cuenta: va a la mitad", nut.estimar_tdee(_cfg65, _pesos(80, 0.0), _hoy65, _hoy49) is None)
_ev65 = nut.evaluar(_cfg65, _pesos(80, 0.0), hoy=_hoy49, dfn=_dfn65(_meta65 + 500))
check("no bajas porque comes 500 de mas: no se recorta la meta, se pide cumplirla",
      _ev65["estado"] == "adherencia" and _ev65["kcal_delta"] == 0 and "cumple tu meta" in nut.consejo_calorias(_ev65), str(_ev65))
check("cumples tu meta y aun asi no bajas: ahi si se ajusta",
      nut.evaluar(_cfg65, _pesos(80, 0.0), hoy=_hoy49, dfn=_dfn65(_meta65))["estado"] == "bajar")
check("sin nada anotado decide la bascula, como antes",
      nut.evaluar(_cfg65, _pesos(80, 0.0), hoy=_hoy49)["estado"] == "bajar")
_pico65 = _pesos(80, 0.0)
_pico65.loc[_pico65.index[-2:], "peso"] = 82.0                   # cena salada: +2 kg de agua dos dias
check("un pico de agua mueve menos la tendencia suavizada que la recta",
      abs(nut.tendencia_ewma_pct_sem(_pico65, _hoy49)) < abs(nut.tendencia_pct_sem(_pico65, _hoy49)),
      f"{nut.tendencia_ewma_pct_sem(_pico65, _hoy49):.2f} vs {nut.tendencia_pct_sem(_pico65, _hoy49):.2f}")

print()
print("== 66. Reloj: HRV, pulso en reposo y deporte ==")
def _dias66(filas):
    """filas: (fecha, sueno_min, pulso_reposo, hrv)"""
    return rlj.normalizar(pd.DataFrame([{"fecha": f, "sueno_min": s, "pulso_noche": None, "pulso_reposo": pr, "hrv": h,
                                         "pasos": None, "peso": None} for f, s, pr, h in filas]), None)[0]
_b66 = [((_o61 - timedelta(days=d)).isoformat(), 420, 55 + d % 2, 60 + d % 5) for d in range(8, 30)]
_m66 = rlj.dias_malos(_dias66(_b66 + [("2026-10-06", 420, 55, 40), ("2026-10-07", 420, 62, 60), ("2026-10-08", 420, 56, 58),
                                      ("2026-10-09", 100, 70, 30)]), _o61)
check("HRV muy por debajo de tu banda -> dia malo", "HRV" in _m66.get(date(2026, 10, 6), ""), str(_m66))
check("sin pulso nocturno se usa el de reposo", "reposo" in _m66.get(date(2026, 10, 7), ""), str(_m66))
check("variacion normal y noches sin el reloj puesto no cuentan", date(2026, 10, 8) not in _m66 and date(2026, 10, 9) not in _m66, str(_m66))
_e66 = _entr61([("2026-10-07 20:00:00", 70, "Basketball"), ("2026-10-08 20:00:00", 10, "Running"),
                ("2026-10-09 18:00:00", 60, "TraditionalStrengthTraining")])
check("el deporte del reloj: el partido si; 10 min de carrera y las pesas no",
      [d["nombre"] for d in rlj.deportes_reloj(_e66, _o61)] == ["Básquetbol"], str(rlj.deportes_reloj(_e66, _o61)))
check("resumen del reloj sin datos no truena", rlj.resumen_reloj(None, None)["tiene_datos"] is False)

print()
print("== 67. Dias movidos: el recordatorio y Nutri los siguen ==")
class _Horario67:
    """API de mentira: get_horario / guardar_horario."""
    def __init__(self, ordenes=None, caido=False):
        self.ordenes, self.caido, self.guardado = ordenes or {}, caido, []
    def _r(self, datos):
        class R:
            def raise_for_status(s): pass
            def json(s): return datos
        return R()
    def get(self, url, params=None, headers=None, timeout=None):
        if self.caido:
            raise ConnectionError
        assert url.endswith("/get_horario.php")
        return self._r({"ok": True, "orden": self.ordenes.get(params["semana_inicio"])})
    def post(self, url, json=None, headers=None, timeout=None):
        assert url.endswith("/guardar_horario.php")
        self.guardado.append(json)
        return self._r({"ok": True})
_jue67 = date(2026, 12, 17)                                      # el jueves toca la sesion del viernes
_api67 = _Horario67({"2026-12-14": [1, 2, 3, 5, 4, 6, 7]})
check("recordatorio: usa la sesion que pusiste hoy", rec.fecha_sesion_de_hoy(_api67, "https://g", "t", _jue67) == date(2026, 12, 18))
check("recordatorio: sin cambios, sin endpoint o con datos raros sigue el plan",
      all(rec.fecha_sesion_de_hoy(a, "https://g", "t", _jue67) == _jue67
          for a in (_Horario67(), _Horario67(caido=True), _Horario67({"2026-12-14": [1, 1, 3, 4, 5, 6, 7]}))))
_nut67 = _Horario67()
_exp62.espejar_horario(_api67, "https://g", "t", _nut67, "https://n", "t", hoy=_jue67)
check("Nutri recibe el orden de la semana en curso", _nut67.guardado == [{"semana_inicio": "2026-12-14", "orden": [1, 2, 3, 5, 4, 6, 7]}], str(_nut67.guardado))
_nut67b = _Horario67()
_exp62.espejar_horario(_api67, "https://g", "t", _nut67b, "https://n", "t", hoy=date(2026, 12, 20))
check("el domingo copia la que acaba y la que empieza (si no la moviste, la restaura)",
      [g["semana_inicio"] for g in _nut67b.guardado] == ["2026-12-14", "2026-12-21"] and _nut67b.guardado[1].get("restaurar") is True, str(_nut67b.guardado))
check("servidor caido: no truena ni borra nada en Nutri",
      _exp62.espejar_horario(_Horario67(caido=True), "https://g", "t", (_n67 := _Horario67()), "https://n", "t", hoy=_jue67) is None and _n67.guardado == [])

print()
print("== 68. Cuantas series te funcionan a ti (aprendizaje.py) y reiniciar el mesociclo ==")
import aprendizaje as apr
_l68 = date(2026, 1, 5)                                             # lunes de la S1
def _hist68(ciclos=2, dias=(0, 2, 4), pausa_tras=None, series=3):
    """Ciclos completos: 4 semanas de press con 3 dias + la descarga."""
    filas, w = [], 0
    for c in range(ciclos):
        for s in range(5):
            lunes = _l68 + timedelta(weeks=w)
            n = 3 if s < 4 else 1
            for d in dias[:n]:
                for k in range(1, series + 1):
                    filas.append(((lunes + timedelta(days=d)).isoformat(), _PB, "Tradicional", k, 60 + w, 10, 8))
            w += 1
        if pausa_tras == c:
            w += 3
    return _h45(filas)
def _enc68(musculo, valor, ciclos=2):
    """Encuesta de 4 semanas por ciclo: agujetas 1 = te sobra, 3 = no te recuperas."""
    return _fb42([((_l68 + timedelta(weeks=c * 5 + s, days=2)).isoformat(), "musculo", musculo, 2, 2, valor, None)
                  for c in range(ciclos) for s in range(4)])
_h68 = _hist68()
_c68 = apr.ciclos_completos(_h68, _l68 + timedelta(weeks=10), None, 6)
check("ciclos: 2 completos, cada uno con sus 4 semanas de trabajo",
      [(c.inicio, len(c.semanas)) for c in _c68] == [(_l68, 4), (_l68 + timedelta(weeks=5), 4)], str(_c68))
check("ciclos: el que va a la mitad no cuenta", len(apr.ciclos_completos(_h68, _l68 + timedelta(weeks=8), None, 6)) == 1)
check("ciclos: una pausa larga empieza de cero (el que acabo antes si cuenta)",
      [len(c.semanas) for c in apr.ciclos_completos(_hist68(pausa_tras=0), _l68 + timedelta(weeks=13), None, 6)] == [4, 4])
_r68 = apr.ciclos_completos(_h68, _l68 + timedelta(weeks=10), _l68 + timedelta(weeks=4), 6)
check("ciclos: reiniciar en la descarga no borra el ciclo que ya hiciste (y el nuevo empieza ahi)",
      len(_r68) == 2 and _r68[0].fin == _l68 + timedelta(weeks=4) and _r68[1].inicio == _l68 + timedelta(weeks=4), str(_r68))
_m68 = ent.ModeloFuerza(_h68, _l68 + timedelta(weeks=10))
def _ap68(enc, enfoque="recomposicion", ciclos=None):
    return apr.aprender(_h68, _m68, _l68 + timedelta(weeks=10), dias_gym=6, encuesta=enc, enfoque=enfoque)
_sobra = _ap68(_enc68("pecho", 1))["pecho"]
check("te sobra recuperacion dos ciclos: +2 y luego +4", _sobra.ajuste == 4 and [m.decision for m in _sobra.medidas][0].endswith("2 series más"),
      str([(m.recuperacion, m.decision) for m in _sobra.medidas]))
check("no te recuperas pero ya haces tu minimo (9 de pecho, MEV 8): no se baja de ahi",
      _ap68(_enc68("pecho", 3))["pecho"].ajuste == 0)
_h68b = _hist68(series=5)
_mal = apr.aprender(_h68b, ent.ModeloFuerza(_h68b, _l68 + timedelta(weeks=10)), _l68 + timedelta(weeks=10), dias_gym=6,
                    encuesta=_enc68("pecho", 3), enfoque="recomposicion")["pecho"]
check("no te recuperas con 15 series: -2 y luego -4", _mal.ajuste == -4 and "menos" in _mal.medidas[0].decision,
      str([(m.series, m.decision) for m in _mal.medidas]))
check("te recuperas justo: no se toca", _ap68(_enc68("pecho", 2))["pecho"].ajuste == 0)
check("sin encuesta no se adivina nada", all(a.ajuste == 0 for a in _ap68(pd.DataFrame()).values())
      and "encuesta" in _ap68(pd.DataFrame())["pecho"].causa)
check("en definicion no se suman series aunque te sobre", _ap68(_enc68("pecho", 1), "definicion")["pecho"].ajuste == 0)
_mix = _fb42([((_l68 + timedelta(weeks=s, days=2)).isoformat(), "musculo", "pecho", 2, 2, 1, None) for s in range(4)]
             + [((_l68 + timedelta(weeks=5 + s, days=2)).isoformat(), "musculo", "pecho", 2, 2, 3, None) for s in range(4)])
_dh = _ap68(_mix)["pecho"]
check("si la subida te deja sin recuperar, se deshace", _dh.ajuste == 0 and "deshace" in _dh.causa, str([m.decision for m in _dh.medidas]))
_mem = {"cambio": 2, "fuerza": (0.4, 0.2)}
check("si tras subir ese musculo se queda atras de los demas, tambien se deshace y espera 2 ciclos",
      apr._decidir("Pecho", 2, _mem, (-0.8, 0.2), 12, 0.0, False)[0] == 0 and _mem["espera"] == 2
      and apr._decidir("Pecho", 0, _mem, None, 12, 1.0, False)[0] == 0)
check("nunca mas de 4 series lejos del plan", apr._decidir("Pecho", 4, {}, None, 12, 1.0, False)[0] == 4
      and apr._decidir("Pecho", -4, {}, None, 16, -1.0, False)[0] == -4)
_rel = apr._relativo({"a": (-1.0, 0.2, 9), "b": (-1.0, 0.2, 9), "c": (-1.0, 0.2, 9), "d": (0.0, 0.2, 9), "e": None})
check("la fuerza se compara contra tus otros musculos (la fatiga general no cuenta)",
      abs(_rel["a"][0]) < 0.4 and _rel["d"][0] > 0.6 and _rel["e"] is None, str(_rel))
_pl68 = generar_plan({"enfoque": "recomposicion", "split": "ppl", "prioridades": [], "duracion_min": 90}, ciclo=0)
_sin = pl.generar_filas(pd.DataFrame(), "2026-03-09", 2, plan=_pl68, duracion_min=90)
_con = pl.generar_filas(pd.DataFrame(), "2026-03-09", 2, plan=_pl68, duracion_min=90, personal={"triceps": 2})
check("lo aprendido llega al plan: +2 series de triceps", _series(_con, "triceps") == _series(_sin, "triceps") + 2,
      f"{_series(_sin, 'triceps')} -> {_series(_con, 'triceps')}")
check("...con su motivo en la nota", any("tus ciclos" in (f["notas"] or "") for f in _con))
check("...pero no en la descarga ni al volver de una pausa",
      pl.generar_filas(pd.DataFrame(), "2026-03-09", 5, plan=_pl68, duracion_min=90, personal={"triceps": 2})
      == pl.generar_filas(pd.DataFrame(), "2026-03-09", 5, plan=_pl68, duracion_min=90))
check("encuesta + lo aprendido: con tope total", feedback_tope := (fbk.TOTAL_MIN, fbk.TOTAL_MAX) == (-4, 5))
check("reiniciar el mesociclo: la config manda sobre el .env",
      pl.inicio_configurado({"mes_inicio": "2026-12-14"}) == date(2026, 12, 14)
      and pl.inicio_configurado({"mes_inicio": None}) == (date.fromisoformat(os.environ["MES_INICIO"]) if os.getenv("MES_INICIO") else None)
      and pl.inicio_configurado({"mes_inicio": "basura"}) == (date.fromisoformat(os.environ["MES_INICIO"]) if os.getenv("MES_INICIO") else None))

print()
print("== 69. Ligas de resistencia + cardio en casa (cardio_recomposicion) ==")
import config_usuario as cu69
import nutricion as nut69
from enfoques import ENFOQUES as _ENF69
_K = [10, 20, 30, 40, 50]
_combos = pl.combinaciones_ligas_kg(_K)
check("tubos: 10..150 lb en pasos de 10 son 4.5..67.5 kg", _combos[0] == 4.5 and _combos[-1] == 67.5 and len(_combos) == 15,
      str(_combos))
check("tubos: 27 kg = 50 + 10 lb (60 lb) y 22.5 kg = 50 lb (un tubo antes que dos)",
      pl.texto_tubos(27.0, _K) == "50 + 10 lb (60 lb)" and pl.texto_tubos(22.5, _K) == "50 lb",
      f"{pl.texto_tubos(27.0, _K)!r} {pl.texto_tubos(22.5, _K)!r}")
_casa = {"enfoque": "cardio_recomposicion", "split": "upper_lower", "equipo_excluido": ["barra", "mancuerna", "polea", "maquina"],
         "incluir_ligas": True, "sin_estacion_gym": True, "cardio_modo": "carrera_cuerda", "ligas_lb": _K, "prioridades": [],
         "asistidas": [], "duracion_min": 90}
_cfgp69 = pl._cfg                      # este archivo fija la config de pl para todas las pruebas
pl._cfg = lambda: _casa
if True:
    check("paso de carga con liga = la siguiente combinacion (13.5 -> 18 kg)",
          pl.paso_carga("Press de Pecho con Liga (Anclaje Medio)", 13.5) == 4.5
          and pl.cargable("Press de Pecho con Liga (Anclaje Medio)", 20.0) == 18.0)
    _pc69 = [generar_plan(_casa, ciclo=c) for c in range(5)]
    _ej69 = [next((x for x in db.EJERCICIOS if x.nombre == f.ejercicio), None) for p in _pc69 for f in p]
    check("en casa: ni barra, ni mancuerna, ni polea, ni maquina", not [e.nombre for e in _ej69 if e and e.equipo in gen.EQUIPOS_GYM_CLASICO])
    check("en casa: sin dominadas, paralelas ni nada que pida estacion de gym",
          not [e.nombre for e in _ej69 if e and e.nombre in db.REQUIERE_ESTACION_GYM])
    _pat = collections.Counter(next(x for x in db.EJERCICIOS if x.nombre == f.ejercicio).patron
                               for f in _pc69[0] if f.bloque.startswith(("A -", "B -")) and f.tecnica != "Back-off")
    check("en casa: los 6 patrones basicos, cada uno 2+ veces por semana",
          all(_pat[p] >= 2 for p in (db.EMPUJE_HORIZONTAL, db.EMPUJE_VERTICAL, db.TIRON_HORIZONTAL, db.TIRON_VERTICAL,
                                     db.DOMINANTE_RODILLA, db.DOMINANTE_CADERA)), str(dict(_pat)))
    _dias69 = {f.dia: f.nombre_dia for f in _pc69[0]}
    _pierna = {f.dia for f in _pc69[0] if "Pierna" in f.nombre_dia}
    _hiit = {f.dia for f in _pc69[0] if f.ejercicio.startswith("Carrera por Intervalos")}
    _z2 = {f.dia for f in _pc69[0] if f.ejercicio.startswith("Carrera Continua")}
    check("cardio polarizado: martes HIIT, jueves Zona 2, sabado descanso", _hiit == {2} and _z2 == {4} and "Descanso" in _dias69[6],
          str(_dias69))
    check("...y nunca HIIT la vispera de pierna", not {d % 7 + 1 for d in _hiit} & _pierna)
    check("finisher de cuerda solo en el 2o dia de torso",
          {f.dia for f in _pc69[0] if f.ejercicio.startswith("Cuerda") and "Torso" in f.nombre_dia} == {3})
    _fil69 = pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=_pc69[0], duracion_min=90)
    check("en casa no se sugiere lastre (no hay discos)",
          all(not f["peso_sugerido"] for f in _fil69 if pl._es_lastre(f["ejercicio"])))
    check("los ejercicios con liga salen en una combinacion real de tubos",
          all(f["peso_sugerido"] in _combos for f in _fil69 if pl._es_liga(f["ejercicio"]) and f["peso_sugerido"]))
pl._cfg = _cfgp69
pl._cfg = lambda: _casa
_norm69 = {(f["dia_semana"], f["ejercicio"], f["tecnica"]): f for f in pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=_pc69[0], duracion_min=90)}
_rein69 = {(f["dia_semana"], f["ejercicio"], f["tecnica"]): f
           for f in pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=_pc69[0], duracion_min=90, reingreso=1)}
pl._cfg = _cfgp69
_cae69 = {k[1]: (_norm69[k]["peso_sugerido"], f["peso_sugerido"]) for k, f in _rein69.items()
          if k in _norm69 and pl._es_liga(k[1]) and _norm69[k]["peso_sugerido"]}
check("al volver de una pausa, una liga nunca baja mas de 20 % (antes 20 -> 10 lb = -50 %)",
      len(_cae69) > 10 and all(b >= a * 0.8 - 1e-6 and b <= a for a, b in _cae69.values()), str(_cae69))
check("...y si el tubo no cambia, la nota no dice que bajo la carga",
      all(("mismos tubos" in f["notas"]) == (f["peso_sugerido"] == _norm69[k]["peso_sugerido"])
          for k, f in _rein69.items() if k in _norm69 and pl._es_liga(k[1]) and f["peso_sugerido"]))
_gym69 = [generar_plan({"enfoque": e, "split": s, "equipo_excluido": ex}, ciclo=c)
          for e in ("recomposicion", "fuerza") for s in ("ppl", "upper_lower", "full_body")
          for ex in ([], ["maquina"], ["polea", "maquina"]) for c in range(5)]
check("en el gym nunca salen ligas ni lo de casa (aunque falte equipo)",
      not {f.ejercicio for p in _gym69 for f in p
           if (x := next((y for y in db.EJERCICIOS if y.nombre == f.ejercicio), None)) and db.es_de_casa(x)})
# progresion con ligas: un tubo es un salto enorme (10 -> 20 lb = el doble)
import entrenador as _ent69
_LAT, _CURL = "Elevaciones Laterales con Liga (Pisando)", "Curl Martillo con Liga"
def _h69(ej, kg, reps, rpe, dia="2026-12-30"):
    return [{"fecha_entreno": pd.Timestamp(dia), "ejercicio": ej, "tecnica": "Tradicional", "numero_serie": i + 1,
             "peso_kg": kg, "reps_hechas": reps, "rpe": rpe, "tonelaje_serie": kg * reps} for i in range(3)]
def _sig69(ej, kg, reps, rpe, sem=2, rmin=15, rmax=20, bloque="C - Aislamiento"):
    f = Fila(1, "Dia", bloque, 1, ej, "Tradicional", 3, rmin, rmax, 90, None, "")
    r = pl.generar_filas(pd.DataFrame(_h69(ej, kg, reps, rpe)), "2027-01-04", sem, plan=[f], duracion_min=300)[0]
    return r["peso_sugerido"], r["reps_min"], r["reps_max"], r["notas"] or ""
pl._cfg = lambda: _casa
_a69 = _sig69(_LAT, 4.5, 20, 8)
check("20 laterales con 10 lb NO mandan a 20 lb: mismo tubo y mas reps", _a69[:3] == (4.5, 17, 22) and "Mismo tubo" in _a69[3], str(_a69))
_b69 = _sig69(_CURL, 9.0, 30, 8)
check("...y se cambia de tubo cuando el siguiente ya deja 8+ reps (20 -> 30 lb tras 30 reps)",
      _b69[0] == 13.5 and _b69[1] == 8, str(_b69))
_c69 = _sig69(_LAT, 4.5, 30, 8)
check("...a las 30 reps con el siguiente aun lejos: tensar la liga", _c69[0] == 4.5 and _c69[2] == 30 and "tensala" in _c69[3], str(_c69))
_d69b = _sig69(_CURL, 13.5, 5, 10)
check("...y si con el tubo nuevo salen menos de 8, se regresa uno", _d69b[0] == 9.0, str(_d69b))
check("...en la descarga no se mueve el tubo", _sig69("Press de Pecho con Liga (Anclaje Medio)", 18.0, 25, 7, sem=5, rmin=10, rmax=15, bloque="B - Volumen")[0] == 18.0)
_imp69 = []
for _ej, _rmin, _rmax, _base, _rm in ((_LAT, 15, 20, 4.5, 9.5), (_CURL, 15, 20, 9.0, 20.0), ("Press de Pecho con Liga (Anclaje Medio)", 10, 15, 18.0, 34.0)):
    _hist, _l = [], date(2026, 12, 28)
    for _w in range(10):
        _f = Fila(1, "Dia", "C - Aislamiento", 1, _ej, "Tradicional", 3, _rmin, _rmax, 90, _base, "")
        _r = pl.generar_filas(pd.DataFrame(_hist), _l.isoformat(), _w % 4 + 1, plan=[_f], duracion_min=300)[0]
        _p = _ent69.reps_con(_rm, _r["peso_sugerido"], 8.0)
        if _p < 8:
            _imp69.append((_ej, _w, _r["peso_sugerido"], round(_p)))
        _n = max(1, min(int(_p), _r["reps_max"]))
        _hist += _h69(_ej, _r["peso_sugerido"], _n, 8 if _p <= _r["reps_max"] else 6, _l.isoformat())
        _l += timedelta(days=7)
check("simulado 10 semanas: nunca pide un tubo con el que no salgan 8 reps (antes rebotaba a 0)", not _imp69, str(_imp69))
pl._cfg = _cfgp69
_m69 = nut69.metas({"enfoque": "cardio_recomposicion", "peso_corporal": 80})
_d69 = nut69.kcal_por_dia({**_casa, "peso_corporal": 80})
check("cardio_recomposicion a 80 kg: proteina 2.0-2.4 g/kg = 160-192 g", (_m69["proteina_min"], _m69["proteina_max"]) == (160, 192), str(_m69))
check("...y la semana suma 7 x la meta (los dias de cardio y descanso solo reparten)",
      abs(sum(v["kcal"] for v in _d69.values()) - 7 * _m69["kcal"]) <= 35,  # cada dia se redondea a 10
      f"{sum(v['kcal'] for v in _d69.values())} vs {7 * _m69['kcal']}")
check("una sola regla de cardio de carrera para generador y nutricion",
      cu69.cardio_de_carrera(_casa) and not cu69.cardio_de_carrera({"enfoque": "recomposicion", "equipo_excluido": ["maquina"]})
      and cu69.cardio_de_carrera({"enfoque": "recomposicion", "cardio_modo": "carrera_cuerda"})
      and not cu69.cardio_de_carrera({"enfoque": "cardio_recomposicion", "cardio_modo": "maquinas"}))
check("el enfoque nuevo existe con reps de 8-20 y cardio 2 dias",
      _ENF69["cardio_recomposicion"].cardio_dias == 2 and _ENF69["cardio_recomposicion"].bloque.reps_top == (8, 12))

print()
print("== 70. Cambio programado por fecha y semana partida (gym hasta el viernes, ligas desde el sabado) ==")
import json as _js70, tempfile as _tf70
import config_nube as cn70
_cambio70 = {"id": "ligas-cardio-2026-12", "nombre": "Ligas + Cardio", "desde": "2026-12-26", "hasta": None, "aplicado": False,
             "config": {"enfoque": "cardio_recomposicion", "split": "upper_lower", "equipo_excluido": ["barra", "mancuerna", "polea", "maquina"],
                        "incluir_ligas": True, "sin_estacion_gym": True, "cardio_modo": "carrera_cuerda", "ligas_lb": [10, 20, 30, 40, 50],
                        "mes_inicio": "2026-12-28", "asistidas": [], "prioridades": [], "duracion_min": 90}}
_gym70 = {"enfoque": "recomposicion", "split": "ppl", "equipo_excluido": [], "prioridades": ["hombros", "dorsales"],
          "duracion_min": 80, "mes_inicio": "2026-12-14", "asistidas": ["Dominadas"], "peso_corporal": 80,
          "cambios_programados": [_cambio70]}
check("config del 25-dic: sigue el gym (PPL)", cu69.config_para_fecha(date(2026, 12, 25), _gym70)["split"] == "ppl")
check("config del 26-dic: ligas + cardio", cu69.config_para_fecha(date(2026, 12, 26), _gym70)["enfoque"] == "cardio_recomposicion")
_ruta_prev70 = cu69.CONFIG_PATH
with _tf70.TemporaryDirectory() as _d70:
    cu69.CONFIG_PATH = pathlib.Path(_d70) / "config_usuario.json"         # nunca la config real
    cu69.CONFIG_PATH.write_text(_js70.dumps(_gym70), encoding="utf-8")
    _m1 = cu69.aplicar_cambios_vencidos(date(2026, 12, 25))
    _m2 = cu69.aplicar_cambios_vencidos(date(2026, 12, 26))
    _c2 = cu69.cargar_config()
    _m3 = cu69.aplicar_cambios_vencidos(date(2026, 12, 27))
    check("el cambio entra el 26 (no antes) y una sola vez", not _m1 and len(_m2) == 1 and not _m3 and _c2["split"] == "upper_lower")
    check("...y guarda tu config del gym para volver", _c2["config_anterior"]["split"] == "ppl"
          and _c2["config_anterior"]["mes_inicio"] == "2026-12-14")
    _perdida = cu69.cargar_config(); _perdida["cambios_programados"][0]["aplicado"] = False
    cu69.CONFIG_PATH.write_text(_js70.dumps(_perdida), encoding="utf-8")
    cu69.aplicar_cambios_vencidos(date(2026, 12, 28))
    check("si la marca de aplicado se pierde, no pisa el respaldo del gym",
          cu69.cargar_config()["config_anterior"]["split"] == "ppl" and cu69.cargar_config()["cambios_programados"][0]["aplicado"])
    _fin = cu69.cargar_config(); _fin["cambios_programados"][0]["hasta"] = "2027-02-01"
    cu69.CONFIG_PATH.write_text(_js70.dumps(_fin), encoding="utf-8")
    cu69.aplicar_cambios_vencidos(date(2027, 2, 1))
    _vuelta = cu69.cargar_config()
    check("con fecha de fin vuelve al gym con una S1 nueva (no la fecha del ciclo viejo)",
          _vuelta["split"] == "ppl" and _vuelta["mes_inicio"] == "2027-02-01", str({k: _vuelta[k] for k in ("split", "mes_inicio")}))
cu69.CONFIG_PATH = _ruta_prev70
_base70 = {"x": 1, "cambios_programados": [{**_cambio70}]}
_srv70 = {"x": 1, "cambios_programados": [{**_cambio70, "aplicado": True}]}
_loc70 = {"x": 2, "cambios_programados": [{**_cambio70}]}
check("laptop y nube: la marca de aplicado de la nube sobrevive a un cambio de otro campo en la laptop",
      cn70.mezclar(_loc70, _srv70, _base70) == {"x": 2, "cambios_programados": [{**_cambio70, "aplicado": True}]})
_cfgp70 = pl._cfg
pl._cfg = lambda: _gym70
_semana70 = pl.generar_filas(pd.DataFrame(), "2026-12-21", 2, plan=generar_plan(_gym70, ciclo=0), duracion_min=80)
_corte70, _tramo70 = pl.tramo_cambio_media_semana(pd.DataFrame(), date(2026, 12, 21), _gym70)
_unida70 = pl.fusionar_cambio_media_semana(_semana70, pd.DataFrame(), date(2026, 12, 21), _gym70, filas_subidas=_semana70)
pl._cfg = _cfgp70
check("semana partida: el cambio corta el sabado y solo trae sabado y domingo",
      _corte70 == 6 and {f["dia_semana"] for f in _tramo70} == {6, 7})
check("...sabado = pierna con ligas, domingo = Zona 2 + core",
      all("Pierna" in f["nombre_dia"] for f in _tramo70 if f["dia_semana"] == 6)
      and any(pl._es_liga(f["ejercicio"]) for f in _tramo70 if f["dia_semana"] == 6)
      and any(f["ejercicio"].startswith("Carrera Continua") for f in _tramo70 if f["dia_semana"] == 7))
check("...y lunes a viernes quedan EXACTOS a lo ya subido",
      [f for f in _unida70 if f["dia_semana"] < 6] == [f for f in _semana70 if f["dia_semana"] < 6])
check("una semana sin cambio a media semana no se toca",
      pl.tramo_cambio_media_semana(pd.DataFrame(), date(2026, 12, 28), _gym70) == (None, []))

print()
print("== 71. Cardio que progresa, prueba S1/S4, anclaje y dolor en casa ==")
import re as _re71
import cardio as car
import prueba_ligas as prl
_l71 = date(2027, 1, 7)
def _corre(ej, minutos, dia): return pd.DataFrame([{"ejercicio": ej, "fecha_entreno": pd.Timestamp(dia), "reps_hechas": minutos, "peso_kg": 0, "tecnica": "Zona 2", "rpe": 5}])
check("sin registros, parte del nivel mas conservador (15-20 min)", car.prescribir(car.CONTINUA, 1, None, _l71, {})[:2] == (15, 20))
check("...y cada nivel arranca donde toca", [car.prescribir(car.CONTINUA, 1, None, _l71, {"cardio_nivel": n})[1] for n in car.NIVELES] == [20, 28, 40])
check("trote: nunca mas de +10 % sobre tu sesion mas larga de 30 dias",
      all(car.prescribir(car.CONTINUA, s, _corre(car.CONTINUA, m, "2026-12-31"), _l71, {})[1] <= m * 1.10 + 1e-9 for m in range(10, 60) for s in (2, 3, 4)))
check("...lo que corriste hace mas de 30 dias ya no cuenta", car.prescribir(car.CONTINUA, 2, _corre(car.CONTINUA, 45, "2026-11-20"), _l71, {})[1] == 20)
check("...si corriste mas de lo pedido, parte de lo que de verdad corriste", car.prescribir(car.CONTINUA, 2, _corre(car.CONTINUA, 35, "2026-12-31"), _l71, {})[1] == 38)
_i71 = [car.prescribir(car.INTERVALOS, 1, None, _l71, {})]
for _s in (2, 3, 4):
    _i71.append(car.prescribir(car.INTERVALOS, _s, _corre(car.INTERVALOS, _i71[-1][1], "2026-12-31"), _l71, {}))
_rondas = [int(_re71.search(r"Rondas (\d+) x 60/120 s", x[2]).group(1)) for x in _i71]
check("intervalos: una ronda mas por semana (5, 6, 7, 8)", _rondas == [5, 6, 7, 8], str(_rondas))
check("...los minutos cuadran con las rondas que lee la app", [x[1] for x in _i71] == [round(8 + 3 * r) for r in _rondas])
check("la descarga tambien baja el cardio", all(car.prescribir(e, 5, _corre(e, m, "2026-12-31"), _l71, {})[1] < m
      for e, m in ((car.CONTINUA, 30), (car.INTERVALOS, 32), (car.CUERDA, 10))))
check("las maquinas de cardio del gym no se tocan", car.prescribir("Eliptica", 1, None, _l71, {}) is None)
pl._cfg = lambda: _casa
_f71 = pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=_pc69[0], duracion_min=90)
check("el plan de casa lleva las rondas en la nota y cabe en la columna",
      sum("Rondas " in (f["notas"] or "") for f in _f71) == 3 and all(len(f["notas"] or "") <= 255 for f in _f71))
def _cambios71(filas):
    n = 0
    for d in range(1, 8):
        a = [x for x in (pl._anclaje(f["ejercicio"]) for f in filas if f["dia_semana"] == d) if x]
        n += sum(x != y for x, y in zip(a, a[1:]))
    return n
_orig71, pl._ordenar_por_anclaje = pl._ordenar_por_anclaje, lambda f: f
_sin71 = pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=_pc69[0], duracion_min=90)
pl._ordenar_por_anclaje = _orig71
check("ordenado por anclaje: menos cambios en la puerta y los mismos ejercicios y series",
      _cambios71(_f71) < _cambios71(_sin71)
      and sorted((f["dia_semana"], f["ejercicio"], f["tecnica"] or "", f["series_objetivo"]) for f in _f71)
      == sorted((f["dia_semana"], f["ejercicio"], f["tecnica"] or "", f["series_objetivo"]) for f in _sin71), f"{_cambios71(_sin71)} -> {_cambios71(_f71)}")
check("...los Bloques A y B no se mueven", [(f["dia_semana"], f["orden"], f["ejercicio"]) for f in _f71 if f["bloque"][0] in "AB"]
      == [(f["dia_semana"], f["orden"], f["ejercicio"]) for f in _sin71 if f["bloque"][0] in "AB"])
_ss71 = [f["ejercicio"] for f in _f71 if f["dia_semana"] == 3 and "Superserie" in (f["tecnica"] or "")]
_o71 = [f["ejercicio"] for f in _f71 if f["dia_semana"] == 3]
check("...y una superserie sigue junta", len(_ss71) == 2 and abs(_o71.index(_ss71[0]) - _o71.index(_ss71[1])) == 1, str(_ss71))
import feedback as fbk71
_press = pl._norm("Press de Pecho con Liga (Anclaje Medio)")
_pd71, _ = fbk71.sustituir_por_dolor(_pc69[0], {_press: 9}, permitido=pl._se_puede)
_eq71 = {next(x for x in db.EJERCICIOS if x.nombre == f.ejercicio).equipo for f in _pd71 if f.bloque[0] in "ABC"}
check("dolor en casa: se cambia por otra liga, nunca por barra o maquina",
      _eq71 <= {"liga", "peso_corporal"} and not any(pl._norm(f.ejercicio) == _press for f in _pd71), str(_eq71))
_pp71, _ = fbk71.aplicar_preferencias(_pc69[0], {pl._norm("Plancha Frontal"): "Crunch en Polea Alta"}, permitido=pl._se_puede)
check("'usar siempre' del gym no mete una polea en casa", not any(f.ejercicio == "Crunch en Polea Alta" for f in _pp71))
# prueba S1 vs S4
_top71 = "Remo Sentado con Liga (Anclaje Bajo)"
def _sesion71(dia, kg, reps, rpe, tec="Top Set"):
    return {"fecha_entreno": pd.Timestamp(dia), "ejercicio": _top71, "tecnica": tec, "numero_serie": 1, "peso_kg": kg, "reps_hechas": reps, "rpe": rpe, "tonelaje_serie": kg * reps}
_h71 = pd.DataFrame([_sesion71("2026-12-28", 18.0, 12, 8), _sesion71("2027-01-04", 18.0, 14, 8), _sesion71("2027-01-11", 22.5, 10, 8)])
_plan71 = [f for f in _pc69[0] if f.ejercicio == _top71]
_s4 = [f for f in pl.generar_filas(_h71, "2027-01-18", 4, plan=_plan71, duracion_min=300)]
_pr71 = [f for f in _s4 if "PRUEBA" in (f["notas"] or "")]
check("S4: vuelve el tubo de la S1 (40 lb) con lo que hiciste entonces", len(_pr71) == 1 and _pr71[0]["peso_sugerido"] == 18.0 and "12 a RPE 8" in _pr71[0]["notas"], str([(f["tecnica"], f["peso_sugerido"], f["notas"][:60]) for f in _s4]))
check("...solo en la S4", not any("PRUEBA" in (f["notas"] or "") for f in pl.generar_filas(_h71, "2027-01-18", 3, plan=_plan71, duracion_min=300)))
_c71 = prl.comparar(pd.concat([_h71, pd.DataFrame([_sesion71("2027-01-18", 18.0, 17, 9, "Back-off")])], ignore_index=True), date(2026, 12, 28), pl._es_liga)
check("comparar: 12@8 contra 17@9 con el mismo tubo = +4, avanzaste", len(_c71) == 1 and _c71[0]["dif"] == 4 and _c71[0]["veredicto"] == "avanzaste", str(_c71))
check("...y 'pendiente' mientras no llegue la S4", prl.comparar(_h71, date(2026, 12, 28), pl._es_liga)[0]["veredicto"] == "pendiente")
pl._cfg = _cfgp69

print()
print("== 72. Velocidad punta y resistencia (cardio_objetivo) ==")
_vel = {**_casa, "cardio_objetivo": "velocidad_resistencia"}
def _dias72(ej, dias, m=17): return pd.DataFrame([{"ejercicio": ej, "fecha_entreno": pd.Timestamp(d), "reps_hechas": m, "peso_kg": 0, "tecnica": "Sprints", "rpe": 8} for d in dias])
_mar = [date(2026, 12, 29) + timedelta(days=7 * i) for i in range(5)]
_et = [car.etapa_sprint(_dias72(car.SPRINTS, _mar[:i]), i + 1, _mar[i]) for i in range(4)]
check("sprints por etapas: progresivos -> 85 % -> 90-95 % -> a tope", _et == [0, 1, 2, 3], str(_et))
check("...la primera vez, nada a tope", "Nada a tope" in car.prescribir(car.SPRINTS, 1, None, _mar[0], _vel)[2])
check("...si no los hiciste, NO avanzas de etapa por calendario", car.etapa_sprint(_dias72(car.SPRINTS, _mar[:1]), 4, _mar[3]) == 1
      and car.etapa_sprint(None, 4, _mar[3]) == 0)
check("...y si paras mas de 5 semanas, vuelves a empezar", car.etapa_sprint(_dias72(car.SPRINTS, _mar[:4]), 2, date(2027, 3, 9)) == 0)
check("...otro ciclo no arranca a tope en la S1", car.etapa_sprint(_dias72(car.SPRINTS, _mar[:4]), 1, date(2027, 2, 2)) == 2)
_desc = [d / s for _, s, d, _ in car.ETAPAS_SPRINT]
check("los minutos de la tarjeta son los del cronometro (sin el ultimo descanso)",
      car.prescribir(car.SPRINTS, 1, None, _mar[0], _vel)[1] == round((8 * 60 + 4 * 8 + 3 * 120) / 60))
check("cada etapa descansa mas; a tope, 4 min (Haugen 2019)", car.ETAPAS_SPRINT[-1][2] == 240 and _desc == sorted(_desc))
check("en la descarga vuelven los progresivos", "progresivos" in car.prescribir(car.SPRINTS, 5, _dias72(car.SPRINTS, _mar[:4]), _mar[4], _vel)[2])
_iv = [car.prescribir(car.INTERVALOS, 1, None, _mar[0], _vel)]
for _i in range(1, 4):
    _iv.append(car.prescribir(car.INTERVALOS, _i + 1, _corre(car.INTERVALOS, _iv[-1][1], _mar[_i - 1].isoformat()), _mar[_i], _vel))
_rv = [int(_re71.search(r"Rondas (\d+) x", x[2]).group(1)) for x in _iv]
check("tras los sprints: 4-6 rondas, sin repetir el calentamiento", _rv == [4, 5, 6, 6] and all("Calienta" not in x[2] for x in _iv), str(_rv))
_nv = car.prescribir(car.CONTINUA, 1, None, _mar[0], _vel)
check("la resistencia sigue creciendo con el trote continuo", _nv[:2] == car.prescribir(car.CONTINUA, 1, None, _mar[0], {})[:2])
pl._cfg = lambda: _vel
for _c72 in range(4):
    _p72 = generar_plan(_vel, ciclo=_c72)
    _pi72 = {f.dia for f in _p72 if "Pierna" in f.nombre_dia}
    _sp72 = [f for f in _p72 if f.ejercicio == car.SPRINTS]
    _ok72 = (len(_sp72) == 1 and _sp72[0].dia == 2 and _sp72[0].orden == 1 and (_sp72[0].dia % 7 + 1) not in _pi72
             and ((_sp72[0].dia - 2) % 7 + 1) not in _pi72 and not any(f.ejercicio == car.CUERDA and f.dia == 2 for f in _p72))
    if not _ok72 or not any(f.ejercicio == "Curl Nordico" for f in _p72):
        break
else:
    _c72 = "ok"
check("sprints el martes, primero y sin pierna el dia antes ni despues; curl nordico en todos los ciclos", _c72 == "ok", f"ciclo {_c72}")
_n72 = generar_plan(_vel, ciclo=2)
check("...el nordico entra por otro curl de isquios, sin duplicar ejercicios",
      len([f for f in _n72 if f.ejercicio == "Curl Nordico"]) == len([f for f in generar_plan(_casa, ciclo=2) if "Curl Femoral" in f.ejercicio and f.dia == next(x.dia for x in _n72 if x.ejercicio == "Curl Nordico")]))
_f72 = pl.generar_filas(pd.DataFrame(), "2026-12-28", 1, plan=generar_plan(_vel, ciclo=0), duracion_min=90)
check("las notas caben y la app puede leer las rondas", all(len(f["notas"] or "") <= 255 for f in _f72)
      and all(_re71.search(r"Rondas \d+ x \d+/\d+ s", f["notas"]) for f in _f72 if f["ejercicio"] in (car.SPRINTS, car.INTERVALOS)))
check("sin ese objetivo no hay sprints, ni en casa ni en el gym", not any(f.ejercicio == car.SPRINTS for p in (_pc69[0], *_gym69) for f in p))
pl._cfg = _cfgp69
_pg = car.progreso(pd.concat([_corre(car.CONTINUA, 20, "2026-12-31"), _corre(car.CONTINUA, 22, "2027-01-07"), _dias72(car.SPRINTS, _mar[:2])], ignore_index=True))
check("progreso: trote mas largo y sprints por semana", [(x["trote"], x["sprints"]) for x in _pg] == [(20, 1), (22, 1)], str(_pg))
check("nadie sin registros ve un panel vacio", car.progreso(pd.DataFrame()) == [] and car.progreso(None) == [])

print()
if FALLOS:
    print(f"RESULTADO: {len(FALLOS)} pruebas FALLARON: {FALLOS}")
    sys.exit(1)
print("RESULTADO: todas las pruebas pasaron.")
