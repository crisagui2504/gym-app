"""Pruebas del menu de 50 opciones: tipos de dieta (DASH, mediterranea) y enfasis.

    python tests/test_menu.py
"""
import collections
import pathlib
import sys
import tempfile
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import alimentos_mx as alx  # noqa: E402
import menu as mnu  # noqa: E402
import nutricion  # noqa: E402
import recetas_mx as rcx  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())
alx.PRECIOS_USUARIO = TMP / "precios.json"          # nunca tus precios reales
mnu.NO_ME_GUSTA_LOCAL = TMP / "no_me_gusta.json"    # ni lo que marcaste 👎
FALLAS: list[str] = []
LUN = date(2026, 10, 12)
BASE = {"enfoque": "recomposicion", "peso_corporal": 73}


def check(nombre: str, ok, detalle: str = "") -> None:
    print(f"[{'OK ' if ok else 'X  '}] {nombre}" + (f"  -> {detalle}" if detalle and not ok else ""))
    if not ok:
        FALLAS.append(nombre)


def ids(m: dict) -> list[str]:
    return [i["id"] for d in m["dias"] for c in d["comidas"] for i in c["ingredientes"]]


def regla(m: dict, texto: str) -> dict | None:
    return next((r for r in m["dieta"]["cumple"] if texto in r["regla"]), None)


print("== Catalogo: ~50 opciones por tiempo ==")
cuenta = collections.Counter(r.tiempo for r in rcx.RECETAS)
check("50 desayunos, 50 comidas y 50 cenas (o mas)",
      all(cuenta[t] >= 50 for t in ("desayuno", "comida", "cena")), str(cuenta))
check("ids de receta unicos", len({r.id for r in rcx.RECETAS}) == len(rcx.RECETAS))
check("todo ingrediente existe en el catalogo de alimentos",
      all(a in alx.ALIMENTOS for r in rcx.RECETAS for a, _ in r.ingredientes))
check("cada alimento trae sodio y grasa saturada razonables",
      all(0 <= a.sodio <= 1000 and 0 <= a.sat <= a.grasa + 0.01 for a in alx.ALIMENTOS.values()))
check("los grupos excluibles cubren lo nuevo (tilapia, camaron, claras, requeson...)",
      {"tilapia", "camaron"} <= set(alx.GRUPOS_EXCLUIBLES["pescado"])
      and "claras" in alx.GRUPOS_EXCLUIBLES["huevo"] and "requeson" in alx.GRUPOS_EXCLUIBLES["lacteos"])

print("\n== Mexicana (la de siempre) ==")
m0 = mnu.generar_menu(BASE, LUN)
check("sin dieta elegida: mexicana, equilibrado y (por ser recomposicion) proteina repartida",
      m0["dieta"]["id"] == "mexicana" and m0["dieta"]["enfasis"] == "equilibrado"
      and m0["dieta"]["estrategia"] == "musculo")
_sin = mnu.generar_menu({**BASE, "menu_estrategia": "ninguna"}, LUN)
check("sin estrategia ni dieta: no hay reglas que cumplir", _sin["dieta"]["cumple"] == [])
check("cada dia trae sodio, grasa saturada y verdura/fruta",
      all({"sodio", "sat", "verdfruta"} <= set(d) for d in m0["dias"]))
check("la semana trae sodio y % de grasa saturada", {"sodio", "sat_pct"} <= set(m0["nutrientes"]))
distintas = len({c["receta"] for d in m0["dias"] for c in d["comidas"]})
check("variedad: 18+ recetas distintas en la semana", distintas >= 18, str(distintas))
otras = {tuple(c["receta"] for d in mnu.generar_menu(BASE, LUN, s)["dias"] for c in d["comidas"]) for s in range(4)}
check("otra semilla = otro menu (4 semillas, 4 menus)", len(otras) == 4, str(len(otras)))

print("\n== DASH ==")
dash = mnu.generar_menu({**BASE, "menu_dieta": "dash"}, LUN)
check("todas las reglas DASH se cumplen", all(r["ok"] for r in dash["dieta"]["cumple"]),
      str([(r["regla"], r["valor"]) for r in dash["dieta"]["cumple"]]))
check("sodio de cada dia <= 2,300 mg", all(d["sodio"] <= 2300 for d in dash["dias"]))
check("grasa saturada <= 7 % de las kcal", dash["nutrientes"]["sat_pct"] <= 7.0, str(dash["nutrientes"]["sat_pct"]))
check("verduras y frutas >= 600 g/dia en promedio", dash["nutrientes"]["verdfruta"] >= 570,
      str(dash["nutrientes"]["verdfruta"]))
check("lacteos: 2+ porciones al dia en promedio", sum(d["lacteos"] for d in dash["dias"]) / 7 >= 1.8)
check("cambia a descremada, integral y magra (nunca leche entera, arroz blanco, res normal)",
      not {"leche", "arroz", "pasta", "res"} & set(ids(dash)))
check("carne roja <= 2 veces", sum(1 for d in dash["dias"] for c in d["comidas"]
                                    if any(i["id"] in mnu.CARNE_ROJA for i in c["ingredientes"])) <= 2)
baja = mnu.generar_menu({**BASE, "menu_dieta": "dash", "menu_sodio_max": 1500}, LUN)
check("DASH deja sal para cocinar: alimentos <= 1,500 mg y >= 2 g de sal cada dia",
      all(d["sodio"] <= 1500 and d["sal_g"] >= 2.0 for d in dash["dias"]),
      str([(d["sodio"], d["sal_g"]) for d in dash["dias"]]))
check("la sal del dia cuadra: alimentos + sal = 2,300 mg",
      all(abs(d["sodio"] + d["sal_g"] * mnu.SAL_G_MG - 2300) <= 25 for d in dash["dias"]))
check("la regla de sal se dice en medidas de cocina",
      "cucharadita" in regla(dash, "Sal para cocinar")["valor"] and regla(dash, "Sal para cocinar")["ok"])
check("sin DASH no se habla de sal", all(d["sal_g"] is None for d in m0["dias"]))
check("cucharaditas: 2 g ~ 1/3, 0.75 g ~ 1/8, 6 g ~ 1",
      "⅓" in mnu.cucharadita(2.0) and "⅛" in mnu.cucharadita(0.75) and mnu.cucharadita(6) == "≈ 1 cucharadita")
check("DASH bajo en sodio: alimentos <= 1,200 mg (deja ~0.75 g de sal) y lo dice",
      all(d["sodio"] <= 1200 and d["sal_g"] >= 0.7 for d in baja["dias"])
      and all(d["sodio"] + d["sal_g"] * mnu.SAL_G_MG <= 1525 for d in baja["dias"]),
      str([(d["sodio"], d["sal_g"]) for d in baja["dias"]]))
check("DASH bajo en sodio: cada dia <= 1,500 mg y lo dice",
      all(d["sodio"] <= 1500 for d in baja["dias"]) and "1,500" in baja["dieta"]["nombre"])
check("las alternativas (Cambiar) tampoco pasan el sodio del dia",
      all(d["sodio"] - c["sodio"] + a["sodio"] <= 1200 + 30
          for d in baja["dias"] for c in d["comidas"] for a in c.get("alternativas", [])))
sin_lac = mnu.generar_menu({**BASE, "menu_dieta": "dash", "alimentos_excluidos": ["lacteos"]}, LUN)
r = regla(sin_lac, "Lácteos")
check("DASH sin lacteos: la regla de lacteos dice 'los excluiste' (no la marca como falla)",
      r is not None and r["ok"] is None and "excluiste" in r["valor"])
check("DASH sin lacteos: ningun lacteo en el menu", not set(alx.GRUPOS_EXCLUIBLES["lacteos"]) & set(ids(sin_lac)))

print("\n== Mediterranea ==")
med = mnu.generar_menu({**BASE, "menu_dieta": "mediterranea"}, LUN)
check("todas las reglas mediterraneas se cumplen", all(r["ok"] for r in med["dieta"]["cumple"]),
      str([(r["regla"], r["valor"]) for r in med["dieta"]["cumple"]]))
check("pescado o mariscos 2+ veces", int(regla(med, "Pescado")["valor"]) >= 2)
check("aceite de oliva en vez de aceite vegetal", "aceite" not in ids(med) and "aceite_oliva" in ids(med))
sin_pez = mnu.generar_menu({**BASE, "menu_dieta": "mediterranea", "alimentos_excluidos": ["pescado"]}, LUN)
check("mediterranea sin pescado: no inventa pescado y avisa en la regla",
      not set(alx.GRUPOS_EXCLUIBLES["pescado"]) & set(ids(sin_pez)) and regla(sin_pez, "Pescado")["ok"] is False)

print("\n== Enfasis ==")
meta = nutricion.metas(BASE)
pro = mnu.generar_menu({**BASE, "menu_enfasis": "proteina"}, LUN)
check("mas proteina: cada dia llega al tope del rango (o avisa)",
      all(d["prot"] >= meta["proteina_max"] - 1 for d in pro["dias"]) or pro["avisos"],
      f"{[d['prot'] for d in pro['dias']]} vs {meta['proteina_max']}")
check("mas proteina: mas proteina que el equilibrado", pro["prot_prom"] > m0["prot_prom"] + 15)
carb = mnu.generar_menu({**BASE, "menu_enfasis": "carbohidratos"}, LUN)
c_obj = carb["meta"]["carb_obj"]
check("mas carbohidratos: cada dia llega a la meta de carbos (o avisa) y no baja la proteina",
      (all(d["carb"] >= c_obj - 1 for d in carb["dias"]) or carb["avisos"])
      and all(d["prot"] >= meta["proteina_min"] - 1 for d in carb["dias"]),
      f"{[d['carb'] for d in carb['dias']]} vs {c_obj}")
check("las kcal no cambian con el enfasis (+/-10 %)",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.10 for x in (pro, carb) for d in x["dias"]))
mix = mnu.generar_menu({**BASE, "menu_dieta": "dash", "menu_enfasis": "proteina"}, LUN)
check("DASH + mas proteina: las dos cosas a la vez",
      all(r["ok"] for r in mix["dieta"]["cumple"]) and mix["prot_prom"] >= meta["proteina_max"] - 3)

print("\n== Estrategias por objetivo ==")
check("automatica: definicion -> saciedad; recomposicion, volumen y fuerza -> musculo",
      mnu.estrategia_de({"enfoque": "definicion"})[0] == "saciedad"
      and all(mnu.estrategia_de({"enfoque": e})[0] == "musculo" for e in ("recomposicion", "volumen", "fuerza")))
p_c = 0.4 * 73
check("musculo: desayuno, comida y cena >= 0.4 g/kg cada dia",
      all(min(d["prot_comidas"]) >= p_c - 1 for d in m0["dias"]) and not m0["avisos"],
      str([d["prot_comidas"] for d in m0["dias"]]))
check("musculo: 4 tomas (colacion >= 0.24 g/kg, max 20 g) los 7 dias",
      all((d["prot_colacion"] or 0) >= min(0.24 * 73, 20) - 1 for d in m0["dias"]))
check("musculo: Cambiar tambien ofrece comidas que llegan a la proteina",
      all(a["prot"] >= p_c - 1 for d in m0["dias"] for c in d["comidas"] if c["tiempo"] != "colacion"
          for a in c.get("alternativas", [])))
check("la estrategia no mueve las kcal (+/-10 %)",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.10 for d in m0["dias"]))
sac = mnu.generar_menu({"enfoque": "definicion", "peso_corporal": 80}, LUN)
check("saciedad (definicion): todas sus reglas se cumplen",
      sac["dieta"]["estrategia"] == "saciedad" and all(r["ok"] for r in sac["dieta"]["cumple"]),
      str([(r["regla"], r["valor"]) for r in sac["dieta"]["cumple"]]))
check("saciedad: fibra >= 14 g/1,000 kcal, verdura >= 500 g y grasa <= 30 %",
      sum(d["fibra"] for d in sac["dias"]) * 1000 >= 14 * sum(d["kcal"] for d in sac["dias"])
      and sum(d["verdfruta"] for d in sac["dias"]) / 7 >= 485
      and sum(d["grasa"] * 9 for d in sac["dias"]) <= 0.305 * sum(d["kcal"] for d in sac["dias"]))
for _dieta in ("dash", "mediterranea"):
    _m = mnu.generar_menu({**BASE, "menu_dieta": _dieta}, LUN)
    check(f"{_dieta} + proteina repartida: todas las reglas a la vez",
          all(r["ok"] for r in _m["dieta"]["cumple"]),
          str([(r["regla"], r["valor"]) for r in _m["dieta"]["cumple"] if not r["ok"]]))

print("\n== Lista del super: reusar ingredientes (como Mealime) ==")
_antes = mnu.NUEVO_INGREDIENTE
mnu.NUEVO_INGREDIENTE = 0.0
sin_reuso = [len(mnu.generar_menu({**BASE, **x}, LUN, s)["lista"]) for x in ({}, {"menu_dieta": "dash"}) for s in (1, 2, 3)]
mnu.NUEVO_INGREDIENTE = _antes
con_reuso = [len(mnu.generar_menu({**BASE, **x}, LUN, s)["lista"]) for x in ({}, {"menu_dieta": "dash"}) for s in (1, 2, 3)]
check("reusar ingredientes deja al menos 10 % menos cosas en la lista",
      sum(con_reuso) <= 0.9 * sum(sin_reuso), f"{con_reuso} vs {sin_reuso}")
check("y sin perder variedad (18+ recetas distintas)",
      len({c["receta"] for d in m0["dias"] for c in d["comidas"]}) >= 18)

print("\n== No me gusta ==")
favorita = m0["dias"][0]["comidas"][1]["receta"]
mnu._guardar_no_me_gusta({favorita}, {"frijol"})
nm = mnu.generar_menu(BASE, LUN)
todas = {x["receta"] for d in nm["dias"] for c in d["comidas"] for x in [c, *c.get("alternativas", [])]}
check("la receta marcada no sale ni en el menu ni en Cambiar", favorita not in todas)
check("el alimento marcado no sale en ninguna receta", "frijol" not in ids(nm)
      and not any(i["id"] == "frijol" for d in nm["dias"] for c in d["comidas"] for a in c.get("alternativas", [])
                  for i in a["ingredientes"]))
check("el menu dice que tienes marcado (la app lo usa)",
      nm["no_me_gusta"] == {"recetas": [favorita], "alimentos": ["frijol"]})
mnu.NO_ME_GUSTA_LOCAL.write_text("{roto", encoding="utf-8")
check("copia local rota: se ignora (no truena el menu)", mnu.no_me_gusta() == (set(), set()))


class _Sesion:
    def __init__(self):
        self.envios = []

    def post(self, url, headers=None, timeout=None, json=None):
        self.envios.append(json)
        return type("R", (), {"raise_for_status": lambda s: None})()


_s = _Sesion()
_api_real = mnu._api
mnu._api = lambda: (_s, "https://x/api", "t")
mnu._guardar_no_me_gusta({"tacos_lentejas", "bowl_frijol"}, set())
mnu.fijar_no_me_gusta({"tacos_lentejas", "atun_mexicana"}, {"huevo"})
check("dashboard: solo se manda a MySQL lo que cambio (alta, baja y alimento)",
      sorted(map(str, _s.envios)) == sorted(map(str, [{"tipo": "receta", "id": "atun_mexicana"},
                                                       {"tipo": "receta", "id": "bowl_frijol", "baja": True},
                                                       {"tipo": "alimento", "id": "huevo"}]))
      and mnu.no_me_gusta() == ({"tacos_lentejas", "atun_mexicana"}, {"huevo"}), str(_s.envios))
_s.envios.clear()
mnu.fijar_no_me_gusta({"tacos_lentejas", "atun_mexicana"}, {"huevo"})
check("sin cambios no se manda nada", _s.envios == [])
mnu._api = _api_real
mnu.NO_ME_GUSTA_LOCAL.unlink()

print("\n== Productos reales y lista por tienda ==")
import productos_mx as pmx  # noqa: E402
check("cada alimento tiene productos con precio (menos la proteina en polvo)",
      all(pmx.con_precio(a) for a in alx.ALIMENTOS if a != "proteina_polvo"),
      str([a for a in alx.ALIMENTOS if a != "proteina_polvo" and not pmx.con_precio(a)]))
check("productos bien formados: tienda conocida, contenido y rendimiento validos",
      all(p.tienda in pmx.TIENDAS and p.g > 0 and 0 < p.rinde <= 1 and (p.precio is None or p.precio > 0)
          and (not p.granel or p.paso > 0) for ps in pmx.PRODUCTOS.values() for p in ps))
check("el precio de referencia sale del producto mas barato por kg de lo que se come",
      alx.precio_referencia()["frijol"] == round(min(pmx.precio_kg(p) for p in pmx.con_precio("frijol")), 2))
h = pmx.elegir("huevo", 20 * 50, 20 * 50)[0]
check("huevo para 20 a la semana: la caja de 30, no la de 90 (se echaria a perder)",
      h["producto"].g == 1500 and h["n"] == 1, h["producto"].nombre)
f = pmx.elegir("frijol", 1000, 1000)[0]
check("frijol (dura meses): la bolsa grande que sale mas barata por kg", f["producto"].g >= 2200, f["producto"].nombre)
g = pmx.compra(pmx.PRODUCTOS["jitomate"][0], 600, 600, "jitomate")
check("a granel se pide en pasos de 250 g (y cuenta lo que no se come)",
      g["g_compra"] % 250 == 0 and g["g_compra"] * 0.95 >= 600, str(g["g_compra"]))
lista = m0["lista"]
check("cada fila de la lista dice tienda, que comprar y cuanto pagas",
      all(x["tienda"] in pmx.TIENDAS and x["compra"] and x["costo"] > 0 for x in lista))
check("lo que pagas (paquetes enteros) es al menos lo que comes, y se dice cuanto queda en despensa",
      m0["costo_caja"] >= m0["costo_semana"] * 0.9 and 0 <= m0["despensa"] <= m0["costo_caja"],
      f"{m0['costo_caja']} vs {m0['costo_semana']}")
solo = mnu.lista_super(m0["dias"], None, 1.0, {"walmart"})
check("si solo compras en Walmart, la lista no manda a otra tienda",
      all(x["tienda"] in ("walmart", "otra") for x in solo))
check("la lista va ordenada por tienda (mercado, tortilleria, 3B, Walmart, Chedraui, Sam's)",
      [pmx.ORDEN_TIENDAS.index(x["tienda"]) for x in lista if x["tienda"] in pmx.TIENDAS]
      == sorted(pmx.ORDEN_TIENDAS.index(x["tienda"]) for x in lista if x["tienda"] in pmx.TIENDAS))
check("la app recibe los productos de cada alimento para rehacer la lista",
      all(m0["alimentos"][x["id"]]["productos"] for x in lista if x["id"] != "proteina_polvo"))

print("\n== La comida se cocina para 2 dias (sobras) ==")
d = m0["dias"]
com = lambda i: next(c for c in d[i]["comidas"] if c["tiempo"] == "comida")  # noqa: E731
check("martes, jueves y sabado comen lo que se cocino lunes, miercoles y viernes (misma porcion)",
      all(com(i)["receta"] == com(i - 1)["receta"] and [x["g"] for x in com(i)["ingredientes"]]
          == [x["g"] for x in com(i - 1)["ingredientes"]] and com(i)["sobras"]["de"] == d[i - 1]["fecha"]
          for i in (1, 3, 5)))
check("los dias de cocina dicen que rinde para 2 y solo usan comidas que aguantan",
      all(com(i).get("rinde") == 2 and "olla" in rcx.POR_ID[com(i)["receta"]].tags for i in (0, 2, 4)))
check("Cambiar en las sobras ofrece lo mismo que el dia en que se cocino",
      all([a["receta"] for a in com(i)["alternativas"]] == [a["receta"] for a in com(i - 1)["alternativas"]]
          for i in (1, 3, 5)))
check("la cocina dice que hacer cada dia de cocina (x 2 porciones)",
      sum(1 for t in m0["cocina"] if any("× 2 porciones" in x["texto"] for x in t["tareas"])) == 3,
      str([t["cuando"] for t in m0["cocina"]]))
sin_sobras = mnu.generar_menu({**BASE, "menu_sobras": False}, LUN)
check("sin sobras (menu_sobras: false) cada dia trae su comida", not any(c.get("sobras") for x in sin_sobras["dias"]
                                                                          for c in x["comidas"]))
fams = [mnu.familia(rcx.POR_ID[com(i)["receta"]]) for i in (0, 2, 4, 6)]
check("las comidas de la semana varian la carne: pollo 2 veces como mucho y al menos una de res o cerdo",
      fams.count("pollo") <= 2 and {"res", "cerdo"} & set(fams), str(fams))
check("Cambiar en la comida ofrece otras carnes (no 3 de pollo)",
      len({mnu.familia(rcx.POR_ID[a["receta"]]) for a in com(0)["alternativas"]}) >= 3)
check("comida de casa: el menu mexicano no pone tofu, pudin de chia ni hummus",
      not {c["receta"] for x in d for c in x["comidas"] for c in [c, *c.get("alternativas", [])]} & rcx.POCO_COMUNES)

print("\n== Colaciones: muchas y sencillas ==")
cols = [r for r in rcx.RECETAS if r.tiempo == "colacion"]
check("70+ colaciones, 30+ con proteina (17 g o mas)", len(cols) >= 70
      and sum(sum(alx.ALIMENTOS[a].prot * g / 100 for a, g in r.ingredientes) >= 17 for r in cols) >= 30, str(len(cols)))
check("cada dia la colacion trae 10+ opciones para cambiar, todas con tu proteina",
      all(len(c["alternativas"]) >= 10 and all(a["prot"] >= min(0.24 * 73, 20) * 0.97 - 0.01 for a in c["alternativas"])
          for x in d for c in x["comidas"] if c["tiempo"] == "colacion"),
      str([len(c["alternativas"]) for x in d for c in x["comidas"] if c["tiempo"] == "colacion"]))
check("sin la 4.a toma (definicion) tambien hay colaciones ligeras: fruta, jicama, palomitas",
      any(alx.ALIMENTOS[i["id"]].grupo == "verduras_frutas" or i["id"] == "palomitas"
          for x in sac["dias"] for c in x["comidas"] if c["tiempo"] == "colacion"
          for a in [c, *c["alternativas"]] for i in a["ingredientes"]))

print("\n== Paso a paso y recetas nuevas ==")
principales = [r for r in rcx.RECETAS if r.tiempo != "colacion"]
check("75+ opciones por tiempo (desayuno, comida y cena)",
      all(n >= 75 for n in collections.Counter(r.tiempo for r in principales).values()),
      str(collections.Counter(r.tiempo for r in principales)))
check("cada desayuno, comida y cena trae su paso a paso (2+ pasos)", all(len(r.pasos) >= 2 for r in principales),
      str([r.id for r in principales if len(r.pasos) < 2][:5]))
import pasos_mx as pmx2  # noqa: E402
check("no hay pasos de recetas que no existen", set(pmx2.PASOS) <= set(rcx.POR_ID))
check("el menu lleva el paso a paso de cada comida (y de sus opciones)",
      all(c["pasos"] for d in m0["dias"] for c in d["comidas"] if c["tiempo"] != "colacion")
      and all(a["pasos"] for d in m0["dias"] for c in d["comidas"] if c["tiempo"] != "colacion"
              for a in c.get("alternativas", [])))

print("\n== Dietas nuevas: vegetariana, flexitariana, baja en carbos y control de glucosa ==")
check("cada dieta dice para que sirve", set(mnu.PARA_QUE) == set(mnu.DIETAS))
_dt = {k: mnu.generar_menu({**BASE, "menu_dieta": k}, LUN) for k in ("vegetariana", "flexitariana", "baja_carbos",
                                                                      "glucosa")}
for k, _m in _dt.items():
    check(f"{k}: todas sus reglas se cumplen (o el menu avisa que dia no se pudo)",
          all(r["ok"] is not False for r in _m["dieta"]["cumple"]) or bool(_m["avisos"]),
          str([(r["regla"], r["valor"]) for r in _m["dieta"]["cumple"] if r["ok"] is False]))
check("vegetariana: ni carne ni pescado (tampoco en Cambiar)",
      not (mnu.CARNE | mnu.PESCADO) & {i["id"] for d in _dt["vegetariana"]["dias"] for c in d["comidas"]
                                       for x in [c, *c.get("alternativas", [])] for i in x["ingredientes"]})
check("flexitariana: carne en comida o cena 5 veces por semana como mucho",
      sum(1 for d in _dt["flexitariana"]["dias"] for c in d["comidas"] if c["tiempo"] in ("comida", "cena")
          and any(i["id"] in mnu.CARNE for i in c["ingredientes"])) <= 5)
_bc = _dt["baja_carbos"]
check("baja en carbos: <= 30 % de las kcal de carbohidratos y mucho menos que la mexicana",
      sum(d["carb"] * 4 for d in _bc["dias"]) <= 0.305 * sum(d["kcal"] for d in _bc["dias"])
      and _bc["carb_prom"] < m0["carb_prom"] - 60, f"{_bc['carb_prom']} vs {m0['carb_prom']}")
_gl = _dt["glucosa"]
check("control de glucosa: integrales (nada de arroz blanco, pasta blanca, bolillo ni cereal)",
      not {"arroz", "pasta", "bolillo", "cereal", "tortilla_harina"} & set(ids(_gl)))
check("control de glucosa: fibra >= 14 g por 1,000 kcal y carbohidratos <= 45 %",
      sum(d["fibra"] for d in _gl["dias"]) * 1000 >= 14 * sum(d["kcal"] for d in _gl["dias"])
      and sum(d["carb"] * 4 for d in _gl["dias"]) <= 0.455 * sum(d["kcal"] for d in _gl["dias"]))

print("\n== Refri, comidas libres y menu rehecho a media semana ==")
_CB = {"enfoque": "recomposicion", "peso_corporal": 75}
_mr = mnu.generar_menu({**_CB, "menu_refrigerador": ["espinaca", "requeson", "papa"]}, LUN)
_m0 = mnu.generar_menu(_CB, LUN)
_usa = lambda m, a: sum(a in {i["id"] for i in c["ingredientes"]} for d in m["dias"] for c in d["comidas"])
check("lo que tienes en el refri sale mas veces que sin pedirlo",
      sum(_usa(_mr, a) for a in ("espinaca", "requeson", "papa")) > sum(_usa(_m0, a) for a in ("espinaca", "requeson", "papa")),
      str([(a, _usa(_m0, a), _usa(_mr, a)) for a in ("espinaca", "requeson", "papa")]))
check("el refri no rompe tus calorias ni tu proteina",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.08 and d["prot"] >= _mr["meta"]["proteina_min"] - 1 for d in _mr["dias"]))
_ml = mnu.generar_menu({**_CB, "menu_comidas_libres": ["6:cena", "7:comida", "1:comida", "7:cena", "9:cena", "x"]}, LUN)
_lib = [(d["dia"], c["tiempo"]) for d in _ml["dias"] for c in d["comidas"] if c.get("libre")]
check("comidas libres: una por dia y lo mal escrito se ignora", _lib == [(1, "comida"), (6, "cena"), (7, "comida")], str(_lib))
check("el dia de la comida libre sigue cuadrando con tus calorias",
      all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.08 for d in _ml["dias"]), str([(d["kcal"], d["kcal_meta"]) for d in _ml["dias"]]))
check("si el lunes comes fuera, el martes no hay 'sobras del lunes'",
      not any(c.get("sobras") for c in _ml["dias"][1]["comidas"]) and not any(c.get("rinde") for c in _ml["dias"][0]["comidas"]))
check("DASH con comida libre avisa del sodio",
      any("sodio" in a for a in mnu.generar_menu({**_CB, "menu_dieta": "dash", "menu_comidas_libres": ["6:cena"]}, LUN)["avisos"]))
_r0 = mnu.recetas_de(_m0)
for _aj in (150, -150):
    _mc = mnu.generar_menu({**_CB, "kcal_ajuste": _aj}, LUN, conservar=_r0)
    _ig = sum(mnu.recetas_de(_mc).get(k) == v for k, v in _r0.items())
    check(f"ajuste de {_aj:+d} kcal: conserva tus recetas (80 %+) y cambia las porciones",
          _ig >= 0.8 * len(_r0) and all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.08 for d in _mc["dias"]), f"{_ig}/{len(_r0)}")
    check(f"...y las kcal se mueven hacia la meta nueva ({_aj:+d}), a menos de 4 %",
          (_mc["kcal_prom"] - _m0["kcal_prom"]) * _aj > 0 and abs(_mc["kcal_prom"] - _mc["meta"]["kcal"]) <= 0.04 * _mc["meta"]["kcal"],
          f"{_m0['kcal_prom']} -> {_mc['kcal_prom']} (meta {_mc['meta']['kcal']})")

print("\n== Barrido: 4 enfoques x 3 pesos x 7 dietas (x 3 enfasis en las 3 de siempre) ==")
errores, sin_aviso = [], []
for enf in ("recomposicion", "volumen", "fuerza", "definicion"):
    for peso in (55, 75, 95):
        for dieta in mnu.DIETAS:
            for e in (("equilibrado", "proteina", "carbohidratos") if dieta in ("mexicana", "dash", "mediterranea")
                      else ("equilibrado",)):
                cfg = {"enfoque": enf, "peso_corporal": peso, "menu_dieta": dieta, "menu_enfasis": e}
                try:
                    m = mnu.generar_menu(cfg, LUN)
                except ValueError as ex:
                    errores.append((enf, peso, dieta, e, str(ex)))
                    continue
                falla = [r for r in m["dieta"]["cumple"] if r["ok"] is False]
                if falla and not m["avisos"]:
                    sin_aviso.append((enf, peso, dieta, e, [r["regla"] for r in falla]))
check("ningun perfil se queda sin menu", not errores, str(errores[:3]))
check("si una regla de la dieta no se cumple, el menu lo avisa", not sin_aviso, str(sin_aviso[:3]))

print()
print("RESULTADO:", "todas las pruebas pasaron." if not FALLAS else f"{len(FALLAS)} pruebas FALLARON: {FALLAS}")
sys.exit(1 if FALLAS else 0)
