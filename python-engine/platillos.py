"""Que platillo es cada receta y que tanto se parecen dos (para rotar el menu y para tus favoritos).

"Pollo en salsa verde con nopales" y "Cerdo en salsa verde con papas" son el mismo
platillo (guiso_verde) con cambios. Con eso el menu:
  - no pone tres veces lo mismo en la semana aunque cambie un ingrediente,
  - y si marcas ❤️ uno, sabe cuales se le parecen.
El platillo sale del nombre (las 1,300 recetas siguen las mismas formas de decirse).
"""
from __future__ import annotations

import math
import re
import unicodedata
from functools import lru_cache

# (platillo, como se reconoce en el nombre ya sin acentos). Gana la primera que coincide.
REGLAS: list[tuple[str, str]] = [
    ("licuado", r"^(licuado|smoothie)|cafe con leche"),
    ("gelatina", r"^(gelatina|paletas)"),
    ("avena", r"^(avena|atole|pudin)"),
    ("hotcakes", r"^hot cakes|^tortitas de amaranto con platano"),
    ("yogur", r"^dip de yogur"),
    ("queso_con", r"^(panela (con|asada)|requeson|queso cottage|cottage|jamon|pepino con requeson)|^(papaya|melon|pina) con (requeson|queso)"),
    ("pan_frances", r"^pan frances"),
    ("cereal", r"^cereal"),
    ("ceviche", r"ceviche"),
    ("salpicon", r"salpicon"),
    ("tortitas", r"^tortitas|^coliflor rellena de queso en"),
    ("migas", r"^migas"),
    ("chilaquiles", r"chilaquiles"),
    ("enfrijoladas", r"^enfrijoladas"),
    ("entomatadas", r"^entomatadas"),
    ("enmoladas", r"^enmoladas"),
    ("enchiladas", r"^(enchiladas|chalupas)"),
    ("sincronizadas", r"sincronizada|^gringas"),
    ("volcanes", r"^volcanes"),
    ("tacos_dorados", r"^(tacos dorados|flautas)"),
    ("quesadillas", r"^quesadilla|^una quesadilla"),
    ("molletes", r"^(molletes|pan pizza)"),
    ("hamburguesa", r"^hamburguesa"),
    ("torta", r"^(torta|pambazo)"),
    ("sandwich", r"sandwich"),
    ("burritos", r"^(burrito|wrap)"),
    ("nachos", r"^nachos"),
    ("pizza", r"^pizza"),
    ("masa", r"^(sopes|gorditas|tlacoyos|huarache|tlayuda|tostada grande)"),
    ("tostadas", r"^tostada"),
    ("alambre", r"^(alambre|fajitas|discada)"),
    ("esquites", r"^esquite|^elote cocido"),
    ("pozole", r"^pozole"),
    ("mole_de_olla", r"^mole de olla"),
    ("birria_barbacoa", r"birria|barbacoa|cochinita|pibil|chilorio|carnitas"),
    ("tinga", r"^tinga"),
    ("tacos", r"^(tacos?|taquitos)\b"),
    ("crema", r"^crema "),
    ("albondigas", r"^albondigas"),
    ("caldo", r"^(caldo|consome|caldito|carne en su jugo)"),
    ("pasta", r"^(fideo seco|espagueti|pasta|coditos?|codito|tallarines|lasana casera|sopa seca|ensalada de pasta|ensalada de coditos|sopa fria de coditos|ensalada ligera de coditos)"),
    ("lentejas", r"^(sopa (ligera )?de )?lentejas|^lentejas"),
    ("habas", r"^(sopa de )?habas"),
    ("sopa", r"^sopa"),
    ("tazon", r"^(tazon|bowl)"),
    ("arroz", r"^(arroz|moros|morisqueta)"),
    ("frijoles", r"^(frijol|frijolitos|chile con carne)"),
    ("garbanzo", r"^(garbanzo|potaje|hummus)"),
    ("empanizado", r"milanesa|empanizad|croquetas|cordon|trocitos"),
    ("omelette", r"^muffins de huevo"),
    ("rellenos", r"rellen|^rollitos|^brochetas"),
    ("pastel", r"^(pastel|budin|lasana)"),
    ("picadillo", r"^picadillo"),
    ("estofado", r"^estofado"),
    ("omelette", r"^(omelette|tortilla de papa|muffins de huevo)"),
    ("huevos_en_salsa", r"^huevos? (en |a la albanil|ranchero|divorciado|motuleno|ahogado|enfrijolado|cocidos en salsa)"),
    ("huevos_cocidos", r"^(tres |dos )?huevos? cocidos?|^huevos? rellen"),
    ("huevos", r"^(huevos?|claras|revuelto|tofu (a la|revuelto))|^salchichas? a la mexicana con frijoles$"),
    ("yogur", r"yogur griego|^yogur|yogur natural|yogur$|con yogur"),
    ("pan_tostado", r"^pan |pan tostado"),
    ("mole", r"en mole\b|con mole"),
    ("pipian", r"pipian"),
    ("encacahuatado", r"cacahuate con|encacahuatado"),
    ("guiso_verde", r"salsa verde"),
    ("guiso_pasilla", r"pasilla"),
    ("guiso_chipotle", r"chipotle"),
    ("adobo", r"adobo|adobad|colorado|pastor"),
    ("rajas", r"rajas|poblan"),
    ("a_la_mexicana", r"a la mexicana|ranchero|al albanil|veracruzana"),
    ("entomatado", r"entomatad"),
    ("ajillo", r"ajillo|mojo de ajo"),
    ("encebollado", r"encebollad|con cebolla dorada"),
    ("ensalada", r"^ensalada"),
    ("a_la_plancha", r"asad[oa]s?\b|a la plancha|guacamole y nopales|al vapor"),
    ("guiso_rojo", r"salsa roja|en salsa|guajillo|caldillo|en jitomate|con jitomate"),
    ("al_horno", r"horno|empapelad|freidora|rostizad|gratinad|en olla"),
    ("agridulce", r"naranja con|agridulce|mostaza|limon con|con manzana y pure"),
    ("calabacitas", r"^calabacitas?|con calabacita"),
    ("nopales", r"^nopales"),
    ("verduras_guisadas", r"^(champinones|coliflor|brocoli|ejotes|espinacas|col guisada|chayotes?|papas?|rajas|camote|soya|sardinas?|salchichas?|atun|higado|pollo con champinones)\b"),
    ("queso_con", r"^panela"),
    ("proteina_botana", r"^(atun|sardina|pollo con|soya)"),
    ("guiso", r"^(pollo|pechugas?|cerdo|lomo|puerco|bistec|carne|res|pescado|tilapia|filete|camarones|tofu)"),
    ("botana", r"palomitas|pepitas|puno|cacahuates|nueces|almendras|garbanzos|dip"),
    ("fruta", r"."),
]
_REGLAS = [(p, re.compile(r)) for p, r in REGLAS]

# grupos para filtrar el recetario (app y dashboard)
GRUPOS: dict[str, tuple[str, ...]] = {
    "Huevos": ("huevos", "huevos_en_salsa", "huevos_cocidos", "omelette", "migas"),
    "Chilaquiles y enchiladas": ("chilaquiles", "enchiladas", "enfrijoladas", "entomatadas", "enmoladas"),
    "Tacos y antojitos": ("tacos", "tacos_dorados", "tostadas", "quesadillas", "sincronizadas", "volcanes", "masa", "alambre",
                          "nachos", "pizza", "burritos", "esquites"),
    "Pan y tortas": ("torta", "sandwich", "molletes", "hamburguesa", "pan_tostado"),
    "Avena, yogur y licuados": ("avena", "hotcakes", "pan_frances", "cereal", "yogur", "licuado", "gelatina"),
    "Guisos": ("guiso_verde", "guiso_rojo", "guiso_chipotle", "guiso_pasilla", "adobo", "rajas", "a_la_mexicana", "mole",
               "pipian", "encacahuatado", "entomatado", "ajillo", "encebollado", "picadillo", "albondigas", "tortitas",
               "tinga", "birria_barbacoa", "estofado", "agridulce", "calabacitas", "nopales", "verduras_guisadas", "guiso"),
    "Caldos y sopas": ("caldo", "pozole", "mole_de_olla", "sopa", "crema"),
    "Plancha y horno": ("a_la_plancha", "al_horno", "empanizado", "rellenos", "pastel"),
    "Pastas y arroces": ("pasta", "arroz", "tazon"),
    "Frijol, lenteja y garbanzo": ("frijoles", "lentejas", "garbanzo", "habas"),
    "Ensaladas y ceviches": ("ensalada", "ceviche", "salpicon"),
    "Fruta y botana": ("fruta", "queso_con", "proteina_botana", "botana"),
}
GRUPO_DE = {p: g for g, ps in GRUPOS.items() for p in ps}


def sin_acentos(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


@lru_cache(maxsize=None)
def platillo_de(nombre: str) -> str:
    """'Chilaquiles verdes con pollo' -> 'chilaquiles'."""
    n = sin_acentos(nombre)
    return next(p for p, r in _REGLAS if r.search(n))


def grupo_de(platillo: str) -> str:
    return GRUPO_DE.get(platillo, "Guisos")


# ── que tanto se parecen ─────────────────────────────────────────────────────
# lo que casi todo lleva no dice nada de un platillo
COMUNES = {"cebolla", "aceite", "aceite_oliva", "limon", "chile", "tortilla", "jitomate", "arroz", "frijol"}


def pesos(recetas: list) -> dict[str, float]:
    """Cuanto distingue cada ingrediente: lo raro (mole, sardina) pesa mas que lo que sale en todo."""
    n = max(1, len(recetas))
    en: dict[str, int] = {}
    for r in recetas:
        for a in {a for a, _ in r.ingredientes}:
            en[a] = en.get(a, 0) + 1
    return {a: (0.15 if a in COMUNES else 1.0) * math.log(1 + n / k) for a, k in en.items()}


def parecido(a, b, w: dict[str, float], fuente_a: str, fuente_b: str) -> float:
    """0 (nada que ver) a 1 (casi el mismo): mismo platillo, misma proteina e ingredientes en comun."""
    if a.id == b.id:
        return 1.0
    ia, ib = {x for x, _ in a.ingredientes}, {x for x, _ in b.ingredientes}
    union = sum(w.get(x, 1.0) for x in sorted(ia | ib)) or 1.0
    comun = sum(w.get(x, 1.0) for x in sorted(ia & ib)) / union
    mismo = 0.45 if a.platillo == b.platillo else (0.15 if grupo_de(a.platillo) == grupo_de(b.platillo) else 0.0)
    return round(min(0.99, mismo + (0.20 if fuente_a == fuente_b else 0.0) + 0.35 * comun), 3)
