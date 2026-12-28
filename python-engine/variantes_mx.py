"""Variaciones de platillos de diario: con ellas el recetario pasa de 1,000 opciones.

Un platillo de casa casi siempre es el mismo con cambios: la salsa, la carne, la
verdura que lo acompana y con que se sirve (arroz, frijoles, sopa). Cada pieza se
escribe UNA vez, con sus gramos y sus pasos, y en cada archivo se elige A MANO que
combinaciones existen de verdad en una cocina mexicana: si no esta en la lista, no
sale. Nada se combina al azar.

  variantes_desayuno.py   huevos, chilaquiles, quesadillas, avena, licuados...
  variantes_comida.py     guisos, caldos, asados, horno, pastas, arroces, antojitos...
  variantes_cena.py       tacos, tostadas, tortas, ensaladas, sopas y cremas...
  variantes_colacion.py   fruta con yogur, licuados, tostadas, rollitos...

Reglas que revisa tests/test_menu.py: ingredientes comunes (alimentos_mx.py), costo
moderado por porcion, proteina y kcal razonables, pasos completos y ningun platillo
repetido (dos variaciones del mismo tiempo cambian al menos un ingrediente).
"""
from __future__ import annotations

from typing import NamedTuple

FRIJOLES = "Los frijoles: de la olla del domingo o del miércoles (ver «Qué cocinar y cuándo»)."
TORTILLAS = "Calienta las tortillas en el comal."
ARROZ = ("Arroz: dóralo 2 min en una gota de aceite, agrega el doble de agua (o caldo) con sal y "
         "cuécelo tapado a fuego bajo 18-20 min.")
MANANA = "Para mañana guarda el relleno y la salsa por separado: solo calientas y armas."
PLANCHA = "Para mañana deja la otra porción cruda, tapada y sin limón en el refri, y ásala al momento: así no queda seca."
EMPANIZADA = "Para mañana deja la otra porción empanizada en el refri y dórala al momento."
# atajos para escribir los pasos
ATAJOS = {"@F": FRIJOLES, "@T": TORTILLAS, "@A": ARROZ, "@M": MANANA, "@P": PLANCHA, "@E": EMPANIZADA}


class Variante(NamedTuple):
    id: str
    nombre: str
    tiempo: str
    ingredientes: tuple[tuple[str, float], ...]
    pasos: tuple[str, ...]
    tags: tuple[str, ...] = ()
    como: str = ""                   # el consejo de cocina o de nutricion que cambia el resultado


def ing(*partes: str) -> tuple[tuple[str, float], ...]:
    """'pollo:145 nopales:100' -> (('pollo', 145.0), ('nopales', 100.0)). Lo repetido se suma."""
    total: dict[str, float] = {}
    for parte in partes:
        for x in parte.split():
            alimento, g = x.split(":")
            total[alimento] = total.get(alimento, 0.0) + float(g)
    return tuple(total.items())


def pasos(*partes: str) -> tuple[str, ...]:
    """'Pica...|@F' -> pasos sueltos, con los atajos escritos completos."""
    out = [p.strip() for parte in partes for p in parte.split("|") if p.strip()]
    return tuple(ATAJOS.get(p, p) for p in out)


def var(id_: str, nombre: str, tiempo: str, ingredientes: str, hacer: str, tags: str = "", como: str = "") -> Variante:
    return Variante(id_, nombre[0].upper() + nombre[1:], tiempo, ing(ingredientes), pasos(hacer), tuple(tags.split()),
                    como)


# kcal de la porcion base de cada tiempo: el generador sirve las 3 comidas del dia con
# la misma escala, asi que las bases tienen que ser parejas entre recetas
KCAL_BASE = {"desayuno": (330, 480), "comida": (430, 590), "cena": (260, 430)}


def pareja(ingredientes: tuple[tuple[str, float], ...], tiempo: str) -> tuple[tuple[str, float], ...]:
    """La misma receta con la porcion base dentro del rango de su tiempo (las proporciones no cambian)."""
    from alimentos_mx import ALIMENTOS
    if tiempo not in KCAL_BASE:
        return ingredientes
    menos, mas = KCAL_BASE[tiempo]
    kcal = sum(ALIMENTOS[a].kcal * g / 100 for a, g in ingredientes)
    f = mas / kcal if kcal > mas else (menos / kcal if kcal < menos else 1.0)
    return ingredientes if f == 1.0 else tuple((a, float(max(1, round(g * f)))) for a, g in ingredientes)


def y(*cosas: str) -> str:
    """('nopales', 'arroz') -> 'nopales y arroz'; ('calabacitas y elote', 'arroz') -> 'calabacitas, elote y arroz'."""
    piezas = [p for c in cosas if c for p in c.split(" y ")]
    if len(piezas) < 2:
        return "".join(piezas)
    return ", ".join(piezas[:-1]) + " y " + piezas[-1]
