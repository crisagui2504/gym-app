"""El recetario completo para la app Nutri (buscador y favoritos ❤️).

Genera app/nutri/public/recetario.json: las 1,400+ recetas con sus gramos por
porcion base, kcal, proteina, costo, pasos y consejo. La app lo baja solo cuando
abres el recetario. Para que pese poco, los pasos y consejos repetidos ("Calienta
las tortillas en el comal") van una sola vez en `frases` y cada receta dice cuales.

Uso:  python exportar_recetario.py
"""
from __future__ import annotations

import json
import pathlib

import alimentos_mx as alx
import platillos as plt
from recetas_mx import RECETAS

AQUI = pathlib.Path(__file__).resolve().parent
DESTINO = AQUI.parent / "app" / "nutri" / "public" / "recetario.json"
# las tiendas de diario (sin Sam's ni Chedraui): el costo es una referencia, no tu lista
TIENDAS = {"mercado", "tortilleria", "3b", "walmart"}
TIEMPOS = ("desayuno", "comida", "cena", "colacion")


def generar() -> dict:
    precios = alx.precio_referencia(TIENDAS)          # nunca tus precios corregidos
    grupos = list(plt.GRUPOS)
    usados = sorted({a for r in RECETAS for a, _ in r.ingredientes})
    pos = {a: i for i, a in enumerate(usados)}
    frases: dict[str, int] = {}

    def frase(t: str) -> int:
        return frases.setdefault(t, len(frases))

    filas = []
    for r in RECETAS:
        kcal = prot = costo = 0.0
        ing = [(a, _entero(alx.ALIMENTOS[a], g)) for a, g in r.ingredientes]
        for a, g in ing:
            x = alx.ALIMENTOS[a]
            kcal, prot, costo = kcal + x.kcal * g / 100, prot + x.prot * g / 100, costo + precios[a] * g / 1000
        filas.append([r.id, r.nombre, TIEMPOS.index(r.tiempo), grupos.index(plt.grupo_de(r.platillo)), round(kcal),
                      round(prot), round(costo), [v for a, g in ing for v in (pos[a], round(g))],
                      [frase(p) for p in r.pasos], frase(r.como) if r.como else -1])
    return {
        # orden de cada fila: id, nombre, tiempo, grupo, kcal, proteina, costo, [ingrediente, g, ...], [pasos], consejo
        "tiempos": list(TIEMPOS), "grupos": grupos,
        "ingredientes": [[alx.ALIMENTOS[a].nombre, *_unidad(alx.ALIMENTOS[a])] for a in usados],
        "frases": list(frases), "recetas": filas,
    }


def _entero(a: "alx.Alimento", g: float) -> float:
    """Huevos, claras y tortillas enteros, como los sirve el menu (nadie parte una clara a la mitad)."""
    return max(a.g_unidad, round(g / a.g_unidad) * a.g_unidad) if a.unidad == "pieza" and a.g_unidad <= 60 else g


def _unidad(a: "alx.Alimento") -> list:
    """Para decir '2 huevos' en vez de '100 g de huevo': gramos por pieza y como se llaman."""
    return [a.g_unidad, *a.piezas] if a.unidad == "pieza" and a.piezas[0] else []


def texto() -> str:
    return json.dumps(generar(), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    t = texto()
    DESTINO.write_text(t, encoding="utf-8", newline="\n")
    print(f"{DESTINO.name}: {len(RECETAS)} recetas, {len(t.encode()) // 1024} KB")
