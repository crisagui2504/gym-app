"""El barrido largo de test_menu.py: 156 perfiles, repartidos en varios procesos.

    python tests/barrido_menu.py      (imprime un JSON; lo llama test_menu.py)
"""
import json
import pathlib
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
LUN = date(2026, 10, 12)


def _aislar() -> None:
    """Cada proceso con archivos vacios: nunca tus precios, 👎 ni ❤️."""
    import alimentos_mx as alx
    import menu as mnu
    tmp = pathlib.Path(tempfile.mkdtemp())
    alx.PRECIOS_USUARIO, mnu.NO_ME_GUSTA_LOCAL, mnu.FAVORITOS_LOCAL = tmp / "p.json", tmp / "n.json", tmp / "f.json"


def perfil(x: tuple) -> dict | None:
    import menu as mnu
    enf, peso, dieta, enfasis = x
    try:
        m = mnu.generar_menu({"enfoque": enf, "peso_corporal": peso, "menu_dieta": dieta, "menu_enfasis": enfasis}, LUN)
    except ValueError as ex:
        return {"perfil": x, "error": str(ex)}
    falla = [r["regla"] for r in m["dieta"]["cumple"] if r["ok"] is False]
    return {"perfil": x, "sin_aviso": falla} if falla and not m["avisos"] else None


def perfiles() -> list[tuple]:
    import menu as mnu
    return [(enf, peso, dieta, e) for enf in ("recomposicion", "volumen", "fuerza", "definicion") for peso in (55, 75, 95)
            for dieta in mnu.DIETAS
            for e in (("equilibrado", "proteina", "carbohidratos") if dieta in ("mexicana", "dash", "mediterranea")
                      else ("equilibrado",))]


if __name__ == "__main__":
    lista = perfiles()
    with ProcessPoolExecutor(max_workers=3, initializer=_aislar) as ex:
        malos = [r for r in ex.map(perfil, lista, chunksize=4) if r]
    print(json.dumps({"perfiles": len(lista), "malos": malos}, ensure_ascii=False))
