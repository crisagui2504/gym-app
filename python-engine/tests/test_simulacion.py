# -*- coding: utf-8 -*-
"""El motor COMO ENTRENADOR: 20 semanas contra atletas virtuales (simulador.py).

Las pruebas de test_motor comprueban reglas; esta comprueba el resultado. Los
umbrales salen de medir el motor (2026-10-09, 3 semillas por perfil) y dejan
margen: si un cambio futuro empeora la forma de entrenar, se cae aqui aunque
cada regla por separado siga "bien".

Referencia, motor anterior -> motor con el entrenador (intermedio):
  series en zona 67% -> 82%, imposibles 7% -> 3%, demasiado faciles 21% -> 12%.

Cada atleta se simula en su propio proceso (hasta 4 a la vez): mismo resultado, menos espera.

Uso:  python tests/test_simulacion.py   (~1-2 min)
"""
import os
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import simulador as s
# config neutra para los helpers de planificar (sin TU lista de mancuernas ni
# tus asistidas): se prueba el motor para un usuario generico
import planificar as _pl
_pl._cfg = lambda: {"peso_corporal": 75}

FALLOS = []


def check(nombre, cond, detalle=""):
    print(f"[{'OK ' if cond else 'FAIL'}] {nombre}" + (f" -> {detalle}" if detalle and not cond else ""))
    if not cond:
        FALLOS.append(nombre)


def fmt(r):
    return (f"zona {r['series_en_zona']:.0%}, imposibles {r['series_imposibles']:.0%}, "
            f"faciles {r['series_demasiado_faciles']:.0%}, saltos>20% {r['saltos_mayores_20']:.0%}")


def simular(caso):
    perfil, opciones = caso
    return s.simular(perfil, semilla=1, **opciones)


if __name__ == "__main__":
    # un atleta que necesita poco volumen y otro que necesita mucho, que contestan la encuesta:
    # el motor no lo sabe y tiene que irlo descubriendo ciclo a ciclo
    _cfg = {"enfoque": "recomposicion", "split": "ppl", "prioridades": [], "duracion_min": 90}
    _apr = {"semanas": 25, "config": _cfg, "aprender": True, "encuesta": True}
    CASOS = {"poco": (s.Perfil("poco", ideal=9, ganancia=0.010, techo=1.6), _apr),
             "mucho": (s.Perfil("mucho", ideal=22, ganancia=0.010, techo=1.6), _apr),
             **{n: (p, {"semanas": 20}) for n, p in s.PERFILES.items()}}
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        R = dict(zip(CASOS, ex.map(simular, CASOS.values())))
    _poco, _mucho = R.pop("poco"), R.pop("mucho")

    print("== Calidad de la prescripcion (todos los perfiles) ==")
    for n, r in R.items():
        # con el RPE siempre igual el modelo no tiene informacion y manda la doble
        # progresion clasica: se le exige menos (el motor anterior daba 12% imposibles)
        piso, techo = (0.50, 0.10) if n == "rpe_siempre_8" else (0.60, 0.08)
        check(f"{n}: {piso:.0%}+ de series en zona y <={techo:.0%} imposibles",
              r["series_en_zona"] >= piso and r["series_imposibles"] <= techo, fmt(r))
        check(f"{n}: saltos de mas de un escalon por encima del 20% en <=5% de los casos",
              r["saltos_mayores_20"] <= 0.05, fmt(r))

    print("\n== El atleta tipico ==")
    r = R["intermedio"]
    check("intermedio: 75%+ en zona, <=5% imposibles, <=18% demasiado faciles",
          r["series_en_zona"] >= 0.75 and r["series_imposibles"] <= 0.05
          and r["series_demasiado_faciles"] <= 0.18, fmt(r))
    check("intermedio: sin deloads de mas (solo los del calendario)",
          [x["semana"] for x in r["semanas"] if x["meso"] == 5] == [4, 9, 14, 19])
    check("principiante: gana fuerza (>3% en 20 semanas)", R["principiante"]["ganancia_fuerza"] > 0.03,
          f"{R['principiante']['ganancia_fuerza']:+.1%}")

    print("\n== Situaciones que un entrenador tiene que saber manejar ==")
    check("empezar MUY ligero: converge (60%+ en zona pese a arrancar al 45%)",
          R["subestimado"]["series_en_zona"] >= 0.60, fmt(R["subestimado"]))
    check("estres fuera del gym: detecta la caida de rendimiento y adelanta el deload",
          any("RENDIMIENTO" in a for x in R["estres"]["semanas"] for a in x["avisos"]))
    check("vacaciones de 3 semanas: vuelta en rampa (reingreso)",
          any("REINGRESO" in a for x in R["vacaciones"]["semanas"] for a in x["avisos"]))
    check("RPE siempre en 8: el motor lo detecta y lo avisa",
          any(a.startswith("RPE:") for x in R["rpe_siempre_8"]["semanas"] for a in x["avisos"]))

    print("\n== Aprender cuantas series te funcionan (aprendizaje.py) ==")
    _aj = lambda r: [a.ajuste for a in r["aprendido"].values()]
    check("al que necesita poco le quita series y al que necesita mucho le suma",
          sum(_aj(_poco)) < 0 < sum(_aj(_mucho)), f"{_aj(_poco)} | {_aj(_mucho)}")
    check("aprender no cuesta calidad: 60%+ en zona y <=8% imposibles en los dos",
          all(r["series_en_zona"] >= 0.60 and r["series_imposibles"] <= 0.08 for r in (_poco, _mucho)), fmt(_poco) + " | " + fmt(_mucho))

    print()
    if FALLOS:
        print(f"RESULTADO: {len(FALLOS)} pruebas FALLARON: {FALLOS}")
        sys.exit(1)
    print("RESULTADO: todas las pruebas pasaron.")
