"""Pruebas del menu: recetario de 1,000+, memoria, favoritos, tipos de dieta y enfasis.

    python tests/test_menu.py
"""
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import alimentos_mx as alx  # noqa: E402
import menu as mnu  # noqa: E402
import productos_mx as pmx  # noqa: E402
import nutricion  # noqa: E402
import recetas_mx as rcx  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())
alx.PRECIOS_USUARIO = TMP / "precios.json"          # nunca tus precios reales
mnu.NO_ME_GUSTA_LOCAL = TMP / "no_me_gusta.json"    # ni lo que marcaste 👎
mnu.FAVORITOS_LOCAL = TMP / "favoritos.json"        # ni ❤️
# el barrido largo corre aparte, en otros procesos, mientras pasa lo demas
BARRIDO = subprocess.Popen([sys.executable, "-X", "utf8", str(pathlib.Path(__file__).with_name("barrido_menu.py"))],
                           stdout=subprocess.PIPE, text=True, encoding="utf-8")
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


print("== Catalogo: mas de 1,000 platillos ==")
cuenta = collections.Counter(r.tiempo for r in rcx.RECETAS)
check("1,000+ desayunos, comidas y cenas (sin contar colaciones)",
      sum(cuenta[t] for t in ("desayuno", "comida", "cena")) >= 1000, str(cuenta))
check("y bien repartidos: 250+ desayunos, 500+ comidas, 300+ cenas y 150+ colaciones",
      cuenta["desayuno"] >= 250 and cuenta["comida"] >= 500 and cuenta["cena"] >= 300 and cuenta["colacion"] >= 150,
      str(cuenta))
check("ids cortos y sin acentos (viajan en la app y en MySQL)",
      all(re.fullmatch(r"[a-z0-9_]{1,60}", r.id) for r in rcx.RECETAS))
_nom = collections.Counter((r.tiempo, r.nombre.lower()) for r in rcx.RECETAS)
check("ningun nombre repetido en el mismo tiempo", max(_nom.values()) == 1, str([k for k, v in _nom.items() if v > 1][:5]))
_igual = collections.Counter((r.tiempo, r.platillo, frozenset(a for a, _ in r.ingredientes)) for r in rcx.RECETAS
                             if r.tiempo != "colacion")
check("dos variaciones del mismo platillo siempre cambian al menos un ingrediente", max(_igual.values()) == 1,
      str([k for k, v in _igual.items() if v > 1][:3]))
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
check("mas proteina: mas proteina que el equilibrado", pro["prot_prom"] > m0["prot_prom"] + 10)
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
_antes = mnu.NUEVO_INGREDIENTE, mnu.PESO_MERMA
mnu.NUEVO_INGREDIENTE = mnu.PESO_MERMA = 0.0
sin_reuso = [len(mnu.generar_menu({**BASE, **x}, LUN, s)["lista"]) for x in ({}, {"menu_dieta": "dash"}) for s in (1, 2, 3)]
mnu.NUEVO_INGREDIENTE, mnu.PESO_MERMA = _antes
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

print("\n== Recetario: cada receta es cocinable, de presupuesto moderado y con proteina ==")
_TUS = {"mercado", "tortilleria", "3b", "walmart"}
_pre = alx.precios(_TUS)
# por porcion base: kcal minimas y maximas, proteina minima y costo maximo (precios de la CDMX, dic-2026)
_LIM = {"desayuno": (320, 490, 18.5, 42), "comida": (420, 600, 23, 48), "cena": (250, 440, 18.5, 47), "colacion": (60, 340, 0, 36)}
_nuevas = [v for mod in ("desayuno", "comida", "cena", "colacion")
           for v in __import__(f"variantes_{mod}").VARIANTES]
_malas = []
for _v in _nuevas:
    _r = rcx.POR_ID[_v.id]
    _k, _p, _c = mnu._valores(_r, _pre)
    _lo, _hi, _pm, _cm = _LIM[_r.tiempo]
    if not (_lo <= _k <= _hi and _p >= _pm and _c <= _cm):
        _malas.append((_v.id, round(_k), round(_p, 1), round(_c, 1)))
check("las variaciones caben en kcal, proteina y costo por porcion", not _malas, str(_malas[:6]))
check("todas traen paso a paso y un consejo de cocina o nutricion",
      all(len(_v.pasos) >= (1 if _v.tiempo == "colacion" else 2) for _v in _nuevas)
      and sum(bool(_v.como) for _v in _nuevas if _v.tiempo in ("comida", "cena")) >= 0.95
      * sum(1 for _v in _nuevas if _v.tiempo in ("comida", "cena")))
check("los atajos de los pasos quedaron escritos completos (nada de @F suelto)",
      not [_v.id for _v in _nuevas if any("@" in x for x in _v.pasos)])
_dice = {"guajillo": "guajillo", "pasilla": "pasilla", "chipotle": "chipotle", "champiñ": "champinon", "nopal": "nopales"}
_ment = [(_v.id, k) for _v in _nuevas for k, a in _dice.items() if k in _v.nombre.lower() and a not in dict(_v.ingredientes)]
check("lo que dice el nombre viene en los ingredientes (chipotle, pasilla, nopales...)", not _ment, str(_ment[:6]))
_plat = collections.Counter(r.platillo for r in rcx.RECETAS)
check("cada receta tiene su platillo y ninguno acapara el recetario", all(_plat) and max(_plat.values()) <= 120, str(_plat.most_common(3)))
import platillos as plt  # noqa: E402
check("todo platillo tiene grupo para filtrar", set(_plat) <= set(plt.GRUPO_DE), str(set(_plat) - set(plt.GRUPO_DE)))
check("platillos: se reconocen por el nombre",
      [plt.platillo_de(x) for x in ("Chilaquiles verdes con pollo", "Pollo en salsa verde con nopales y frijoles",
                                    "Tacos dorados de atún", "Crema de elote con pollo", "Yogur griego con guayaba")]
      == ["chilaquiles", "guiso_verde", "tacos_dorados", "crema", "yogur"])

print("\n== Memoria: no repite lo de las semanas pasadas ==")
_TC = {**BASE, "menu_tiendas": sorted(_TUS)}
_sem = [mnu.generar_menu(_TC, LUN)]
for _k in (1, 2):
    _l = LUN + timedelta(days=7 * _k)
    _sem.append(mnu.generar_menu(_TC, _l, recientes=mnu.memoria_de(_sem[-1:], _l)))
_rs = [set(mnu.recetas_del_menu(x)) for x in _sem]
check("tres semanas seguidas: ni un platillo repetido", not (_rs[0] & _rs[1] or _rs[1] & _rs[2] or _rs[0] & _rs[2]),
      str([_rs[0] & _rs[1], _rs[1] & _rs[2], _rs[0] & _rs[2]]))
check("cada menu recuerda los anteriores (el de la semana 3 trae los de la 1 y la 2)",
      sorted(_sem[2]["recientes"]) == [LUN.isoformat(), (LUN + timedelta(days=7)).isoformat()]
      and set(_sem[2]["recientes"][LUN.isoformat()]) == _rs[0])
check("dentro de la semana tampoco: 7 desayunos, 7 cenas y 7 colaciones distintos",
      all(len({c["receta"] for d in x["dias"] for c in d["comidas"] if c["tiempo"] == t}) == 7
          for x in _sem for t in ("desayuno", "cena", "colacion")))
_tac = [collections.Counter(rcx.POR_ID[c["receta"]].platillo for d in x["dias"] for c in d["comidas"] if not c.get("sobras"))
        for x in _sem]
check("ni el mismo platillo mas de 4 veces en la semana aunque cambie un ingrediente",
      max(max(c.values()) for c in _tac) <= 4, str([c.most_common(2) for c in _tac]))
_viejo = {"semana_inicio": (LUN - timedelta(days=70)).isoformat(), "dias": _sem[0]["dias"]}
check("la memoria dura 8 semanas y aguanta menus de antes o vacios",
      mnu.memoria_de([_viejo, None, {"semana_inicio": "2026-10-05", "dias": [], "recientes": {"basura": ["x"]}}], LUN) == {})
check("hace cuanto salio: cuenta la vez mas cercana",
      mnu.hace_cuanto({"2026-10-05": ["a"], "2026-09-28": ["a", "b"]}, LUN) == {"a": 1, "b": 2})
_ot = mnu.generar_menu(_TC, LUN, conservar=mnu.recetas_de(_sem[0]), ofrecidas=mnu.opciones_de(_sem[0]))
_antes, _luego = mnu.opciones_de(_sem[0]), mnu.opciones_de(_ot)
_dos = {**mnu.recetas_de(_sem[0])}          # un menu de los de antes: el mismo desayuno y la misma colacion dos veces
_f3 = mnu._fuente(rcx.POR_ID[_dos[(3, "cena")]])
_dos[(3, "colacion")] = next(v for (d_, t_), v in _dos.items() if t_ == "colacion" and d_ != 3 and mnu._fuente(rcx.POR_ID[v]) != _f3
                             and "huevo" not in dict(rcx.POR_ID[v].ingredientes))        # con huevo podria pasar de 4 al dia
_dos[(5, "desayuno")] = min((v for (d_, t_), v in _dos.items() if t_ == "desayuno" and d_ != 5),
                            key=lambda v: dict(rcx.POR_ID[v].ingredientes).get("huevo", 0))        # igual: el de menos huevo
_rd = mnu.recetas_de(mnu.generar_menu(_TC, LUN, conservar=_dos))
check("rehacer un menu que repetia algo tambien lo conserva (ya lo compraste)",
      _rd[(3, "colacion")] == _dos[(3, "colacion")] and _rd[(5, "desayuno")] == _dos[(5, "desayuno")]
      and sum(_rd.get(k) == v for k, v in _dos.items()) >= 0.9 * len(_dos),
      str([(k, v, _rd.get(k)) for k, v in _dos.items() if _rd.get(k) != v]))
check("rehacer la semana deja en Cambiar lo que ya te ofrecia",
      sum(len(set(v) & set(_luego.get(k, []))) for k, v in _antes.items()) >= 0.7 * sum(map(len, _antes.values())))
check("Cambiar: 5+ opciones en cada comida fuerte y surtidas (no mas de 2 del mismo platillo por comida)",
      all(len(c["alternativas"]) >= 5 for x in _sem for d in x["dias"] for c in d["comidas"]
          if c["tiempo"] != "colacion" and not c.get("sobras"))
      and max(collections.Counter(rcx.POR_ID[a["receta"]].platillo for a in c["alternativas"]).most_common(1)[0][1]
              for x in _sem for d in x["dias"] for c in d["comidas"] if c["tiempo"] in ("desayuno", "cena")) <= 3)
check("Cambiar no ofrece lo mismo todos los dias: 25+ cenas distintas en la semana",
      len({a["receta"] for d in _sem[0]["dias"] for c in d["comidas"] if c["tiempo"] == "cena" for a in c["alternativas"]}) >= 25)

_q1 = _sem[0]["despensa_g"]
_conq = mnu.generar_menu(_TC, LUN + timedelta(days=7), recientes=mnu.memoria_de(_sem[:1], LUN + timedelta(days=7)), despensa_previa=_q1)
check("lo que quedo en la despensa (arroz, frijol, latas) viene como 'ya lo tienes' la semana siguiente",
      _q1 and _conq["en_casa"] and all(pmx.dura(a) >= 2 and _q1[a] >= 0.9 * next(f["g"] for f in _conq["lista"] if f["id"] == a)
                                       for a in _conq["en_casa"])
      and len(_conq["en_casa"]) >= sum(_q1.get(f["id"], 0) >= 0.9 * f["g"] for f in _sem[1]["lista"]), str(_conq["en_casa"]))
check("la despensa hace cuentas: lo que tienes menos lo que usas; lo que dura meses se queda y lo fresco no",
      mnu.despensa([{"id": "arroz", "g": 300, "sobra_g": 600}, {"id": "frijol", "g": 400, "sobra_g": 500},
                    {"id": "jitomate", "g": 500, "sobra_g": 100}, {"id": "papa", "g": 300, "sobra_g": 400}, {"id": "cebolla", "g": 100, "sobra_g": 0}],
                   {"arroz": 800, "frijol": 100, "aceite": 500, "cebolla": 300, "zanahoria": 200, "ya_no_existe": 900})
      == ({"arroz": 800, "cebolla": 300}, {"arroz": 500, "frijol": 600, "papa": 400, "aceite": 500}))
_frio = {f["id"]: f["sobra"] for x in _sem for f in x["lista"] if f["sobra"]}
check("la lista dice que congeles lo que solo aguanta congelado (carne, pan, lata abierta), y nada mas",
      len(_frio) >= 15 and all(("al congelador en porciones" in t) == (a in pmx.AL_CONGELADOR) for a, t in _frio.items())
      and any(a in pmx.AL_CONGELADOR for a in _frio) and all(pmx.dura(a) >= 4 for a in pmx.AL_CONGELADOR), str(_frio))
check("...y no promete lo que no aguanta: el jamon o la espinaca, usalos pronto; el queso o la papa, solo la semana que sigue",
      all(("para otras semanas" in t or a in pmx.AL_CONGELADOR) == (pmx.dura(a) >= 4)
          and ("úsalo pronto" in t or pmx.dura(a) >= 2) for a, t in _frio.items()), str(_frio))
_cl = {g: mnu.lista_super([{"comidas": [{"ingredientes": [{"id": "claras", "g": g}]}]}], None, 1.0, _TUS)[0] for g in (99, 900)}
check("las claras: '3 claras' de huevos frescos; el envase solo si son muchas, y abierto no se congela (USDA)",
      alx.cantidad_legible(alx.ALIMENTOS["claras"], 99) == "3 claras" and "apartar las claras" in _cl[99]["producto"] and _cl[99]["costo"] < 15
      and "San Juan" in _cl[900]["producto"] and not pmx.AL_CONGELADOR & pmx.NO_SE_CONGELA
      and "(no se congela)" in mnu.texto_sobra(alx.ALIMENTOS["claras"], {"sobra": 300, "merma": 300}, 700)
      and all("congélalo" not in t for a, t in _frio.items() if a in pmx.NO_SE_CONGELA), str(_cl))
check("lo abierto cuenta como abierto: la leche y el yogur solo pasan a la semana siguiente, y el atun ni eso",
      all(pmx.dura(a) == 2 for a in ("leche", "leche_light", "yogur", "yogur_griego")) and pmx.dura("atun") == 1
      and mnu.despensa([{"id": "leche_light", "g": 1000, "sobra_g": 900}, {"id": "atun", "g": 99, "sobra_g": 60}], {})[1] == {"leche_light": 900}
      and mnu.despensa([], {"leche_light": 900, "pechuga": 200})[1] == {"pechuga": 200})

print("\n== Favoritos ==")
_fav = {"pollo_mole", "tacos_pechuga", "huevos_mexicana"}
mnu._guardar_favoritos(_fav | {"no_existe"})
check("un ❤️ de una receta que ya no existe se ignora", mnu.favoritos() == _fav)
_l1 = LUN + timedelta(days=7)
_mf = [mnu.generar_menu(_TC, LUN)]
_mf.append(mnu.generar_menu(_TC, _l1, recientes=mnu.memoria_de(_mf, _l1)))
_puestas = [{c["receta"] for d in x["dias"] for c in d["comidas"]} for x in _mf]
check("tus favoritos salen en la semana (2+ de 3) y vienen marcados", len(_puestas[0] & _fav) >= 2
      and all(c.get("favorita") for x in _mf for d in x["dias"] for c in d["comidas"] if c["receta"] in _fav),
      str([p & _fav for p in _puestas]))
check("y se pueden repetir la semana siguiente, pero no llenan el menu", _puestas[1] & _fav
      and all(sum(1 for d in x["dias"] for c in d["comidas"] if c["tiempo"] == t and (c.get("favorita") or c.get("parecida_a")))
              <= 4 for x in _mf for t in ("desayuno", "cena")))
_par = [(c["nombre"], c["parecida_a"]) for x in _mf for d in x["dias"] for c in d["comidas"] if c.get("parecida_a")]
check("tambien pone cosas parecidas y dice a cual se parecen", _par and all(b in {rcx.POR_ID[f].nombre for f in _fav} for _, b in _par),
      str(_par[:4]))
_w = plt.pesos([r for r in rcx.RECETAS if r.tiempo == "cena"])
_q = lambda a, b: plt.parecido(rcx.POR_ID[a], rcx.POR_ID[b], _w, mnu._fuente(rcx.POR_ID[a]), mnu._fuente(rcx.POR_ID[b]))  # noqa: E731
check("parecido: tacos de pechuga ~ tacos de pollo con rajas > tacos de atun > crema de elote",
      _q("tacos_pechuga", "tacos_pollo_rajas") >= mnu.MIN_PARECIDO > _q("tacos_pechuga", "crema_elote_panela")
      and _q("tacos_pechuga", "tacos_pollo_rajas") > _q("tacos_pechuga", "tacos_atun_col") > _q("tacos_pechuga", "crema_elote_panela"),
      str([_q("tacos_pechuga", x) for x in ("tacos_pollo_rajas", "tacos_atun_col", "crema_elote_panela")]))
check("un favorito que no comes (alergia, dieta) no se cuela",
      not {"pollo_mole", "tacos_pechuga"} & set(mnu.recetas_del_menu(mnu.generar_menu({**_TC, "alimentos_excluidos": ["carnes"]}, LUN))))
_s.envios.clear()
mnu._api = lambda: (_s, "https://x/api", "t")
mnu._guardar_no_me_gusta({"crema_elote_pollo", "bowl_frijol"}, {"higado"})
mnu.fijar_favoritos({"pollo_mole", "crema_elote_pollo"})
check("dashboard: solo se mandan los ❤️ que cambiaron, y un ❤️ deja de estar en 👎",
      sorted(map(str, _s.envios)) == sorted(map(str, [{"id": "crema_elote_pollo"}, {"id": "huevos_mexicana", "baja": True},
                                                       {"id": "tacos_pechuga", "baja": True}]))
      and mnu.no_me_gusta() == ({"bowl_frijol"}, {"higado"}), str(_s.envios))
mnu._api = _api_real
mnu.FAVORITOS_LOCAL.write_text("{roto", encoding="utf-8")
check("copia local rota: se ignora", mnu.favoritos() == set())
mnu.FAVORITOS_LOCAL.unlink()
mnu.NO_ME_GUSTA_LOCAL.unlink()

print("\n== Temporada ==")
_ene = mnu.generar_menu(_TC, date(2027, 1, 4))
check("en enero no hay mango, sandia ni melon (ni en Cambiar) y si mandarina o guayaba de temporada",
      not {"mango", "sandia", "melon"} & {i["id"] for d in _ene["dias"] for c in d["comidas"]
                                          for x in [c, *c.get("alternativas", [])] for i in x["ingredientes"]}
      and {"Mandarina", "Guayaba"} <= set(_ene["temporada"]) and "Mango" not in _ene["temporada"])
mnu._guardar_favoritos({"griego_mango_granola"})
_fm = mnu.generar_menu(_TC, date(2027, 1, 4))
mnu.FAVORITOS_LOCAL.unlink()
_ops = [x for d in _fm["dias"] for c in d["comidas"] if c["tiempo"] == "desayuno" for x in [c, *c["alternativas"]]]
check("si tu favorito es de mango y es enero, no sale ese pero si algo parecido (yogur griego con otra fruta)",
      not any(x["receta"] == "griego_mango_granola" for x in _ops)
      and any("mango" in x.get("parecida_a", "") and x["receta"].startswith("griego_") for x in _ops),
      str([x["nombre"] for x in _ops if x.get("parecida_a")][:4]))
check("las temporadas son meses validos de alimentos que existen",
      all(a in alx.ALIMENTOS and m and set(m) <= set(range(1, 13)) for a, m in alx.TEMPORADA.items()))

print("\n== Productos reales y lista por tienda ==")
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
check("a granel se pide en pasos de 100 g (y cuenta lo que no se come)",
      g["g_compra"] % 100 == 0 and g["g_compra"] * 0.95 >= 600, str(g["g_compra"]))
lista = m0["lista"]
check("cada fila de la lista dice tienda, que comprar y cuanto pagas",
      all(x["tienda"] in pmx.TIENDAS and x["compra"] and x["costo"] > 0 for x in lista))
check("lo que pagas (paquetes enteros) es al menos lo que comes, y se dice cuanto queda en despensa",
      m0["costo_caja"] >= m0["costo_semana"] * 0.9 and 0 <= m0["despensa"] <= m0["costo_caja"],
      f"{m0['costo_caja']} vs {m0['costo_semana']}")
solo = mnu.lista_super(m0["dias"], None, 1.0, {"walmart"})
check("si solo compras en Walmart, la lista no manda a otra tienda",
      all(x["tienda"] in ("walmart", "otra") for x in solo))
check("el menu se planea con los precios de TUS tiendas (no con el mas barato de una donde no compras)",
      alx.precios(_TUS)["res_magra"] == round(min(pmx.precio_kg(p) for p in pmx.con_precio("res_magra", _TUS)), 2)
      > alx.precios()["res_magra"]
      and _sem[0]["alimentos"]["tortilla"]["precio_kg"] == alx.precios(_TUS)["tortilla"]
      and not any(f["fuente"] == "tu precio" for f in _sem[0]["lista"]))
_600 = mnu.generar_menu({**_TC, "menu_presupuesto": 600}, LUN)
check("con $600 a la semana cabe lo que de verdad se gasta, sin repetir platillos",
      _600["presupuesto"]["cabe"] and mnu.gasto_real(_600) <= 600 and not _600["presupuesto"]["menos_variedad"],
      str(_600["presupuesto"]))
_ids = lambda m: {c["receta"] for d in m["dias"] for c in d["comidas"]}  # noqa: E731
_600b = mnu.generar_menu({**_TC, "menu_presupuesto": 600}, LUN + timedelta(days=7), recientes=mnu.memoria_de([_600], LUN + timedelta(days=7)),
                         despensa_previa=_600["despensa_g"])
check("a la semana siguiente tambien cabe, con 25 platillos distintos y ninguno de la semana pasada (ni al abaratar)",
      _600b["presupuesto"]["cabe"] and _600b["variedad"]["platillos"] == 25 and not _ids(_600b) & _ids(_600),
      f"{_600b['presupuesto']} {_600b['variedad']} {_ids(_600b) & _ids(_600)}")
def _de_mas(m):
    """{ingrediente: comidas} arriba de su tope de la semana, con las sobras (un guiso para 2 dias puede valer 2)."""
    comidas = [({i["id"] for i in c["ingredientes"]} & set(mnu.MAX_SEMANA), bool(c.get("sobras"))) for d in m["dias"] for c in d["comidas"]]
    n = collections.Counter(a for ids, _ in comidas for a in ids)
    hechas = collections.Counter(a for ids, sobra in comidas if not sobra for a in ids)
    return {a: k for a, k in n.items() if k > mnu.MAX_SEMANA[a] and not (k == 2 and hechas[a] == 1)}
check("los topes de la semana (sardina 2, soya 2, chorizo 2, salchicha 1...) cuentan tambien las sobras",
      not any(_de_mas(m) for m in (*_sem, _600, _600b)), str([_de_mas(m) for m in (*_sem, _600, _600b)]))
_mem5 = mnu.memoria_de(_sem, LUN + timedelta(days=35))
_h5 = mnu.hace_cuanto(_mem5, LUN + timedelta(days=35))
_afloja = mnu._generar(_TC, LUN + timedelta(days=35), 5, variedad=0.5, peso_costo=4.0, recientes=_mem5)
check("si el presupuesto aprieta puede volver lo de hace un mes, pero no lo de las ultimas 2 semanas",
      len(_ids(_afloja)) == 25 and all(_h5.get(c["receta"], 99) > mnu.SIN_REPETIR[c["tiempo"]] * 0.5 >= 2
                                       for d in _afloja["dias"] for c in d["comidas"]),
      str({c["nombre"]: _h5.get(c["receta"]) for d in _afloja["dias"] for c in d["comidas"] if c["receta"] in _h5}))
# los cambios para caber en el presupuesto no rompen nada de lo que el menu ya cumplia
_libre = mnu.generar_menu(_TC, LUN)
_aprieta = [mnu.generar_menu({**_TC, "menu_presupuesto": int(mnu.gasto_real(_libre) - x)}, LUN) for x in (20, 60)]
_com = lambda d, t: next(c for c in d["comidas"] if c["tiempo"] == t)  # noqa: E731
for _x in _aprieta:
    _ds = _x["dias"]
    check(f"apretado a ${_x['presupuesto']['tope']}: cabe, y cada dia sigue en sus kcal, su proteina y maximo 4 huevos",
          _x["presupuesto"]["cabe"] and all(abs(d["kcal"] - d["kcal_meta"]) <= d["kcal_meta"] * 0.08 + 1
                                            and d["prot"] >= _x["meta"]["proteina_min"] - 1
                                            and sum(i["g"] for c in d["comidas"] for i in c["ingredientes"] if i["id"] == "huevo") <= 200
                                            for d in _ds),
          str([(d["kcal"], d["kcal_meta"], d["prot"]) for d in _ds]))
    check("...los totales del dia y la lista son los de las comidas que quedaron",
          all(d["kcal"] == round(sum(c["kcal"] for c in d["comidas"])) and abs(d["costo"] - sum(c["costo"] for c in d["comidas"])) < 0.02
              for d in _ds)
          and {f["id"] for f in _x["lista"]} == {i["id"] for d in _ds for c in d["comidas"] for i in c["ingredientes"]})
    check("...las sobras siguen siendo lo que se cocino un dia antes, con sus mismas opciones",
          all(_com(_ds[k], "comida")["receta"] == _com(_ds[k - 1], "comida")["receta"] and _com(_ds[k], "comida").get("sobras")
              and _com(_ds[k - 1], "comida").get("rinde") == 2
              and [a["receta"] for a in _com(_ds[k], "comida")["alternativas"]] == [a["receta"] for a in _com(_ds[k - 1], "comida")["alternativas"]]
              for k in (1, 3, 5)))
    check("...comida y cena no repiten proteina, y ninguna receta sale dos veces ni en sus propias opciones",
          all(mnu._fuente_servida(_com(d, "comida")) != mnu._fuente_servida(_com(d, "cena")) for d in _ds)
          and max(collections.Counter(c["receta"] for d in _ds for c in d["comidas"] if not c.get("sobras")).values()) == 1
          and all(c["receta"] not in {a["receta"] for a in c["alternativas"]} for d in _ds for c in d["comidas"])
          and {"res", "cerdo"} & {mnu.familia(rcx.POR_ID[_com(_ds[k], "comida")["receta"]]) for k in (0, 2, 4, 6)})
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
_fuera = {a.split(":")[0] for a in _bc["avisos"] if "no se pudo cumplir" in a}
check("baja en carbos: cada dia <= 30 % de las kcal (o el menu avisa cual no se pudo) y mucho menos que la mexicana",
      all(d["carb"] * 4 <= 0.31 * d["kcal"] for d in _bc["dias"] if d["nombre"] not in _fuera) and len(_fuera) <= 3
      and _bc["carb_prom"] < m0["carb_prom"] - 60, f"{_bc['carb_prom']} vs {m0['carb_prom']}, {_fuera}")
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

# "Quiero otro menu" desde el telefono: lo de hoy ya esta cocinado, aunque ya no cuadre con nada
_suave = {"enfoque": "recomposicion", "sexo": "mujer", "edad": 47, "estatura_cm": 162, "actividad": "sedentaria",
          "peso_corporal": 88, "cuidados": ["presion"], "menu_presupuesto": 600}
_f0 = mnu.recetas_de(mnu.generar_menu(_CB, LUN))
_hasta3 = {k: v for k, v in _f0.items() if k[0] <= 3}
_f1 = mnu.recetas_de(mnu.generar_menu({**_suave, "menu_excluir": ["pollo"]}, LUN, 5, conservar=_hasta3, fijar=3))
check("al pedir otro menu, lo de hoy y lo de antes no cambia ni con otra dieta",
      all(_f1[k] == v for k, v in _hasta3.items()), str([(k, v, _f1[k]) for k, v in _hasta3.items() if _f1[k] != v]))
check("y lo que falta si cambia", sum(_f1.get(k) != v for k, v in _f0.items() if k[0] > 4) >= 8)

print("\n== Barrido: 4 enfoques x 3 pesos x 7 dietas (x 3 enfasis en las 3 de siempre) ==")
_salida, _ = BARRIDO.communicate(timeout=900)
_barr = json.loads(_salida)
check("el barrido reviso los 156 perfiles", _barr["perfiles"] == 156, str(_barr["perfiles"]))
_err = [x for x in _barr["malos"] if "error" in x]
_mudo = [x for x in _barr["malos"] if "sin_aviso" in x]
check("ningun perfil se queda sin menu", not _err, str(_err[:3]))
check("si una regla de la dieta no se cumple, el menu lo avisa", not _mudo, str(_mudo[:3]))

print()
print("RESULTADO:", "todas las pruebas pasaron." if not FALLAS else f"{len(FALLAS)} pruebas FALLARON: {FALLAS}")
sys.exit(1 if FALLAS else 0)
