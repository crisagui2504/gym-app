"""Desayunos: variaciones de diario (ver variantes_mx.py)."""
from __future__ import annotations

from variantes_mx import Variante, ing, pasos, var

T = "desayuno"


def d(id_: str, nombre: str, ingredientes: str, como: str, tags: str = "") -> Variante:
    return var(id_, nombre, T, ingredientes, como, tags)


# ── huevos con algo ──────────────────────────────────────────────────────────
# con que: (como se dice, ingredientes, lo que se hace antes de echar el huevo)
CON = {
    "jamon": ("jamón", "jamon:40 aceite:3", "Pica el jamón y dóralo 1 min en el aceite."),
    "chorizo": ("chorizo", "chorizo:30", "Desmenuza el chorizo y fríelo en su propia grasa 5 min; quita el exceso con una servilleta."),
    "salchicha": ("salchicha", "salchicha:50 cebolla:15 aceite:2", "Rebana la salchicha y dórala con la cebolla 3 min."),
    "papa": ("papa", "papa:90 cebolla:15 aceite:4", "Pica la papa en cubitos y cuécela tapada con el aceite y 2 cucharadas de agua, 8 min."),
    "papa_chorizo": ("papa y chorizo", "papa:80 chorizo:25", "Cuece la papa en cubitos 8 min, escúrrela y dórala con el chorizo desmenuzado."),
    "papa_jamon": ("papa y jamón", "papa:80 jamon:40 aceite:4", "Cuece la papa en cubitos tapada con el aceite y un poco de agua, 8 min; agrega el jamón picado."),
    "nopales": ("nopales", "nopales:110 cebolla:15 aceite:3", "Asa los nopales en tiras con la cebolla hasta que suelten la baba y se seque (6 min)."),
    "ejotes": ("ejotes", "ejotes:90 jitomate:30 aceite:3", "Cuece los ejotes en trozos 5 min, escúrrelos y saltéalos con el jitomate."),
    "calabacita_elote": ("calabacita y elote", "calabacita:90 elote:40 cebolla:15 aceite:3", "Saltea la cebolla, la calabacita picada y el elote 5 min."),
    "espinaca": ("espinaca", "espinaca:70 cebolla:15 aceite:3", "Saltea la cebolla y la espinaca 2 min."),
    "champinon": ("champiñones", "champinon:70 cebolla:15 aceite:3", "Saltea los champiñones rebanados con la cebolla 4 min."),
    "rajas": ("rajas", "poblano:60 cebolla:25 aceite:3", "Asa y pela el poblano, córtalo en tiras y saltéalo con la cebolla."),
    "pimiento": ("pimiento y cebolla", "pimiento:60 cebolla:25 aceite:3", "Saltea el pimiento y la cebolla en tiras 4 min."),
    "queso": ("queso y jitomate", "queso_fresco:25 jitomate:50 aceite:3", "Sofríe el jitomate picado 2 min; el queso va al final, desmoronado."),
    "acelga": ("acelgas", "acelga:80 jitomate:30 cebolla:15 aceite:3", "Saltea la cebolla, el jitomate y las acelgas picadas 4 min."),
    "atun": ("atún", "atun:50 jitomate:40 cebolla:15 aceite:3", "Sofríe jitomate y cebolla picados y agrega el atún escurrido."),
    "verduras": ("verduras", "verduras_mixtas:90 aceite:3", "Saltea las verduras 5 min con un poco de agua hasta que se ablanden."),
    "brocoli": ("brócoli", "brocoli:80 aceite:3", "Pica el brócoli chiquito y saltéalo 4 min con 2 cucharadas de agua."),
    "pollo": ("pollo deshebrado", "pechuga:50 jitomate:30 cebolla:15 aceite:3", "Sofríe jitomate y cebolla y agrega el pollo cocido y deshebrado."),
}
HUEVO = "Agrega los huevos y las claras batidos con sal y revuelve hasta que cuajen."
# servido: (nombre, ingredientes, pasos)
SERVIDO = {
    "frijoles": ("Huevos con {} y frijoles", "huevo:100 claras:40 frijol:28 tortilla:60", "@F|@T"),
    "tacos": ("Tacos de huevo con {}", "huevo:100 claras:50 tortilla:90 jitomate:40", "Sirve en tacos con salsa de jitomate asado."),
    "torta": ("Torta de huevo con {}", "huevo:100 claras:40 bolillo:65 frijol:20 aguacate:20", "Abre el bolillo, unta los frijoles y rellena con el huevo y el aguacate."),
    "burritos": ("Burritos de huevo con {}", "huevo:100 claras:50 tortilla_harina:52 frijol:20 jitomate:30", "Calienta las tortillas de harina, rellénalas con frijol, huevo y jitomate, y enróllalas."),
    "pan": ("Huevos con {} y pan tostado", "huevo:100 claras:50 pan_integral:60", "Tuesta el pan y sirve."),
    "aguacate": ("Huevos con {} y aguacate (sin tortilla)", "huevo:100 claras:100 aguacate:45", "Sirve con el aguacate en rebanadas."),
}
HUEVOS = {
    "frijoles": "chorizo salchicha papa papa_chorizo papa_jamon nopales ejotes calabacita_elote espinaca champinon rajas queso acelga brocoli",
    "tacos": "jamon chorizo salchicha papa_chorizo papa_jamon calabacita_elote champinon rajas queso acelga atun pollo",
    "torta": "jamon chorizo rajas salchicha papa champinon",
    "burritos": "jamon chorizo papa_chorizo espinaca champinon rajas",
    "pan": "jamon champinon pimiento queso verduras calabacita_elote",
    "aguacate": "champinon nopales espinaca queso pimiento",
}


def _huevos() -> list[Variante]:
    out = []
    for forma, con in HUEVOS.items():
        nombre, base, fin = SERVIDO[forma]
        for c in con.split():
            dicho, extra, antes = CON[c]
            texto = nombre.format(dicho)
            if forma in ("frijoles", "pan", "aguacate") and " y " in dicho:      # "con papa, jamón y frijoles"
                texto = texto.replace(" y ", ", ", 1)
            out.append(Variante(f"huevo_{c}_{forma}", texto, T, ing(base, extra), pasos(antes, HUEVO, fin),
                                ("bajo_carbos",) if forma == "aguacate" else ()))
    return out


# ── huevos en salsa y otros clasicos ─────────────────────────────────────────
CLASICOS = [
    d("huevos_pasilla", "Huevos en salsa de chile pasilla con frijoles",
      "huevo:100 claras:40 jitomate:90 pasilla:8 cebolla:15 frijol:28 tortilla:60 aceite:3",
      "Tuesta 2 chiles pasilla sin semillas, remójalos 10 min y lícualos con jitomate asado, cebolla, ajo y sal.|"
      "Fríe la salsa 5 min.|Agrega los huevos revueltos o estrellados y deja hervir 2 min.|@F"),
    d("huevos_rabo_mestiza", "Huevos en rabo de mestiza (con rajas y jitomate)",
      "huevo:100 claras:40 poblano:70 jitomate:120 cebolla:20 queso_fresco:20 tortilla:60 aceite:3",
      "Asa y pela el poblano y córtalo en tiras.|Licúa el jitomate con ajo y hiérvelo con las rajas y la cebolla 6 min.|"
      "Rompe los huevos dentro de la salsa, tapa y cuece 4 min.|Pon el queso encima y sirve con tortillas."),
    d("huevos_motulenos", "Huevos motuleños caseros",
      "tortilla:60 frijol:25 huevo:100 jamon:30 chicharo:20 jitomate:80 chile:3 queso_fresco:15 platano_macho:40 aceite:4",
      "Haz una salsa de jitomate con chile y cebolla, 6 min.|Tuesta las tortillas y úntalas de frijol.|"
      "Pon un huevo estrellado en cada una y báñalas con la salsa.|Termina con jamón picado, chícharos, queso y plátano macho dorado."),
    d("huevos_enfrijolados", "Huevos enfrijolados con queso y aguacate",
      "huevo:100 claras:40 frijol:42 queso_fresco:18 aguacate:20 cebolla:15 tortilla:60 aceite:3",
      "Licúa los frijoles con su caldo y fríelos con la cebolla.|Haz los huevos revueltos o estrellados.|"
      "Báñalos con el frijol y pon encima queso y aguacate.|@T"),
    d("huevos_estrellados_papas", "Huevos estrellados con papas doradas y salsa",
      "huevo:100 claras:50 papa:130 jitomate:60 chile:4 aceite:6 tortilla:30",
      "Cuece las papas en cubos 8 min y dóralas en la mitad del aceite.|Estrella los huevos con las claras.|"
      "Licúa el jitomate asado con chile y sal.|Sirve todo junto con la salsa."),
    d("huevos_estrellados_nopales", "Huevos estrellados con nopales asados y salsa verde",
      "huevo:100 claras:50 nopales:130 tomate_verde:80 chile:5 frijol:20 tortilla:60 aceite:3",
      "Asa los nopales enteros 5 min por lado.|Hierve los tomates verdes y el chile y lícualos con sal.|"
      "Pon los huevos estrellados sobre los nopales y báñalos con la salsa.|@F"),
    d("huevos_rancheros_panela", "Huevos rancheros en salsa roja con panela",
      "huevo:100 tortilla:60 jitomate:110 chile:5 cebolla:15 panela:35 frijol:25 aceite:3",
      "Licúa el jitomate con chile y cebolla y hiérvelo 6 min.|Pasa las tortillas por el comal.|"
      "Pon un huevo estrellado en cada una y báñalas con la salsa.|Termina con panela en cubos.|@F"),
    d("huevos_chipotle", "Huevos en salsa de chipotle con frijoles",
      "huevo:100 claras:40 jitomate:110 chipotle:6 cebolla:20 frijol:28 tortilla:60 aceite:3",
      "Licúa el jitomate con 1 chipotle, cebolla y sal, y fríelo 5 min.|Agrega los huevos revueltos y deja hervir 2 min.|@F"),
    d("huevos_albanil_nopales", "Huevos a la albañil con nopales",
      "huevo:100 claras:50 jitomate:110 chile:8 nopales:100 tortilla:60 aceite:3",
      "Asa jitomate y chile y lícualos con ajo y sal.|Revuelve los huevos en el sartén.|"
      "Agrega la salsa y los nopales cocidos en tiras; hierve 3 min.|@T"),
    d("huevos_verde_calabacita", "Huevos en salsa verde con calabacitas",
      "huevo:100 claras:50 tomate_verde:110 chile:5 cebolla:15 calabacita:100 tortilla:60 aceite:3",
      "Hierve los tomates verdes y el chile y lícualos con cebolla y sal.|Saltea la calabacita picada 4 min.|"
      "Agrega los huevos revueltos y la salsa, y hierve 3 min.|@T"),
    d("huevos_cocidos_salsa", "Huevos cocidos en salsa roja con frijoles",
      "huevo:100 claras:40 jitomate:120 chile:5 cebolla:15 frijol:30 tortilla:60",
      "Cuece los huevos 10 min y pélalos; cuaja las claras aparte en el sartén.|Licúa el jitomate con chile y cebolla y hiérvelo 6 min.|"
      "Parte los huevos y caliéntalos en la salsa.|@F"),
    d("huevos_tirados", "Huevos tirados (revueltos con frijol) y queso",
      "huevo:100 claras:40 frijol:35 cebolla:15 queso_fresco:20 tortilla:60 aceite:4",
      "Fríe los frijoles refritos con la cebolla.|Agrega los huevos batidos y revuelve hasta que cuajen.|"
      "Dales forma de rollo en el sartén y pon el queso.|@T"),
    d("migas_huevo", "Migas con huevo y salsa",
      "tortilla:60 huevo:100 claras:60 jitomate:70 cebolla:20 chile:5 queso_fresco:20 aceite:5",
      "Corta las tortillas en trozos y dóralas en el aceite.|Agrega cebolla, chile y jitomate picados, 2 min.|"
      "Agrega los huevos batidos y revuelve.|Sirve con queso."),
    d("migas_jamon_frijol", "Migas con huevo, jamón y frijoles",
      "tortilla:60 huevo:100 claras:40 jamon:35 jitomate:50 cebolla:15 frijol:25 aceite:5",
      "Dora las tortillas en trozos.|Agrega el jamón, la cebolla y el jitomate picados.|"
      "Agrega los huevos batidos y revuelve hasta que cuajen.|@F"),
    d("migas_chorizo", "Migas norteñas con huevo y chorizo",
      "tortilla:60 huevo:100 claras:50 chorizo:25 cebolla:15 jitomate:40 aceite:2",
      "Fríe el chorizo desmenuzado 5 min.|Agrega las tortillas en trozos y dóralas con la cebolla.|"
      "Agrega los huevos batidos y revuelve.|Sirve con salsa de jitomate."),
    d("caldo_frijol_huevo", "Caldo de frijol con huevo y nopales",
      "frijol:50 huevo:100 nopales:80 jitomate:50 cebolla:15 chile:4 tortilla:60",
      "Calienta los frijoles con bastante caldo y sofrito de jitomate, cebolla y chile.|Agrega los nopales cocidos en tiras.|"
      "Rompe los huevos dentro del caldo hirviendo y tapa 4 min.|@T"),
]

# ── omelettes ────────────────────────────────────────────────────────────────
_OM = "huevo:100 claras:60 aceite:3 "
_OMP = "Bate los huevos con las claras y sal, viértelos en el sartén y pon el relleno.|Tapa 3 min a fuego bajo y dóblalo.|"
OMELETTES = [
    d("omelette_rajas_queso", "Omelette de rajas con queso", _OM + "poblano:60 cebolla:15 queso_oaxaca:25 tortilla:60",
      "Saltea las rajas de poblano asado con la cebolla.|" + _OMP + "@T"),
    d("omelette_calabacita_queso", "Omelette de calabacita y queso", _OM + "calabacita:90 queso_oaxaca:25 pan_integral:60",
      "Saltea la calabacita en cubitos 4 min.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_nopales_queso", "Omelette de nopales con queso y frijoles", _OM + "nopales:90 queso_fresco:25 frijol:25 tortilla:30",
      "Asa los nopales en tiras 6 min.|" + _OMP + "@F"),
    d("omelette_espinaca_requeson", "Omelette de espinaca y requesón", _OM + "espinaca:60 requeson:40 pan_integral:60",
      "Saltea la espinaca 2 min.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_jamon_champinon", "Omelette de jamón y champiñones", _OM + "jamon:30 champinon:60 tortilla:60",
      "Saltea los champiñones 4 min y agrega el jamón picado.|" + _OMP + "@T"),
    d("omelette_pollo_queso", "Omelette de pollo y queso", _OM + "pechuga:50 queso_oaxaca:20 pan_integral:60",
      "Calienta el pollo deshebrado.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_atun_jitomate", "Omelette de atún y jitomate", _OM + "atun:50 jitomate:50 cebolla:10 pan_integral:60",
      "Sofríe jitomate y cebolla y agrega el atún escurrido.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_pimiento_jamon", "Omelette de pimiento, cebolla y jamón", _OM + "pimiento:50 cebolla:20 jamon:30 pan_integral:60",
      "Saltea pimiento y cebolla en tiras 4 min y agrega el jamón.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_frijol_queso", "Omelette de frijol con queso", _OM + "frijol:30 queso_oaxaca:20 jitomate:40 tortilla:60",
      "Calienta los frijoles refritos.|" + _OMP + "Báñalo con salsa de jitomate.|@T"),
    d("omelette_brocoli_queso", "Omelette de brócoli y queso", _OM + "brocoli:80 queso_oaxaca:25 tortilla:60",
      "Cuece el brócoli picado 4 min con 2 cucharadas de agua.|" + _OMP + "@T"),
    d("omelette_acelga_panela", "Omelette de acelgas y panela", _OM + "acelga:80 cebolla:15 panela:30 tortilla:60",
      "Saltea la cebolla y las acelgas picadas 4 min.|" + _OMP + "@T"),
    d("omelette_elote_rajas", "Omelette de elote, rajas y queso", _OM + "elote:40 poblano:40 queso_oaxaca:20 tortilla:60",
      "Saltea el elote con las rajas 4 min.|" + _OMP + "@T"),
    d("omelette_jitomate_panela", "Omelette de jitomate, espinaca y panela", _OM + "jitomate:60 espinaca:30 panela:30 pan_integral:60",
      "Pica el jitomate y saltéalo con la espinaca 2 min.|" + _OMP + "Sirve con pan tostado."),
    d("omelette_papa_jamon", "Omelette de papa y jamón", _OM + "papa:80 jamon:35 jitomate:40",
      "Cuece la papa en cubitos y dórala con el jamón.|" + _OMP + "Sirve con jitomate en rebanadas."),
    d("tortilla_papa", "Tortilla de papa al sartén con jitomate", "huevo:100 claras:80 papa:130 cebolla:30 aceite:5 jitomate:60 lechuga:20",
      "Rebana delgadas la papa y la cebolla y cuécelas tapadas a fuego bajo con el aceite, 12 min.|"
      "Mézclalas con los huevos y las claras batidos.|Regresa al sartén, tapa 6 min y voltéala con un plato.|Sirve con lechuga y jitomate."),
]

# ── chilaquiles ──────────────────────────────────────────────────────────────
SALSA_CH = {
    "rojos": ("rojos", "jitomate:110 chile:8", "Licúa el jitomate con chile, ajo y sal y hiérvelo 6 min."),
    "verdes": ("verdes", "tomate_verde:120 chile:8", "Hierve los tomates verdes y el chile 8 min y lícualos con cilantro y sal."),
    "chipotle": ("de chipotle", "jitomate:110 chipotle:6", "Licúa el jitomate con 1 chipotle, ajo y sal y hiérvelo 6 min."),
    "pasilla": ("de chile pasilla", "jitomate:80 pasilla:8", "Tuesta y remoja 2 chiles pasilla, lícualos con jitomate y ajo y hierve la salsa 6 min."),
    "mole": ("de mole", "mole:22", "Disuelve el mole en 1 taza de caldo a fuego bajo, moviendo, 8 min."),
}
PROT_CH = {
    "pollo": ("pollo", "pechuga:80", "Agrega el pollo deshebrado"),
    "huevo": ("huevo", "huevo:100 claras:30", "Pon encima los huevos estrellados"),
    "bistec": ("bistec", "res_magra:80", "Pon encima el bistec asado en tiras"),
    "cerdo": ("carne de cerdo", "cerdo:80", "Agrega el cerdo cocido y deshebrado"),
    "panela": ("panela y frijoles", "panela:50 frijol:30", "Agrega la panela en cubos y sirve con frijoles"),
}
CHILAQUILES = {"rojos": "pollo bistec cerdo panela", "verdes": "bistec cerdo panela", "chipotle": "pollo huevo bistec",
               "pasilla": "pollo huevo panela", "mole": "pollo huevo"}


def _chilaquiles() -> list[Variante]:
    out = []
    for s, ps in CHILAQUILES.items():
        dicho, salsa, hacer = SALSA_CH[s]
        for p in ps.split():
            carne, gramos, poner = PROT_CH[p]
            out.append(d(f"chilaquiles_{s}_{p}", f"Chilaquiles {dicho} con {carne}",
                         f"tortilla:90 {salsa} {gramos} queso_fresco:15 cebolla:15 aceite:3",
                         f"Corta las tortillas en triángulos y hornéalas o tuéstalas 10 min.|{hacer}|"
                         f"Mezcla los totopos con la salsa justo antes de comer.|{poner}, con cebolla y queso."))
    out.append(d("torta_chilaquiles_pollo", "Torta de chilaquiles verdes con pollo",
                 "bolillo:65 tortilla:30 tomate_verde:80 chile:5 pechuga:80 queso_fresco:15 crema:8",
                 "Tuesta la tortilla en triángulos.|Hierve los tomates verdes y el chile y lícualos con sal.|"
                 "Mezcla los totopos con la salsa y el pollo deshebrado.|Rellena el bolillo y pon queso y crema."))
    out.append(d("torta_chilaquiles_huevo", "Torta de chilaquiles rojos con huevo",
                 "bolillo:65 tortilla:30 jitomate:80 chile:5 huevo:100 claras:30 frijol:15 queso_fresco:12 aceite:2",
                 "Tuesta la tortilla en triángulos.|Licúa el jitomate con chile y ajo y hiérvelo 6 min.|"
                 "Haz los huevos revueltos.|Unta el bolillo de frijol y rellénalo con chilaquiles y huevo."))
    return out


# ── enfrijoladas y entomatadas ───────────────────────────────────────────────
DOBLADAS = [
    d("enfrijoladas_queso", "Enfrijoladas de queso Oaxaca", "tortilla:90 frijol:50 queso_oaxaca:35 cebolla:15 aceite:3",
      "Licúa los frijoles con su caldo y caliéntalos.|Pasa las tortillas calientes por el frijol.|Rellénalas de queso, dóblalas y pon cebolla encima."),
    d("enfrijoladas_jamon", "Enfrijoladas de jamón con queso", "tortilla:90 frijol:45 jamon:50 queso_fresco:15 cebolla:15 aceite:3",
      "Licúa los frijoles con su caldo y caliéntalos.|Pasa las tortillas calientes por el frijol.|Rellénalas de jamón picado, dóblalas y pon queso."),
    d("enfrijoladas_nopales_panela", "Enfrijoladas de nopales con panela", "tortilla:90 frijol:45 panela:40 nopales:80 cebolla:15 aceite:3",
      "Asa los nopales en tiras 6 min.|Licúa los frijoles con su caldo y caliéntalos.|Pasa las tortillas por el frijol y rellénalas de nopales y panela."),
    d("enfrijoladas_chorizo_huevo", "Enfrijoladas de huevo con chorizo", "tortilla:90 frijol:45 huevo:50 claras:30 chorizo:20 cebolla:10",
      "Fríe el chorizo 5 min y agrega el huevo batido.|Licúa los frijoles con su caldo y caliéntalos.|Pasa las tortillas por el frijol, rellénalas y dóblalas."),
    d("entomatadas_queso", "Entomatadas de queso con frijoles", "tortilla:90 jitomate:130 chile:4 queso_oaxaca:45 frijol:25 cebolla:15 aceite:3",
      "Licúa el jitomate con chile, ajo y sal y hiérvelo 6 min.|Pasa las tortillas calientes por la salsa.|Rellénalas de queso y dóblalas.|@F"),
    d("entomatadas_jamon", "Entomatadas de jamón y queso", "tortilla:90 jitomate:130 chile:4 jamon:60 queso_oaxaca:25 cebolla:15 aceite:3",
      "Licúa el jitomate con chile, ajo y sal y hiérvelo 6 min.|Pasa las tortillas por la salsa.|Rellénalas de jamón y queso y dóblalas."),
    d("entomatadas_pollo_desayuno", "Entomatadas de pollo con crema", "tortilla:90 jitomate:130 chile:4 pechuga:80 queso_fresco:15 crema:10 cebolla:15",
      "Licúa el jitomate con chile, ajo y sal y hiérvelo 6 min.|Pasa las tortillas por la salsa y rellénalas de pollo deshebrado.|Termina con queso, crema y cebolla."),
    d("entomatadas_huevo", "Entomatadas de huevo", "tortilla:90 jitomate:130 chile:4 huevo:100 claras:30 queso_fresco:15 aceite:3",
      "Licúa el jitomate con chile, ajo y sal y hiérvelo 6 min.|Haz los huevos revueltos.|Pasa las tortillas por la salsa, rellénalas de huevo y pon queso."),
]

# ── quesadillas, sincronizadas y molletes ────────────────────────────────────
QUESO = [
    d("quesadillas_jamon", "Quesadillas de jamón y queso con salsa", "tortilla:90 queso_oaxaca:40 jamon:50 jitomate:50 chile:4",
      "Rellena las tortillas con queso y jamón.|Dóralas en el comal hasta que el queso se derrita.|Sirve con salsa de jitomate asado."),
    d("quesadillas_espinaca_oaxaca", "Quesadillas de espinaca y queso con frijoles", "tortilla:90 queso_oaxaca:50 espinaca:70 frijol:20",
      "Saltea la espinaca 2 min y escúrrela.|Rellena las tortillas con queso y espinaca y dóralas.|@F"),
    d("quesadillas_rajas_frijol", "Quesadillas de rajas con queso y frijoles", "tortilla:90 queso_oaxaca:50 poblano:70 cebolla:15 frijol:20",
      "Asa y pela el poblano y córtalo en tiras.|Rellena las tortillas con queso y rajas y dóralas.|@F"),
    d("quesadillas_papa_queso", "Quesadillas de papa con queso", "tortilla:60 papa:80 queso_oaxaca:50 frijol:25 jitomate:40",
      "Cuece y machaca la papa con sal.|Rellena las tortillas con papa y queso y dóralas.|Sirve con frijoles y salsa."),
    d("quesadillas_calabacita", "Quesadillas de calabacita y queso", "tortilla:90 calabacita:90 queso_oaxaca:50 cebolla:15 frijol:20",
      "Saltea la calabacita y la cebolla picadas 5 min.|Rellena las tortillas con queso y calabacita y dóralas.|@F"),
    d("quesadillas_pollo_frijol", "Quesadillas de pollo con frijoles", "tortilla:60 pechuga:60 queso_oaxaca:30 frijol:25 jitomate:40",
      "Deshebra el pollo cocido.|Rellena las tortillas con queso y pollo y dóralas.|Sirve con frijoles y salsa."),
    d("quesadillas_huevo_jamon", "Quesadillas de huevo con jamón", "tortilla:90 huevo:50 claras:30 jamon:40 queso_oaxaca:25",
      "Haz el huevo revuelto con el jamón.|Rellena las tortillas con queso y huevo.|Dóralas en el comal."),
    d("quesadillas_chorizo", "Quesadillas de chorizo con queso y frijoles", "tortilla:90 queso_oaxaca:35 chorizo:25 frijol:25",
      "Fríe el chorizo desmenuzado 5 min y escúrrelo.|Rellena las tortillas con queso y chorizo y dóralas.|@F"),
    d("quesadillas_licuado", "Quesadillas de queso con licuado de plátano", "tortilla:60 queso_oaxaca:45 leche:250 platano:80",
      "Rellena las tortillas de queso y dóralas en el comal.|Licúa la leche con el plátano y canela."),
    d("quesadillas_panela_papaya", "Quesadillas de panela y jamón con papaya", "tortilla:60 panela:50 jamon:45 papaya:150",
      "Rellena las tortillas con panela y jamón.|Dóralas en el comal.|Sirve la papaya aparte."),
    d("sincronizadas_frijol", "Sincronizadas de jamón, queso y frijol", "tortilla_harina:52 jamon:60 queso_oaxaca:35 frijol:20 jitomate:40",
      "Unta una tortilla de harina con frijol y pon jamón y queso.|Tapa con otra tortilla y dórala 2 min por lado.|Corta en triángulos y sirve con pico de gallo."),
    d("sincronizadas_pollo", "Sincronizadas de pollo con aguacate", "tortilla_harina:52 pechuga:70 queso_oaxaca:35 jitomate:40 aguacate:20",
      "Pon pollo deshebrado y queso entre dos tortillas de harina.|Dóralas 2 min por lado.|Sirve con jitomate y aguacate."),
    d("sincronizadas_champinon", "Sincronizadas de jamón y champiñones", "tortilla_harina:52 jamon:50 queso_oaxaca:35 champinon:60 aceite:2",
      "Saltea los champiñones 4 min.|Pon jamón, queso y champiñones entre dos tortillas de harina.|Dóralas 2 min por lado."),
    d("sincronizadas_huevo", "Sincronizadas de huevo, jamón y queso", "tortilla_harina:52 huevo:50 claras:30 jamon:50 queso_oaxaca:25 aceite:2",
      "Haz el huevo en tortilla delgada.|Ponlo con jamón y queso entre dos tortillas de harina.|Dóralas 2 min por lado."),
    d("molletes_oaxaca", "Molletes de frijol con queso Oaxaca", "bolillo:65 frijol:30 queso_oaxaca:50 jitomate:50 cebolla:15 chile:3",
      "Abre el bolillo y unta los frijoles.|Pon el queso y gratina 5 min en el horno o en el comal tapado.|Sirve con pico de gallo."),
    d("molletes_huevo", "Molletes con huevo revuelto", "bolillo:65 frijol:30 queso_oaxaca:25 huevo:50 claras:40 jitomate:50 cebolla:15",
      "Unta el bolillo abierto con frijoles.|Pon el huevo revuelto y el queso y gratina 5 min.|Sirve con pico de gallo."),
    d("molletes_pollo", "Molletes con pollo deshebrado", "bolillo:65 frijol:25 queso_oaxaca:25 pechuga:55 jitomate:50 cebolla:15",
      "Unta el bolillo abierto con frijoles.|Pon el pollo deshebrado y el queso y gratina 5 min.|Sirve con pico de gallo."),
    d("molletes_champinon", "Molletes con champiñones", "bolillo:65 frijol:30 queso_oaxaca:40 champinon:70 cebolla:15 aceite:2",
      "Saltea los champiñones con la cebolla 4 min.|Unta el bolillo de frijol, pon champiñones y queso.|Gratina 5 min."),
    d("molletes_rajas", "Molletes con rajas", "bolillo:65 frijol:30 queso_oaxaca:40 poblano:60 cebolla:15 jitomate:30",
      "Asa y pela el poblano y córtalo en tiras.|Unta el bolillo de frijol, pon rajas y queso.|Gratina 5 min."),
    d("molletes_chorizo", "Molletes con chorizo", "bolillo:65 frijol:30 queso_oaxaca:30 chorizo:25 jitomate:50 cebolla:15",
      "Fríe el chorizo 5 min y escúrrelo.|Unta el bolillo de frijol, pon chorizo y queso.|Gratina 5 min y sirve con pico de gallo."),
    d("molletes_nopales", "Molletes con nopales y panela", "bolillo:65 frijol:30 panela:50 nopales:80 jitomate:40 cebolla:15",
      "Asa los nopales en tiras 6 min.|Unta el bolillo de frijol, pon nopales y panela.|Gratina 5 min y sirve con pico de gallo."),
    d("molletes_integrales_jamon", "Molletes integrales con jamón", "pan_integral:90 frijol:30 jamon:40 queso_oaxaca:25 jitomate:50 cebolla:15",
      "Unta el pan con frijoles.|Pon jamón y queso y gratina 5 min.|Sirve con pico de gallo."),
]

# ── sandwiches, tortas y pan tostado ─────────────────────────────────────────
PAN = [
    d("sandwich_panela_aguacate", "Sándwich de panela, jitomate y aguacate", "pan_integral:60 panela:70 jitomate:40 aguacate:30 lechuga:15",
      "Tuesta el pan.|Unta el aguacate con sal y limón.|Arma con panela, jitomate y lechuga."),
    d("sandwich_jamon_queso_aguacate", "Sándwich de jamón, queso y aguacate", "pan_integral:60 jamon:60 queso_oaxaca:25 aguacate:25 jitomate:30",
      "Pon jamón y queso en el pan y tuéstalo en el sartén hasta que se derrita.|Agrega aguacate y jitomate."),
    d("sandwich_pollo_panela", "Sándwich de pollo con panela", "pan_integral:60 pechuga:70 panela:30 jitomate:40 lechuga:15",
      "Deshebra o rebana el pollo cocido.|Tuesta el pan.|Arma con pollo, panela, jitomate y lechuga."),
    d("sandwich_huevo_cocido", "Sándwich de huevo cocido con mayonesa", "pan_integral:60 huevo:100 claras:30 mayonesa:8 lechuga:20 jitomate:40",
      "Cuece los huevos 10 min y pícalos con las claras cuajadas.|Mézclalos con la mayonesa, sal y pimienta.|Arma con lechuga y jitomate."),
    d("sandwich_frijol_panela", "Sándwich de frijol, panela y jitomate", "pan_integral:60 frijol:25 panela:45 jitomate:40 chile:3",
      "Unta el pan con frijoles refritos.|Pon la panela y dóralo en el sartén.|Agrega jitomate y chile en rajas."),
    d("torta_jamon_queso", "Torta de jamón y queso con frijoles", "bolillo:65 jamon:60 queso_oaxaca:30 frijol:20 jitomate:40 aguacate:20",
      "Unta el bolillo con frijoles.|Rellena con jamón y queso y caliéntala en el comal.|Agrega jitomate y aguacate."),
    d("torta_panela_aguacate", "Torta de panela con aguacate y frijoles", "bolillo:65 panela:60 frijol:25 aguacate:30 jitomate:40 chile:3",
      "Asa la panela en rebanadas.|Unta el bolillo con frijoles.|Rellena con panela, aguacate, jitomate y chile."),
    d("club_sandwich", "Club sándwich casero de pollo y jamón", "pan_integral:90 pechuga:50 jamon:30 lechuga:20 jitomate:40 mayonesa:6",
      "Tuesta el pan.|Unta la mayonesa.|Arma en dos pisos: pollo con lechuga y jamón con jitomate."),
    d("pan_frijol_huevo", "Pan tostado con frijoles, huevo y aguacate", "pan_integral:60 frijol:25 huevo:100 claras:30 aguacate:30 aceite:2",
      "Tuesta el pan y úntalo de frijol.|Pon encima los huevos estrellados.|Termina con aguacate."),
    d("pan_jamon_huevo", "Pan tostado con jamón, huevo y jitomate", "pan_integral:60 jamon:40 huevo:100 jitomate:40 aceite:2",
      "Tuesta el pan.|Dora el jamón y estrella los huevos.|Arma con jitomate en rebanadas."),
    d("pan_atun_aguacate", "Pan tostado con atún y aguacate", "pan_integral:60 atun:70 aguacate:30 jitomate:40 limon:5",
      "Tuesta el pan.|Mezcla el atún con jitomate, limón y sal.|Pon el aguacate machacado y encima el atún."),
    d("pan_panela_papaya", "Pan tostado con panela asada y papaya", "pan_integral:60 panela:60 jitomate:30 papaya:150",
      "Asa la panela en rebanadas 1 min por lado.|Ponla sobre el pan tostado con jitomate y orégano.|Sirve la papaya aparte."),
]

# ── avena, licuados, hot cakes y pan frances ─────────────────────────────────
FRUTA = {
    "platano": ("plátano", "platano:90"), "manzana": ("manzana", "manzana:110"), "fresa": ("fresas", "fresa:110"),
    "papaya": ("papaya", "papaya:140"), "pera": ("pera", "pera:120"), "mango": ("mango", "mango:110"),
    "guayaba": ("guayaba", "guayaba:90"), "uva": ("uvas", "uva:90"), "melon": ("melón", "melon:150"),
    "pina": ("piña", "pina:120"),
}
SEMILLA = {
    "nuez": ("nuez", "nuez:10"), "almendra": ("almendras", "almendra:12"), "cacahuate": ("cacahuate", "cacahuate:12"),
    "crema": ("crema de cacahuate", "crema_cacahuate:14"), "amaranto": ("amaranto", "amaranto:12"),
}
AVENA = ("platano:nuez platano:almendra platano:amaranto manzana:cacahuate manzana:crema fresa:almendra fresa:crema papaya:nuez "
         "pera:nuez pera:almendra mango:amaranto guayaba:cacahuate uva:nuez")


def _avenas() -> list[Variante]:
    out = []
    for par in AVENA.split():
        f, s = par.split(":")
        out.append(d(f"avena_{f}_{s}", f"Avena con leche, {FRUTA[f][0]} y {SEMILLA[s][0]}",
                     f"avena:55 leche_light:300 {FRUTA[f][1]} {SEMILLA[s][1]}",
                     f"Hierve la avena en la leche 5 min con canela, moviendo.|Sirve con {FRUTA[f][0]} en trozos.|Pon encima {SEMILLA[s][0]}."))
    for f in "fresa platano mango pera papaya guayaba".split():
        out.append(d(f"avena_nocturna_{f}", f"Avena nocturna con yogur griego y {FRUTA[f][0]}",
                     f"avena:45 leche_light:150 yogur_griego:110 chia:6 {FRUTA[f][1]}",
                     f"En la noche mezcla en un frasco avena, leche, yogur y chía.|Tápalo y déjalo en el refri.|En la mañana agrega {FRUTA[f][0]}."))
    for f in "platano manzana pera papaya".split():
        out.append(d(f"avena_claras_{f}", f"Avena cocida con claras y {FRUTA[f][0]}",
                     f"avena:50 claras:110 leche_light:180 {FRUTA[f][1]}",
                     "Hierve la avena en la leche 4 min con canela.|Quítala del fuego y agrega las claras batidas moviendo rápido.|"
                     f"Regrésala al fuego 1 min y sirve con {FRUTA[f][0]}."))
    for f in "manzana fresa pera mango".split():
        out.append(d(f"avena_horneada_{f}", f"Avena horneada con {FRUTA[f][0]}",
                     f"avena:55 huevo:50 leche_light:120 yogur_griego:90 {FRUTA[f][1]}",
                     f"Licúa la avena con el huevo, la leche y canela.|Vacía en un refractario y pon {FRUTA[f][0]} encima.|"
                     "Hornea 25 min a 180 °C (o 4 min en el microondas).|Sirve con el yogur."))
    for f in "manzana fresa mango papaya".split():
        out.append(d(f"hotcakes_{f}", f"Hot cakes de avena con {FRUTA[f][0]}",
                     f"avena:55 huevo:50 claras:70 leche_light:60 {FRUTA[f][1]}",
                     "Licúa la avena con huevo, claras, leche y canela.|Calienta un sartén antiadherente a fuego medio.|"
                     f"Vierte un cucharón por hot cake y voltéalo cuando haga burbujas.|Sirve con {FRUTA[f][0]}."))
    out.append(d("hotcakes_cacahuate", "Hot cakes de avena y plátano con crema de cacahuate",
                 "avena:50 huevo:50 claras:70 platano:80 crema_cacahuate:14 leche_light:50",
                 "Licúa avena, huevo, claras, leche y la mitad del plátano.|Haz los hot cakes en un sartén antiadherente.|"
                 "Sirve con el resto del plátano y la crema de cacahuate."))
    for f in "platano manzana mango papaya".split():
        out.append(d(f"pan_frances_{f}", f"Pan francés con {FRUTA[f][0]} y yogur",
                     f"pan_integral:60 huevo:100 leche_light:60 yogur_griego:70 {FRUTA[f][1]}",
                     "Bate los huevos con la leche y canela.|Remoja el pan y dóralo en un sartén antiadherente 2 min por lado.|"
                     f"Sirve con {FRUTA[f][0]} y el yogur."))
    for f in "fresa papaya mango guayaba manzana pera melon".split():
        out.append(d(f"licuado_{f}_avena", f"Licuado de {FRUTA[f][0]} con avena y yogur griego",
                     f"leche_light:300 yogur_griego:90 avena:30 {FRUTA[f][1]}",
                     f"Pon la leche, el yogur, la avena y {FRUTA[f][0]} en la licuadora.|Licúa 40 segundos.|Tómalo frío."))
    out += [
        d("licuado_platano_fresa", "Licuado de plátano y fresa con avena y yogur griego",
          "leche_light:300 yogur_griego:90 avena:30 platano:60 fresa:60", "Pon todo en la licuadora.|Licúa 40 segundos.|Tómalo frío."),
        d("licuado_platano_nuez", "Licuado de plátano y nuez con yogur griego",
          "leche_light:300 yogur_griego:90 avena:20 platano:90 nuez:10", "Pon todo en la licuadora.|Licúa 40 segundos.|Tómalo frío."),
        d("licuado_platano_amaranto", "Licuado de plátano con amaranto y yogur griego",
          "leche_light:300 yogur_griego:90 amaranto:25 platano:90", "Pon todo en la licuadora.|Licúa 40 segundos.|Tómalo frío."),
        d("licuado_sandwich_jamon", "Licuado de plátano con sándwich de jamón y queso",
          "leche_light:250 platano:80 pan_integral:60 jamon:40 queso_oaxaca:15",
          "Licúa la leche con el plátano y canela.|Arma el sándwich con jamón y queso y dóralo en el sartén."),
        d("licuado_fresa_quesadilla", "Licuado de fresa con quesadilla de panela",
          "leche_light:250 fresa:100 tortilla:60 panela:55", "Licúa la leche con las fresas.|Rellena la tortilla con panela y dórala en el comal."),
        d("licuado_manzana_huevos", "Licuado de avena y manzana con huevos cocidos",
          "leche_light:250 manzana:80 avena:25 huevo:100", "Cuece los huevos 10 min.|Licúa la leche con manzana, avena y canela."),
        d("papaya_huevos_pan", "Papaya, huevos cocidos y pan tostado",
          "papaya:200 huevo:100 claras:30 pan_integral:60", "Cuece los huevos 10 min; cuaja las claras en el sartén.|Pica la papaya.|Tuesta el pan y sirve todo junto."),
        d("cereal_platano_huevos", "Cereal con leche y plátano, y huevos cocidos",
          "cereal:35 leche_light:250 platano:80 huevo:100", "Cuece los huevos 10 min.|Sirve el cereal con la leche fría y el plátano en rodajas."),
        d("cereal_griego_fresa", "Cereal con yogur griego y fresas",
          "cereal:35 yogur_griego:210 fresa:100", "Lava y pica las fresas.|Sirve el yogur con el cereal y las fresas."),
        d("cereal_griego_platano", "Cereal con yogur griego y plátano",
          "cereal:35 yogur_griego:210 platano:90", "Rebana el plátano.|Sirve el yogur con el cereal y el plátano."),
    ]
    return out


# ── yogur griego con fruta y algo crujiente ──────────────────────────────────
YOGUR = {
    "papaya_granola": ("papaya y granola", "papaya:140 granola:30"),
    "platano_granola": ("plátano y granola", "platano:90 granola:30"),
    "manzana_avena": ("manzana, avena y nuez", "manzana:110 avena:25 nuez:8"),
    "mango_granola": ("mango y granola", "mango:110 granola:30"),
    "pina_amaranto": ("piña y amaranto", "pina:120 amaranto:22"),
    "pera_almendra": ("pera, avena y almendras", "pera:120 avena:25 almendra:10"),
    "guayaba_granola": ("guayaba y granola", "guayaba:90 granola:30"),
    "uva_nuez": ("uvas, avena y nuez", "uva:90 avena:25 nuez:8"),
    "platano_fresa": ("plátano, fresas y avena", "platano:60 fresa:70 avena:30"),
    "melon_granola": ("melón y granola", "melon:150 granola:30"),
    "platano_crema": ("plátano, avena y crema de cacahuate", "platano:90 avena:30 crema_cacahuate:12"),
    "papaya_amaranto": ("papaya, amaranto y chía", "papaya:140 amaranto:20 chia:6"),
}


def _yogures() -> list[Variante]:
    return [d(f"griego_{k}", f"Yogur griego con {dicho}", f"yogur_griego:220 {gramos}",
              "Pica la fruta.|Sirve el yogur en un plato hondo.|Pon encima la fruta y lo demás justo antes de comer.")
            for k, (dicho, gramos) in YOGUR.items()]


# ── masa, tostadas y frijoles ────────────────────────────────────────────────
_SOPE = "Haz tortillas gruesas de masa, cuécelas en el comal y pellizca la orilla.|"
ANTOJITOS = [
    d("sopes_frijol_huevo", "Sopes de frijol con huevo", "masa:120 frijol:30 huevo:100 queso_fresco:15 lechuga:30 jitomate:40 aceite:3",
      _SOPE + "Unta frijoles y pon el huevo revuelto.|Termina con lechuga, salsa y queso."),
    d("sopes_nopales_panela", "Sopes de frijol con nopales y panela", "masa:120 frijol:35 panela:50 nopales:70 jitomate:40 cebolla:10",
      _SOPE + "Unta frijoles y pon los nopales asados.|Termina con panela y salsa."),
    d("gorditas_huevo_frijol", "Gorditas de huevo con frijoles", "masa:130 huevo:100 claras:30 frijol:25 jitomate:40 cebolla:10 aceite:3",
      "Haz gorditas de masa y cuécelas en el comal 5 min por lado.|Haz el huevo a la mexicana.|Ábrelas y rellénalas con frijol y huevo."),
    d("gorditas_rajas_queso", "Gorditas de rajas con queso", "masa:120 queso_oaxaca:45 poblano:60 cebolla:15 frijol:25",
      "Haz gorditas de masa y cuécelas en el comal 5 min por lado.|Saltea las rajas con la cebolla.|Rellénalas con frijol, rajas y queso."),
    d("tlacoyos_nopales", "Tlacoyos de frijol con nopales y queso", "masa:120 frijol:45 nopales:100 queso_fresco:40 cebolla:10 tomate_verde:50 chile:4",
      "Rellena la masa con frijoles refritos y forma óvalos.|Cuécelos en el comal 5 min por lado.|Pon encima nopales, salsa verde, cebolla y queso."),
    d("huarache_huevo", "Huarache con huevo y salsa verde", "masa:120 frijol:30 huevo:100 tomate_verde:70 chile:4 queso_fresco:15 cebolla:10",
      "Haz un huarache de masa con frijol dentro y cuécelo en el comal.|Hierve los tomates verdes y el chile y lícualos.|Pon el huevo estrellado, la salsa y el queso."),
    d("tostadas_frijol_panela", "Tostadas de frijol, panela y aguacate", "tortilla:60 frijol:40 panela:50 aguacate:30 jitomate:50",
      "Tuesta las tortillas en el comal hasta que queden firmes.|Unta los frijoles.|Pon panela, jitomate y aguacate."),
    d("tacos_papa_chorizo", "Tacos de papa con chorizo y frijoles", "tortilla:75 papa:90 chorizo:32 frijol:35 queso_fresco:30 cebolla:10",
      "Cuece la papa en cubitos.|Fríe el chorizo 5 min y dora ahí la papa.|Sirve en tacos con frijoles, queso y salsa."),
    d("frijoles_panela_asada", "Frijoles refritos con panela asada", "frijol:45 panela:60 tortilla:60 jitomate:50 chile:4 aceite:3",
      "Fríe los frijoles machacados.|Asa la panela en rebanadas 1 min por lado.|Sirve con salsa.|@T"),
    d("tostadas_huevo_aguacate", "Tostadas de huevo con aguacate y pico de gallo", "tortilla:60 huevo:100 claras:50 aguacate:30 jitomate:60 cebolla:15 limon:5",
      "Tuesta las tortillas en el comal.|Haz el huevo revuelto.|Ponlo en las tostadas con pico de gallo y aguacate."),
]

VARIANTES: list[Variante] = [*_huevos(), *CLASICOS, *OMELETTES, *_chilaquiles(), *DOBLADAS, *QUESO, *PAN, *_avenas(),
                             *_yogures(), *ANTOJITOS]
