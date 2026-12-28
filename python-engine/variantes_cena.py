"""Cenas: variaciones de diario (ver variantes_mx.py).

Mas ligeras que la comida, rapidas (10-20 minutos) y con 20 g de proteina o mas
en la porcion base.
"""
from __future__ import annotations

from variantes_mx import Variante, ing, pasos, var, y

T = "cena"


def n(id_: str, nombre: str, ingredientes: str, hacer: str, como: str = "", tags: str = "") -> Variante:
    return var(id_, nombre, T, ingredientes, hacer, tags, como)


# ── tacos ────────────────────────────────────────────────────────────────────
# carne: (como se dice, gramos, como se hace, el consejo)
CARNE = {
    "pollo": ("pollo", "pechuga:100 aceite:4", "Dora la pechuga en tiras con ajo y sal 5 min.",
              "Con pollo ya cocido y deshebrado sale en 5 minutos."),
    "bistec": ("bistec", "res_magra:90 aceite:3", "Asa el bistec picado a fuego alto 3 min.",
               "Sal hasta el final: si la pones antes, la carne suelta su jugo."),
    "cerdo": ("lomo de cerdo", "cerdo:100 aceite:4", "Dora el lomo en tiras delgadas 6 min.",
              "El lomo de cerdo es magro y de lo más barato: córtalo delgado."),
    "pescado": ("pescado", "tilapia:125 aceite:4", "Sazona el pescado con ajo y limón y ásalo 3 min por lado.",
                "Rómpelo en trozos grandes al servir: se siente más."),
    "atun": ("atún", "atun:85 aceite:3", "Escurre el atún y caliéntalo 2 min.",
             "El atún ya está cocido: solo caliéntalo para que no se seque."),
}
CON = {
    "nopales": ("nopales", "nopales:100", "Asa los nopales en tiras 6 min."),
    "rajas": ("rajas", "poblano:70 cebolla:20", "Saltea las rajas de poblano asado con la cebolla 4 min."),
    "pico": ("pico de gallo y aguacate", "jitomate:60 cebolla:15 aguacate:25 limon:8", "Pica jitomate, cebolla y cilantro; agrega limón y el aguacate en cubos."),
    "col": ("ensalada de col", "col:70 zanahoria:25 limon:10", "Rebana la col, ralla la zanahoria y alíñalas con limón y sal."),
    "champinon": ("champiñones", "champinon:80 cebolla:20", "Saltea los champiñones con la cebolla 5 min."),
    "calabacita": ("calabacitas", "calabacita:110 jitomate:40", "Cocina la calabacita con el jitomate tapados 6 min."),
    "pimiento": ("pimiento y cebolla", "pimiento:60 cebolla:35", "Saltea pimiento y cebolla en tiras 4 min."),
    "verde": ("salsa verde y cebolla", "tomate_verde:80 chile:5 cebolla:25", "Hierve los tomates verdes y el chile 8 min y lícualos con cilantro."),
    "frijol": ("frijoles y salsa", "frijol:22 jitomate:50 chile:4", "Unta las tortillas con frijoles; sirve con salsa de jitomate asado."),
    "papa": ("papas", "papa:90 cebolla:15", "Dora la papa cocida en cubitos con la cebolla."),
    "acelga": ("acelgas", "acelga:90 cebolla:20", "Saltea las acelgas picadas con la cebolla 4 min."),
    "guacamole": ("guacamole y pepino", "aguacate:35 pepino:70 cebolla:10 limon:8", "Machaca el aguacate con cebolla, limón y sal; rebana el pepino."),
    "elote": ("elote y chile poblano", "elote:40 poblano:45 cebolla:15", "Saltea el elote con las rajas y la cebolla 5 min."),
}
TACOS = {
    "pollo": "rajas champinon calabacita pimiento frijol papa col guacamole elote acelga",
    "bistec": "pico champinon verde pimiento papa rajas frijol guacamole",
    "cerdo": "nopales rajas verde pimiento col calabacita guacamole papa",
    "pescado": "pico col guacamole calabacita verde",
    "atun": "nopales col calabacita pico papa",
}


def _tacos() -> list[Variante]:
    out = []
    for k, lista in TACOS.items():
        dicho, gramos, hacer, consejo = CARNE[k]
        for c in lista.split():
            con, g_con, p_con = CON[c]
            out.append(Variante(f"tacos_{k}_{c}", f"Tacos de {dicho} con {con}", T, ing("tortilla:60", gramos, g_con),
                                pasos(hacer, p_con, "Sirve en tortillas calientes."), (), consejo))
    return out


OTROS_TACOS = [
    n("tacos_papa_queso_dorados", "Tacos dorados de papa con queso y ensalada", "tortilla:75 papa:80 queso_oaxaca:42 lechuga:50 jitomate:50 yogur_griego:40 aceite:4",
      "Machaca la papa cocida con el queso.|Rellena las tortillas calientes y enróllalas.|Hornéalos 14 min a 210 °C (10 en la freidora de aire).|Sirve con lechuga, salsa y yogur.", "Barnizar con una cucharadita de aceite basta para que doren."),
    n("tacos_dorados_requeson", "Tacos dorados de requesón con salsa verde", "tortilla:75 requeson:100 tomate_verde:80 chile:5 lechuga:40 cebolla:15 queso_fresco:15 aceite:4",
      "Mezcla el requesón con cebolla y epazote.|Rellena las tortillas calientes y enróllalas.|Hornéalos 14 min a 210 °C (10 en la freidora de aire).|Sirve con salsa verde y lechuga.", "El requesón es el queso con menos grasa y rinde mucho."),
    n("tacos_dorados_pollo_cena", "Tacos dorados de pollo con lechuga y salsa", "tortilla:75 pechuga:85 lechuga:50 jitomate:60 chile:4 queso_fresco:12 aceite:4",
      "Rellena las tortillas calientes con pollo deshebrado y enróllalas.|Hornéalos 14 min a 210 °C (10 en la freidora de aire).|Sirve con lechuga, salsa y queso.", "Ciérralos con el doblez hacia abajo y no necesitan palillos."),
    n("tacos_dorados_sardina", "Tacos dorados de sardina con ensalada", "tortilla:75 sardina:90 jitomate:50 cebolla:15 col:50 limon:10 aceite:3",
      "Machaca la sardina con cebolla y chile.|Rellena las tortillas calientes y enróllalas.|Hornéalos 14 min a 210 °C.|Sirve con col, jitomate y limón.", "Calcio y omega 3 en una cena de menos de 20 pesos."),
    n("alambre_ligero_pollo", "Alambre ligero de pollo con nopales y queso", "tortilla:60 pechuga:90 nopales:80 pimiento:40 cebolla:30 queso_oaxaca:18 aceite:3",
      "Dora el pollo en cubos a fuego alto 5 min.|Agrega nopales, pimiento y cebolla, 5 min.|Pon el queso encima y tapa.|@T", "El nopal hace el plato más grande casi sin calorías."),
    n("alambre_ligero_bistec", "Alambre ligero de bistec con champiñones y queso", "tortilla:60 res_magra:85 champinon:60 pimiento:40 cebolla:30 queso_oaxaca:18 aceite:3",
      "Dora el bistec en cubos a fuego alto 3 min.|Agrega champiñones, pimiento y cebolla, 5 min.|Pon el queso encima y tapa.|@T", "Sartén muy caliente y sin amontonar."),
    n("alambre_jamon_pina", "Alambre de jamón con piña, pimiento y queso", "tortilla:60 jamon:90 pina:60 pimiento:50 cebolla:30 queso_oaxaca:20 aceite:2",
      "Dora la piña en cubos 3 min.|Agrega pimiento, cebolla y jamón, 4 min.|Pon el queso encima y tapa.|@T", "El jamón ya trae sal: no agregues más."),
    n("tacos_champinon_panela", "Tacos de champiñones con panela y epazote", "tortilla:75 champinon:120 panela:70 cebolla:25 chile:5 aceite:3",
      "Saltea champiñones, cebolla y chile hasta que se sequen.|Agrega la panela en cubos y epazote, 2 min.|@T", "El epazote es lo que los hace saber a tianguis."),
    n("tacos_acelga_huevo", "Tacos de acelgas con huevo y frijoles", "tortilla:60 acelga:100 huevo:100 claras:30 frijol:20 cebolla:20 aceite:3",
      "Saltea la cebolla y las acelgas picadas 4 min.|Agrega los huevos y las claras batidos.|Unta las tortillas con frijol y sirve.", "Funciona igual con quelites, verdolagas o espinaca."),
    n("tacos_papa_chorizo_panela", "Tacos de papa con chorizo y panela", "tortilla:60 papa:80 chorizo:22 panela:55 cebolla:15 lechuga:30",
      "Fríe el chorizo y quita el exceso de grasa.|Dora ahí la papa cocida con la cebolla.|Sirve en tacos con panela y lechuga.", "Poco chorizo y más papa: sabe igual y engorda menos."),
    n("tacos_soya_verde", "Tacos de soya en salsa verde", "tortilla:75 soya:32 tomate_verde:90 chile:5 cebolla:20 aguacate:20 aceite:3",
      "Hidrata la soya 10 min y exprímela.|Dórala con la cebolla.|Agrega la salsa verde licuada, 6 min.|Sirve con aguacate.", "De los tacos con más proteína por peso gastado."),
    n("tacos_soya_pastor_cena", "Tacos de soya con piña y cebolla", "tortilla:75 soya:32 guajillo:5 pina:50 cebolla:25 limon:8 aceite:4",
      "Hidrata la soya y exprímela.|Mézclala con guajillo licuado, vinagre y ajo, 10 min.|Dórala con la piña 6 min.|Sirve con cebolla, cilantro y limón.", "Marina la soya ya exprimida: absorbe el adobo como esponja."),
    n("tacos_lentejas_queso", "Tacos de lentejas con queso y pico de gallo", "tortilla:60 lentejas:42 queso_fresco:30 jitomate:60 cebolla:20 chile:4 aceite:3",
      "Calienta las lentejas cocidas con cebolla y comino hasta que se sequen.|Sirve en tacos con queso y pico de gallo.", "Aprovecha las lentejas que sobraron de la comida."),
    n("tacos_coliflor_huevo", "Tacos de coliflor con huevo y salsa", "tortilla:60 coliflor:120 huevo:100 claras:40 cebolla:15 jitomate:50 chile:4 aceite:4",
      "Saltea la coliflor picada con cebolla 6 min.|Agrega los huevos y las claras batidos.|Sirve con salsa.", "Pica la coliflor chiquita: se dora y no sabe a hervida."),
    n("tacos_calabacita_panela", "Tacos de calabacita con elote y panela", "tortilla:60 calabacita:120 elote:45 panela:65 cebolla:20 poblano:30 aceite:3",
      "Saltea cebolla, rajas y elote 4 min.|Agrega la calabacita, tapa 6 min.|Termina con panela y epazote.|@T", "Milpa en taco: verdura, maíz y queso fresco."),
    n("tacos_lechuga_pollo", "Tacos de lechuga con pollo y cacahuate", "pechuga:130 lechuga:90 zanahoria:40 pepino:60 cacahuate:12 limon:12 cebolla:15 aceite:3",
      "Dora la pechuga picada con ajo y chile.|Agrega limón y un poco de salsa.|Sirve en hojas de lechuga con zanahoria, pepino y cacahuate.", "Sin tortilla: para los días que comiste de más.", "bajo_carbos"),
    n("tacos_lechuga_atun", "Tacos de lechuga con atún y aguacate", "atun:110 lechuga:90 jitomate:60 pepino:60 aguacate:40 limon:12 cebolla:10",
      "Mezcla el atún con jitomate, pepino, cebolla y limón.|Machaca el aguacate con sal.|Sirve en hojas de lechuga.", "Cinco minutos y sin prender la estufa.", "bajo_carbos"),
    n("tacos_jicama_camaron", "Tacos de jícama con camarón y pepino", "camaron:120 jicama:120 pepino:70 aguacate:30 limon:15 cebolla:10 chipotle:3 yogur_griego:25",
      "Saltea el camarón 2 min.|Mezcla yogur, chipotle y limón.|Usa rebanadas delgadas de jícama como tortilla y rellena.", "La jícama rebanada se vende lista en muchos mercados."),
    n("tacos_salchicha_nopales", "Tacos de salchicha con nopales y queso", "tortilla:60 salchicha:85 nopales:90 cebolla:20 jitomate:50 queso_fresco:28",
      "Dora la salchicha en rodajas.|Agrega cebolla, jitomate y nopales cocidos, 5 min.|Sirve con queso.|@T", "Una vez por semana: es carne procesada."),
    n("tacos_higado_cena", "Tacos de hígado con cebolla y limón", "tortilla:75 higado:95 cebolla:60 chile:5 limon:10 aceite:4",
      "Remoja el hígado 15 min en leche, escúrrelo y pícalo.|Dora la cebolla 6 min.|Agrega el hígado, 4 min.|Sirve con limón.", "Lo más barato con mucho hierro; una vez por semana como máximo."),
]

# ── tostadas y sopes ─────────────────────────────────────────────────────────
_ARMA = "Arma justo antes de comer para que la tostada siga crujiente."
TOSTADAS = [
    n("tostadas_atun_col", "Tostadas de atún con col y chipotle", "tostada:24 atun:90 col:60 zanahoria:25 yogur_griego:30 chipotle:4 limon:8", "Mezcla yogur, chipotle y limón.|Revuelve con atún, col y zanahoria.|Sirve en las tostadas.", _ARMA),
    n("tostadas_frijol_huevo", "Tostadas de frijol con huevo y salsa", "tostada:24 frijol:28 huevo:100 claras:30 jitomate:50 chile:4 queso_fresco:10", "Unta las tostadas de frijol.|Pon el huevo revuelto o cocido.|Termina con salsa y queso.", _ARMA),
    n("tostadas_frijol_panela_nopales", "Tostadas de frijol con nopales y panela", "tostada:24 frijol:30 panela:55 nopales:90 jitomate:50 cebolla:10 limon:5", "Unta las tostadas de frijol.|Mezcla nopales cocidos, jitomate, cebolla y limón.|Arma y pon la panela.", _ARMA),
    n("tostadas_pollo_guacamole", "Tostadas de pollo con guacamole", "tostada:24 pechuga:95 aguacate:40 jitomate:50 cebolla:10 limon:8 lechuga:30", "Machaca el aguacate con cebolla, limón y sal.|Úntalo en las tostadas.|Pon pollo deshebrado, lechuga y jitomate.", _ARMA),
    n("tostadas_pollo_verde", "Tostadas de pollo en salsa verde con queso", "tostada:24 pechuga:95 tomate_verde:80 chile:5 cebolla:15 queso_fresco:15 lechuga:30 frijol:15", "Hierve los tomates verdes y el chile y lícualos con cilantro.|Calienta el pollo en la salsa.|Unta frijol y arma con lechuga y queso.", _ARMA),
    n("tostadas_ceviche_pescado", "Tostadas de ceviche de pescado", "tostada:24 tilapia:125 jitomate:60 pepino:60 cebolla:20 limon:40 aguacate:25 chile:4", "Pica el pescado y cuécelo 2 min en agua hirviendo (o cúrtelo 2 h en limón en el refri).|Mezcla con jitomate, pepino, cebolla, chile y limón.|Sirve con aguacate.", "Con el hervor de 2 minutos es más seguro y queda igual de firme."),
    n("tostadas_ceviche_atun", "Tostadas de ceviche de atún con pepino", "tostada:24 atun:95 jitomate:70 pepino:70 cebolla:20 limon:25 aguacate:25 chile:4", "Escurre el atún.|Mézclalo con jitomate, pepino, cebolla, chile y mucho limón.|Sirve con aguacate.", _ARMA),
    n("tostadas_bistec", "Tostadas de bistec con frijol y ensalada", "tostada:24 res_magra:85 frijol:20 lechuga:40 jitomate:50 cebolla:15 limon:8 aceite:2", "Asa el bistec picado con cebolla 3 min.|Unta las tostadas de frijol.|Arma con lechuga, jitomate y limón.", _ARMA),
    n("tostadas_jamon_frijol", "Tostadas de jamón con frijol y panela", "tostada:24 jamon:65 frijol:22 panela:25 lechuga:40 jitomate:50 aguacate:15", "Unta las tostadas de frijol.|Pon jamón en tiras, lechuga y jitomate.|Termina con panela y aguacate.", _ARMA),
    n("tostadas_champinon", "Tostadas de champiñones con frijol y queso", "tostada:24 champinon:110 frijol:28 queso_oaxaca:42 cebolla:20 chile:4 aceite:3", "Saltea champiñones, cebolla y chile hasta que se sequen.|Unta las tostadas de frijol.|Pon los champiñones y el queso y tapa 1 min en el comal.", _ARMA),
    n("tostadas_picadillo_cena", "Tostadas de picadillo ligero", "tostada:24 res:85 zanahoria:30 calabacita:50 jitomate:50 cebolla:15 lechuga:40 queso_fresco:10", "Dora la carne y quita la grasa.|Agrega las verduras en cubitos y jitomate licuado, 10 min.|Arma con lechuga y queso.", _ARMA),
    n("tostadas_sardina_nopal", "Tostadas de sardina con nopales", "tostada:24 sardina:95 nopales:80 cebolla:15 jitomate:40 limon:8 aguacate:15", "Mezcla los nopales cocidos con cebolla, jitomate y limón.|Pon la sardina sobre las tostadas.|Termina con los nopales y aguacate.", _ARMA),
    n("tostadas_surtida_cerdo", "Tostadas de cerdo deshebrado con col y salsa", "tostada:24 cerdo:95 col:60 frijol:18 jitomate:50 chile:4 cebolla:15 limon:8", "Calienta el cerdo cocido y deshebrado con cebolla.|Unta las tostadas de frijol.|Arma con col, salsa y limón.", _ARMA),
    n("tostadas_soya_ceviche", "Tostadas de ceviche de soya con aguacate", "tostada:24 soya:35 jitomate:70 pepino:60 cebolla:20 limon:25 aguacate:30 chile:4", "Hidrata la soya con limón y sal 15 min y exprímela.|Mézclala con jitomate, pepino, cebolla y chile.|Sirve con aguacate.", _ARMA),
    n("sopes_frijol_pollo_cena", "Sopes de pollo con lechuga y salsa", "masa:90 frijol:20 pechuga:85 lechuga:40 jitomate:50 chile:4 queso_fresco:12", "Haz los sopes de masa y cuécelos en el comal.|Unta frijol y pon pollo deshebrado.|Termina con lechuga, salsa y queso.", "Haz de más y congélalos ya cocidos: salen del comal en 3 minutos."),
    n("sopes_panela_champinon", "Sopes de frijol con champiñones y panela", "masa:90 frijol:28 champinon:80 panela:50 cebolla:15 jitomate:40 chile:4 aceite:2", "Haz los sopes de masa y cuécelos en el comal.|Saltea los champiñones con cebolla.|Unta frijol y arma con champiñones, panela y salsa.", "Con setas del mercado quedan todavía mejor."),
    n("tlacoyos_nopal_cena", "Tlacoyos de frijol con nopales, huevo y queso", "masa:90 frijol:30 nopales:90 huevo:50 claras:40 queso_fresco:15 tomate_verde:50 chile:4 cebolla:10", "Rellena la masa de frijol y cuece los tlacoyos en el comal 5 min por lado.|Haz el huevo revuelto.|Pon encima nopales, huevo, salsa verde y queso.", "Cómpralos hechos en el mercado y solo prepara lo de encima."),
    n("tlayudita_pollo", "Tostada grande tipo tlayuda con pollo y col", "tortilla:60 frijol:25 pechuga:80 queso_oaxaca:20 col:50 aguacate:20 jitomate:40", "Tuesta las tortillas en el comal hasta que queden firmes.|Unta frijol y pon el queso para que se derrita.|Arma con pollo, col, jitomate y aguacate.", _ARMA),
]

# ── quesadillas, gringas y sincronizadas ─────────────────────────────────────
QUESADILLAS = [
    n("quesadillas_espinaca_queso", "Quesadillas de espinaca con queso", "tortilla:75 queso_oaxaca:64 espinaca:90 cebolla:15", "Saltea la espinaca con cebolla y escúrrela.|Rellena las tortillas con queso y espinaca.|Dóralas en el comal.", "Exprime la espinaca para que la tortilla no se remoje."),
    n("quesadillas_calabacita_elote", "Quesadillas de calabacita y elote con queso", "tortilla:60 queso_oaxaca:66 calabacita:90 elote:35 cebolla:15", "Saltea calabacita, elote y cebolla 5 min.|Rellena las tortillas con queso y verdura.|Dóralas en el comal.", "Agrega flor de calabaza si la encuentras."),
    n("quesadillas_rajas_pollo", "Quesadillas de pollo con rajas", "tortilla:60 pechuga:65 queso_oaxaca:30 poblano:60 cebolla:15", "Calienta las rajas con el pollo deshebrado y la cebolla.|Rellena las tortillas con queso y pollo.|Dóralas en el comal.", "Poco queso: solo para que pegue."),
    n("quesadillas_bistec", "Quesadillas de bistec con champiñones", "tortilla:60 res_magra:65 queso_oaxaca:28 champinon:50 cebolla:15 aceite:2", "Asa el bistec picado con cebolla y champiñones.|Rellena las tortillas con queso y carne.|Dóralas en el comal.", "Buen uso para el bistec que sobró."),
    n("quesadillas_atun", "Quesadillas de atún con jitomate", "tortilla:60 atun:65 queso_oaxaca:32 jitomate:50 cebolla:15 chile:4", "Mezcla el atún con jitomate, cebolla y chile picados.|Rellena las tortillas con queso y atún.|Dóralas en el comal.", "Escurre muy bien el atún."),
    n("quesadillas_jamon_champinon", "Quesadillas de jamón, champiñones y queso", "tortilla:60 jamon:50 queso_oaxaca:35 champinon:60 cebolla:10 aceite:2", "Saltea los champiñones con la cebolla.|Rellena las tortillas con queso, jamón y champiñones.|Dóralas en el comal.", "Sirve con pepino con limón: más volumen, casi sin calorías."),
    n("quesadillas_frijol_panela", "Quesadillas de frijol con panela y ensalada", "tortilla:60 frijol:28 panela:60 lechuga:50 jitomate:50 limon:6 aguacate:15", "Unta las tortillas con frijol y pon la panela.|Dóralas en el comal.|Sirve con ensalada.", "Frijol con maíz: la combinación completa de siempre."),
    n("quesadillas_papa_rajas", "Quesadillas de papa con rajas, queso y frijoles", "tortilla:60 papa:50 poblano:50 queso_oaxaca:50 frijol:22 cebolla:10", "Machaca la papa cocida con las rajas.|Rellena las tortillas con queso y papa.|Dóralas en el comal.|@F", "Con la papa que sobró del puré."),
    n("quesadillas_tinga", "Quesadillas de tinga con queso", "tortilla:60 pechuga:70 queso_oaxaca:28 jitomate:60 chipotle:4 cebolla:30 aceite:2", "Haz la tinga: cebolla fileteada, jitomate licuado con chipotle y pollo, 8 min.|Rellena las tortillas con queso y tinga.|Dóralas en el comal.", "Guarda tinga de la comida: es la mejor cena de 5 minutos."),
    n("quesadillas_requeson_flor", "Quesadillas de requesón con espinaca y epazote", "tortilla:75 requeson:110 espinaca:50 queso_oaxaca:15 cebolla:15 chile:4", "Mezcla el requesón con epazote, chile y cebolla.|Rellena las tortillas con la mezcla y la espinaca.|Dóralas en el comal.", "El requesón pide sal y epazote: solo es muy suave."),
    n("gringas_pollo", "Gringas de pollo adobado con piña", "tortilla_harina:52 pechuga:75 queso_oaxaca:28 pina:40 guajillo:4 cebolla:15 limon:5", "Marina el pollo con guajillo licuado, vinagre y ajo.|Dóralo con la piña 6 min.|Pon queso y pollo entre dos tortillas de harina y dóralas.", "La tortilla de harina ya trae grasa: sartén sin aceite."),
    n("gringas_cerdo", "Gringas de cerdo al pastor con queso", "tortilla_harina:52 cerdo:80 queso_oaxaca:28 pina:40 guajillo:5 cebolla:15 limon:5", "Marina el cerdo en láminas con guajillo licuado, achiote y ajo.|Dóralo con la piña 7 min.|Pon queso y carne entre dos tortillas de harina y dóralas.", "Prepara doble carne al pastor en la comida y cena esto."),
    n("sincronizadas_pavo_espinaca", "Sincronizadas de jamón, espinaca y queso", "tortilla_harina:52 jamon:60 queso_oaxaca:28 espinaca:40 jitomate:50", "Pon jamón, queso y espinaca entre dos tortillas de harina.|Dóralas 2 min por lado.|Sirve con jitomate en rebanadas.", "La espinaca va cruda: se cuece con el calor del queso."),
    n("sincronizadas_atun", "Sincronizadas de atún con queso y elote", "tortilla_harina:52 atun:70 queso_oaxaca:25 elote:30 cebolla:10 jitomate:40", "Mezcla el atún con elote y cebolla.|Pon queso y atún entre dos tortillas de harina.|Dóralas y sirve con jitomate.", "Corta en triángulos con tijeras: no se sale el relleno."),
    n("volcanes_bistec", "Volcanes de bistec con queso y salsa", "tortilla:60 res_magra:80 queso_oaxaca:25 cebolla:15 tomate_verde:50 chile:4 limon:5", "Tuesta las tortillas en el comal hasta que queden firmes.|Pon el queso para que se derrita.|Arma con bistec asado picado, cebolla y salsa verde.", "La tortilla se tuesta sola a fuego bajo, sin aceite."),
    n("volcanes_pollo", "Volcanes de pollo con queso y frijol", "tortilla:60 pechuga:80 queso_oaxaca:22 frijol:18 cebolla:15 jitomate:40 chile:4", "Tuesta las tortillas en el comal hasta que queden firmes.|Unta frijol y pon el queso para que se derrita.|Arma con pollo picado, cebolla y salsa.", "Dobla la receta de pollo de la comida y ya está la cena."),
]

# ── sandwiches, tortas, hamburguesas y burritos ──────────────────────────────
PAN = [
    n("sandwich_pollo_aguacate_cena", "Sándwich de pollo con aguacate y espinaca", "pan_integral:60 pechuga:80 aguacate:25 espinaca:20 jitomate:40 limon:4", "Tuesta el pan.|Unta el aguacate machacado con limón y sal.|Arma con pollo cocido, espinaca y jitomate.", "Pollo asado frío del refri: rebanado delgado rinde más."),
    n("sandwich_atun_elote_cena", "Sándwich de atún con elote y zanahoria", "pan_integral:60 atun:85 elote:30 zanahoria:30 yogur_griego:25 limon:6 lechuga:20", "Mezcla atún, elote, zanahoria rallada, yogur y limón.|Tuesta el pan.|Arma con lechuga.", "Yogur griego en lugar de mayonesa: más proteína, menos grasa."),
    n("sandwich_huevo_espinaca_queso", "Sándwich de huevo con espinaca y queso", "pan_integral:60 huevo:100 claras:30 espinaca:40 queso_oaxaca:15 jitomate:40 aceite:2", "Saltea la espinaca y agrega el huevo y las claras batidos.|Pon el queso encima y dobla.|Arma en pan tostado con jitomate.", "Tapa el sartén: el queso se derrite sin voltear."),
    n("sandwich_panela_nopal", "Sándwich de panela asada con nopal", "pan_integral:60 panela:75 nopales:80 jitomate:50 frijol:12", "Asa el nopal y la panela 2 min por lado.|Unta el pan con frijol.|Arma con jitomate.", "El nopal asado hace de lechuga y tiene más fibra."),
    n("sandwich_jamon_champinon_queso", "Sándwich caliente de jamón, champiñones y queso", "pan_integral:60 jamon:60 champinon:60 queso_oaxaca:22 jitomate:40 aceite:2", "Saltea los champiñones.|Arma con jamón, queso y champiñones.|Dóralo en el sartén tapado 2 min por lado.", "Ponle peso encima mientras se dora: queda como de prensa."),
    n("sandwich_sardina", "Sándwich abierto de sardina con jitomate y cebolla", "pan_integral:60 sardina:90 jitomate:50 cebolla:15 limon:8 lechuga:20", "Tuesta el pan.|Machaca la sardina con limón.|Arma con jitomate, cebolla desflemada y lechuga.", "La cebolla desflemada en limón le quita lo fuerte a la sardina."),
    n("torta_pierna_cerdo", "Torta de cerdo con frijol y aguacate", "bolillo:65 cerdo:80 frijol:15 aguacate:20 jitomate:40 lechuga:20 cebolla:10", "Rebana el cerdo cocido y dóralo.|Unta el bolillo de frijol y aguacate.|Arma con jitomate, lechuga y chiles.", "Sin migajón y tostada en el comal."),
    n("torta_pollo_panela_cena", "Torta de pollo con panela y frijol", "bolillo:65 pechuga:65 panela:22 frijol:15 jitomate:40 lechuga:20", "Unta el bolillo de frijol.|Rellena con pollo deshebrado y panela.|Agrega jitomate, lechuga y chiles.", "Quita el migajón: son unas 40 kcal menos y cabe más relleno."),
    n("torta_atun", "Torta de atún con ensalada", "bolillo:65 atun:85 lechuga:30 jitomate:50 zanahoria:25 yogur_griego:25 limon:5", "Mezcla el atún con zanahoria rallada, yogur y limón.|Rellena el bolillo.|Agrega lechuga y jitomate.", "Si es para llevar, pon el jitomate aparte."),
    n("torta_frijol_huevo_cena", "Torta de huevo con rajas y frijol", "bolillo:65 huevo:100 claras:20 poblano:50 frijol:15 cebolla:15 aceite:3", "Saltea las rajas con la cebolla.|Agrega los huevos batidos y revuelve.|Unta el bolillo de frijol y rellénalo.", "Huevo y rajas: la torta clásica de vigilia."),
    n("hamburguesa_pollo_cena", "Hamburguesa de pollo en pan integral con ensalada", "pan_integral:60 pechuga:95 avena:8 lechuga:40 jitomate:50 cebolla:10 mayonesa:4 aceite:2", "Mezcla la pechuga molida con avena, ajo y cebolla y forma un medallón.|Ásalo 5 min por lado.|Arma con lechuga, jitomate y un poco de mayonesa.", "La avena retiene el jugo: no queda seca."),
    n("hamburguesa_atun", "Hamburguesa de atún con col", "pan_integral:60 atun:85 huevo:25 avena:8 col:50 limon:8 yogur_griego:20 aceite:3", "Mezcla el atún con huevo, avena y cebolla y forma un medallón.|Dóralo 3 min por lado.|Arma con col aliñada con yogur y limón.", "Deja reposar la mezcla 10 min antes de formarla."),
    n("hamburguesa_lenteja", "Hamburguesa de lenteja con queso y jitomate", "pan_integral:60 lentejas:35 avena:12 huevo:40 queso_oaxaca:22 jitomate:50 lechuga:20 aceite:4", "Machaca las lentejas cocidas con avena, huevo, ajo y comino.|Forma medallones y dóralos 4 min por lado.|Arma con queso, jitomate y lechuga.", "Fría se rompe menos: hazla en la mañana."),
    n("molletes_jamon_cena", "Molletes de frijol con jamón y pico de gallo", "bolillo:65 frijol:22 jamon:45 queso_oaxaca:25 jitomate:50 cebolla:10 chile:3", "Unta el bolillo abierto con frijol.|Pon jamón y queso y gratina 5 min.|Sirve con pico de gallo.", "En freidora de aire: 4 minutos a 180 °C."),
    n("molletes_champinon_cena", "Molletes de champiñones con queso", "bolillo:65 frijol:25 champinon:80 queso_oaxaca:42 cebolla:15 jitomate:40", "Saltea los champiñones con la cebolla.|Unta el bolillo de frijol, pon champiñones y queso.|Gratina 5 min y sirve con jitomate.", "Champiñón seco antes de ponerlo o el pan se remoja."),
    n("molletes_pollo_tinga", "Molletes de tinga de pollo", "bolillo:65 frijol:20 pechuga:65 jitomate:50 chipotle:4 cebolla:25 queso_oaxaca:18", "Haz la tinga con cebolla, jitomate, chipotle y pollo, 8 min.|Unta el bolillo de frijol, pon tinga y queso.|Gratina 5 min.", "Con la tinga de la comida se arman en 5 minutos."),
    n("burritos_pollo_frijol", "Burritos de pollo con frijol y pico de gallo", "tortilla_harina:52 pechuga:75 frijol:22 jitomate:50 cebolla:10 queso_oaxaca:15", "Calienta el pollo deshebrado con los frijoles.|Rellena las tortillas con todo.|Enróllalas y dóralas en el comal.", "Se congelan bien envueltos en aluminio."),
    n("burritos_atun_frijol", "Burritos de atún con frijol y aguacate", "tortilla_harina:52 atun:75 frijol:22 jitomate:50 cebolla:10 aguacate:20", "Calienta el atún con jitomate y cebolla.|Unta las tortillas con frijol.|Rellena, agrega aguacate y enrolla.", "Listos en 8 minutos con lo de la alacena."),
    n("burritos_bistec_pimiento", "Burritos de bistec con pimiento", "tortilla_harina:52 res_magra:80 pimiento:50 cebolla:25 frijol:15 aceite:2", "Dora el bistec en tiras 3 min.|Agrega pimiento y cebolla, 4 min.|Unta las tortillas con frijol, rellena y enrolla.", "Corta la carne en contra de la fibra."),
    n("burritos_huevo_espinaca", "Burritos de huevo, espinaca y panela", "tortilla_harina:52 huevo:100 espinaca:50 panela:25 jitomate:40 aceite:2", "Saltea la espinaca, agrega el huevo batido y revuelve.|Rellena las tortillas con huevo y panela.|Sirve con salsa.", "Huevo a fuego bajo: queda cremoso."),
    n("wrap_pollo_col", "Wrap de pollo con col, zanahoria y yogur", "tortilla_harina:52 pechuga:85 col:50 zanahoria:30 yogur_griego:30 limon:6 pepino:40", "Mezcla yogur, limón, ajo y sal.|Rellena las tortillas con pollo, col, zanahoria y pepino.|Agrega la salsa y enrolla.", "Col en lugar de lechuga: no se aguada si es para llevar."),
    n("wrap_atun_lechuga", "Wrap de atún con lechuga y elote", "tortilla_harina:52 atun:85 lechuga:40 elote:30 jitomate:40 yogur_griego:25 limon:5", "Mezcla atún, elote, yogur y limón.|Rellena las tortillas con lechuga y jitomate.|Enrolla y parte a la mitad.", "Calienta la tortilla 10 segundos para que no se rompa."),
    n("wrap_jamon_panela", "Wrap de jamón, panela y espinaca", "tortilla_harina:52 jamon:60 panela:35 espinaca:30 jitomate:40 aguacate:15", "Unta las tortillas con aguacate.|Pon jamón, panela, espinaca y jitomate.|Enrolla.", "Cena fría de 3 minutos."),
]

# ── ensaladas ────────────────────────────────────────────────────────────────
ENSALADAS = [
    n("ensalada_pollo_manzana_nuez", "Ensalada de pollo con manzana y nuez", "pechuga:110 lechuga:80 manzana:80 nuez:10 yogur_griego:35 limon:8", "Rebana la manzana y báñala con limón.|Mezcla yogur, limón y sal.|Junta lechuga, pollo cocido, manzana y nuez y aliña.", "La manzana va con cáscara: es su mejor parte de fibra."),
    n("ensalada_pollo_mandarina", "Ensalada de pollo con mandarina y cacahuate", "pechuga:115 lechuga:80 mandarina:100 cacahuate:12 pepino:60 limon:8 aceite:3", "Separa la mandarina en gajos.|Junta lechuga, pepino, pollo cocido y mandarina.|Aliña con limón, aceite y chile y pon el cacahuate.", "Para el invierno, cuando la mandarina está dulce y barata."),
    n("ensalada_pollo_jicama_naranja", "Ensalada de pollo con jícama, pepino y naranja", "pechuga:120 jicama:90 pepino:80 naranja:90 cebolla:10 limon:10 aceite:4", "Corta jícama y pepino en tiras y la naranja en gajos.|Agrega el pollo cocido.|Aliña con limón, chile y aceite.", "Fresca y crujiente: la jícama llena mucho con pocas calorías."),
    n("ensalada_pollo_espinaca_betabel", "Ensalada de pollo con espinaca, betabel y panela", "pechuga:95 espinaca:60 betabel:80 panela:30 naranja:60 limon:6 aceite:3", "Cuece el betabel 12 min en el microondas y pícalo.|Junta espinaca, betabel, naranja y pollo.|Aliña con limón y aceite y pon la panela.", "Hierro de la espinaca con vitamina C de la naranja: se absorbe mejor."),
    n("ensalada_pollo_garbanzo_pepino", "Ensalada de pollo con garbanzo, pepino y jitomate", "pechuga:85 garbanzo:28 pepino:80 jitomate:70 cebolla:15 limon:12 aceite:5", "Junta garbanzo cocido, pepino, jitomate y cebolla.|Agrega el pollo.|Aliña con limón, aceite, comino y sal.", "Aguanta 2 días en el refri sin aliñar."),
    n("ensalada_pollo_elote_aguacate", "Ensalada de pollo con elote, frijol y aguacate", "pechuga:90 elote:45 frijol:18 lechuga:60 jitomate:60 aguacate:25 limon:10", "Junta lechuga, jitomate, elote y frijoles escurridos.|Agrega pollo y aguacate.|Aliña con limón, comino y sal.", "Todo lo de un taco, en plato."),
    n("ensalada_cesar_casera", "Ensalada César casera con pollo", "pechuga:115 lechuga:110 pan_integral:30 yogur_griego:40 queso_fresco:12 limon:8 aceite:3", "Tuesta el pan en cubos con ajo.|Mezcla yogur, limón, ajo, mostaza y queso.|Junta lechuga, pollo y pan y aliña.", "El aderezo con yogur trae proteína en vez de pura grasa."),
    n("ensalada_atun_garbanzo_cena", "Ensalada de atún con garbanzo y espinaca", "atun:85 garbanzo:28 espinaca:50 jitomate:70 cebolla:15 limon:12 aceite:4", "Junta garbanzo cocido, espinaca, jitomate y cebolla.|Agrega el atún escurrido.|Aliña con limón y aceite.", "Sin prender la estufa si ya tienes garbanzo cocido."),
    n("ensalada_atun_papa", "Ensalada de atún con papa y ejotes", "atun:85 papa:120 ejotes:70 jitomate:60 cebolla:10 limon:10 aceite:5", "Cuece papa y ejotes 10 min y enfría.|Agrega atún, jitomate y cebolla.|Aliña con limón, aceite y mostaza.", "La papa llena mucho y tiene pocas calorías si no se fríe."),
    n("ensalada_atun_manzana", "Ensalada de atún con manzana, zanahoria y yogur", "atun:95 manzana:80 zanahoria:50 yogur_griego:40 limon:8 lechuga:50 galletas_saladas:18", "Pica la manzana y ralla la zanahoria.|Mezcla con atún, yogur y limón.|Sirve sobre lechuga con galletas saladas.", "Dulce y salada: ideal si no te gusta el atún solo."),
    n("ensalada_atun_mango", "Ensalada de atún con mango y pepino", "atun:100 mango:90 pepino:80 cebolla:15 limon:12 lechuga:50 aguacate:20", "Pica mango, pepino y cebolla.|Agrega el atún y limón.|Sirve sobre lechuga con aguacate.", "Para primavera y verano, cuando hay mango."),
    n("ensalada_atun_col_zanahoria", "Ensalada de atún con col, zanahoria y cacahuate", "atun:95 col:100 zanahoria:50 cacahuate:12 limon:15 cebolla:10 aceite:2", "Rebana la col y ralla la zanahoria.|Agrega el atún.|Aliña con limón y chile y pon el cacahuate.", "La col aguanta el aliño: hazla para dos días."),
    n("ensalada_bistec_nopales", "Ensalada de bistec con nopales y panela", "res_magra:90 nopales:120 jitomate:70 cebolla:15 panela:22 limon:10 aceite:3", "Asa el bistec y rebánalo.|Junta nopales cocidos, jitomate y cebolla con limón y orégano.|Pon la carne y la panela.", "Deja reposar la carne 3 min antes de rebanar."),
    n("ensalada_bistec_verde", "Ensalada de bistec con pepino y aguacate", "res_magra:100 lechuga:80 pepino:80 aguacate:30 jitomate:50 limon:12 cebolla:10", "Asa el bistec 2 min por lado y rebánalo.|Junta la verdura.|Aliña con limón y sal y pon la carne encima.", "Rebana en contra de la fibra."),
    n("ensalada_huevo_papa_ejote", "Ensalada de huevo con papa y ejotes", "huevo:100 claras:40 papa:130 ejotes:80 jitomate:50 yogur_griego:35 limon:6 aceite:2", "Cuece papas, ejotes y huevos 10 min; cuaja las claras en el sartén.|Pica todo.|Mezcla con yogur, limón y mostaza.", "Tibia o fría, llena mucho y es de las más baratas."),
    n("ensalada_frijol_huevo_nopal", "Ensalada de nopales con frijol, huevo y queso", "nopales:130 frijol:25 huevo:100 queso_fresco:20 jitomate:70 cebolla:15 limon:8", "Cuece los nopales en cubitos y enjuágalos.|Mezcla con jitomate, cebolla, frijoles y limón.|Pon el huevo cocido y el queso.", "Fibra de sobra: nopal y frijol juntos."),
    n("ensalada_lentejas_huevo", "Ensalada de lentejas con huevo y pepino", "lentejas:38 huevo:100 pepino:80 jitomate:70 cebolla:15 limon:12 aceite:4", "Escurre las lentejas cocidas.|Mezcla con pepino, jitomate, cebolla, limón y aceite.|Pon el huevo cocido.", "Con las lentejas de la comida ya tienes la cena."),
    n("ensalada_panela_sandia", "Ensalada de panela con sandía y pepino", "panela:95 sandia:180 pepino:80 limon:10 lechuga:40", "Corta sandía, pepino y panela en cubos.|Aliña con limón y chile.|Sirve sobre lechuga.", "Para noches de calor: hidrata y trae proteína."),
    n("ensalada_panela_frijol_elote", "Ensalada de panela con frijol, elote y jitomate", "panela:70 frijol:25 elote:45 jitomate:70 cebolla:15 limon:10 lechuga:40", "Escurre los frijoles.|Mezcla con elote, jitomate, cebolla y limón.|Agrega panela en cubos y lechuga.", "Se arma en 5 minutos."),
    n("ensalada_camaron_pepino", "Ensalada de camarón con pepino, jícama y aguacate", "camaron:130 pepino:90 jicama:80 aguacate:35 jitomate:50 limon:20 cebolla:10", "Cuece el camarón 2 min en agua con sal y enfríalo.|Mezcla con la verdura en cubos.|Aliña con limón y chile.", "Un gusto de vez en cuando: con camarón chico rinde igual."),
    n("ensalada_pescado_col", "Ensalada de pescado asado con col y zanahoria", "tilapia:140 col:100 zanahoria:50 yogur_griego:30 limon:12 cacahuate:8 aceite:3", "Asa el pescado con ajo y limón 3 min por lado.|Mezcla col, zanahoria, yogur y limón.|Desmenuza el pescado encima con el cacahuate.", "Seca bien el filete: se dora y no se pega."),
    n("ensalada_coditos_atun_cena", "Ensalada ligera de coditos con atún", "pasta:32 atun:80 zanahoria:40 chicharo:25 yogur_griego:35 limon:6 lechuga:30", "Cuece el codito 9 min y enfríalo.|Mezcla con atún, zanahoria, chícharos, yogur y limón.|Sirve sobre lechuga.", "Poca pasta y mucha verdura."),
    n("ensalada_pollo_rostizado", "Ensalada de pollo rostizado con lechuga y aguacate", "pollo_rostizado:90 lechuga:90 jitomate:70 pepino:70 aguacate:30 limon:10 tostada:12", "Deshuesa el pollo y quítale la piel.|Junta la verdura y aliña con limón.|Sirve con una tostada.", "La salida rápida del súper: nada que cocinar."),
    n("ensalada_salchicha_col", "Ensalada caliente de col con salchicha y manzana", "salchicha:115 col:120 manzana:60 zanahoria:40 cebolla:15 yogur_griego:50 limon:5", "Dora la salchicha en rodajas.|Agrega cebolla, col y manzana, 5 min con un chorrito de vinagre.|Sirve con zanahoria rallada y yogur.", "La manzana con vinagre le va muy bien a la salchicha."),
    n("ensalada_sardina_papa", "Ensalada de sardina con papa y cebolla", "sardina:100 papa:120 jitomate:60 cebolla:20 lechuga:50 limon:10", "Cuece la papa en cubos 10 min.|Desflema la cebolla en limón.|Junta con jitomate, lechuga y sardina.", "Una lata alcanza para dos cenas y cuesta poco."),
]

# ── sopas y cremas ligeras ───────────────────────────────────────────────────
SOPAS = [
    n("sopa_pollo_arroz_limon", "Sopa de pollo con arroz y limón", "pechuga:95 arroz:28 zanahoria:50 calabacita:70 cebolla:15 limon:12 aguacate:15", "Hierve caldo con ajo y cebolla.|Agrega arroz y zanahoria 12 min, y calabacita 6 min.|Agrega el pollo deshebrado.|Sirve con limón y aguacate.", "La sopa de cuando te sientes mal, buena también cuando te sientes bien."),
    n("sopa_nopales_huevo", "Sopa de nopales con huevo", "nopales:120 huevo:100 claras:40 jitomate:80 pasilla:3 cebolla:20 tortilla:30 queso_fresco:12 aceite:2", "Licúa jitomate con chile, ajo y cebolla y fríelo.|Agrega 2 tazas de caldo y los nopales cocidos, 6 min.|Agrega el huevo batido en hilo, moviendo.|Sirve con tortilla y queso.", "El huevo en hilo se cuece al instante y espesa la sopa."),
    n("sopa_champinon_pollo", "Sopa de champiñones con pollo y epazote", "champinon:110 pechuga:95 jitomate:60 guajillo:3 cebolla:20 elote:30 tortilla:30 aceite:3", "Saltea champiñones, cebolla y ajo.|Agrega jitomate licuado con guajillo y 2 tazas de caldo, 8 min.|Agrega elote y pollo.|Termina con epazote.", "Estilo quesadillera: epazote y chile guajillo."),
    n("sopa_espinaca_huevo_panela", "Sopa de espinaca con panela y huevo", "espinaca:100 huevo:50 claras:30 panela:40 papa:70 cebolla:15 tortilla:30 aceite:2", "Cuece la papa en cubitos en caldo 8 min.|Agrega la espinaca y el huevo batido en hilo.|Sirve con panela en cubos.", "La espinaca necesita solo 2 minutos."),
    n("sopa_acelga_garbanzo", "Sopa de acelgas con garbanzo y pollo", "acelga:100 garbanzo:25 pechuga:70 jitomate:60 zanahoria:40 cebolla:15 aceite:3", "Sofríe cebolla, zanahoria y jitomate.|Agrega 2 tazas de caldo y garbanzo cocido, 6 min.|Agrega acelgas y pollo, 4 min.", "Exprime limón al servir."),
    n("sopa_col_pollo", "Sopa de col con pollo y papa", "col:110 pechuga:95 papa:80 zanahoria:40 jitomate:50 cebolla:15 aceite:3", "Sofríe cebolla y jitomate.|Agrega 2 tazas de caldo, papa y zanahoria, 10 min.|Agrega col y pollo, 6 min.", "Muy barata y muy llenadora."),
    n("sopa_poblano_elote_pollo", "Sopa de poblano con elote y pollo", "poblano:80 elote:45 pechuga:90 leche_light:80 cebolla:20 queso_fresco:12 tortilla:30 aceite:2", "Asa y pela el poblano; licúa la mitad con la leche.|Sofríe cebolla y elote, agrega caldo y el licuado, 6 min.|Agrega rajas y pollo.|Sirve con queso.", "Con la mitad licuada y la otra en rajas queda cremosa y con mordida."),
    n("sopa_tortilla_ligera_panela", "Sopa de tortilla ligera con panela", "tortilla:45 jitomate:100 pasilla:5 panela:60 aguacate:20 cebolla:15 huevo:50 aceite:3", "Hornea la tortilla en tiras 8 min.|Licúa jitomate asado, pasilla remojado, ajo y cebolla; fríelo y agrega 2 tazas de caldo.|Sirve con tortilla, panela, huevo cocido y aguacate.", "La tortilla al horno en 8 minutos queda crujiente."),
    n("sopa_frijol_huevo", "Sopa de frijol con huevo y chipotle", "frijol:38 huevo:100 jitomate:50 chipotle:4 cebolla:15 queso_fresco:12 tortilla:30 aceite:2", "Licúa los frijoles con su caldo, jitomate y chipotle.|Fríe todo 6 min.|Cuece los huevos ahí mismo, tapado, 4 min.|Sirve con queso.", "Cena caliente y completa por muy poco."),
    n("sopa_lentejas_cena", "Sopa ligera de lentejas con espinaca y huevo", "lentejas:40 espinaca:60 zanahoria:40 jitomate:60 cebolla:15 huevo:50 queso_fresco:15 aceite:2", "Calienta las lentejas con caldo, zanahoria y jitomate sofrito.|Agrega la espinaca al final.|Sirve con huevo cocido y queso.", "Congela porciones de lentejas cocidas: es la mitad de la cena."),
    n("sopa_letras_pollo_verduras", "Sopa de letras con pollo y verduras", "pasta:32 pechuga:85 jitomate:80 zanahoria:40 calabacita:60 cebolla:15 aceite:3", "Dora la pasta 2 min.|Agrega jitomate licuado con ajo y 2 tazas de caldo.|Agrega las verduras en cubitos, 8 min.|Agrega el pollo.", "Mitad pasta y mitad verdura."),
    n("sopa_fideo_huevo_espinaca", "Sopa de fideo con espinaca y huevo", "pasta:35 huevo:100 claras:20 espinaca:50 jitomate:90 cebolla:15 queso_fresco:10 aceite:3", "Dora el fideo.|Agrega jitomate licuado y 2 tazas de caldo, 8 min.|Agrega la espinaca y los huevos, tapa 4 min.|Sirve con queso.", "El huevo se cuece en la sopa: un solo traste."),
    n("sopa_pescado_ligera", "Sopa de pescado con jitomate y papa", "tilapia:125 papa:90 jitomate:80 guajillo:3 cebolla:20 zanahoria:40 limon:10 aceite:3", "Sofríe cebolla, ajo y jitomate licuado con guajillo.|Agrega 2 tazas de agua, papa y zanahoria, 10 min.|Agrega el pescado en cubos, 5 min.|Sirve con limón.", "El pescado al final, y apaga."),
    n("sopa_albondigas_ligera", "Sopa de albóndigas de pollo con calabacita", "pechuga:100 avena:8 huevo:10 calabacita:100 jitomate:60 zanahoria:40 cebolla:15 arroz:15 aceite:2", "Mezcla la pechuga molida con avena, huevo, ajo y cilantro y forma bolitas.|Hierve jitomate licuado con 2 tazas de caldo y el arroz.|Agrega las albóndigas y las verduras, 14 min.", "Congela las albóndigas crudas: van directo del congelador al caldo."),
    n("sopa_garbanzo_pollo_ligera", "Sopa de garbanzo con pollo, zanahoria y chipotle", "garbanzo:28 pechuga:80 zanahoria:60 jitomate:50 chipotle:4 cebolla:15 aguacate:15 limon:8", "Hierve caldo con jitomate licuado y chipotle.|Agrega zanahoria y garbanzo cocido, 8 min.|Agrega el pollo.|Sirve con aguacate y limón.", "Es el tlalpeño de entre semana."),
    n("consome_pollo_arroz_garbanzo", "Consomé de pollo con garbanzo y pico de gallo", "pollo:95 garbanzo:20 arroz:18 jitomate:40 cebolla:15 chile:4 limon:10 aguacate:15", "Cuece el pollo sin piel con ajo, cebolla y yerbabuena 35 min.|Agrega garbanzo y arroz cocidos.|Sirve con pico de gallo, aguacate y limón.", "Quita la grasa que flota con una cuchara fría."),
    n("caldo_res_ligero_verduras", "Caldo de res ligero con verduras", "res_magra:90 calabacita:80 zanahoria:50 chayote:80 elote:40 cebolla:15 limon:8 tortilla:30", "Cuece la carne con ajo y cebolla 40 min en olla exprés.|Agrega elote y zanahoria, 8 min.|Agrega calabacita y chayote, 8 min.|Sirve con limón.", "Con el caldo de la comida solo agregas verdura."),
    n("sopa_ejotes_huevo", "Sopa de ejotes con huevo y jitomate", "ejotes:100 huevo:100 claras:30 jitomate:80 papa:60 cebolla:15 queso_fresco:12 aceite:2", "Sofríe cebolla y jitomate.|Agrega 2 tazas de caldo, papa y ejotes, 10 min.|Agrega el huevo batido en hilo.|Sirve con queso.", "Pica los ejotes delgados: se cuecen en la mitad del tiempo."),
    n("sopa_soya_verduras", "Sopa de verduras con soya y elote", "soya:32 calabacita:80 elote:40 zanahoria:50 jitomate:70 chile:4 cebolla:15 aceite:3", "Hidrata la soya, exprímela y dórala con cebolla.|Agrega jitomate licuado y 2 tazas de caldo.|Agrega las verduras, 10 min.|Termina con epazote y limón.", "La soya le da cuerpo de carne a la sopa."),
    n("sopa_papa_jamon_espinaca", "Sopa de papa con jamón y espinaca", "papa:130 jamon:70 espinaca:50 leche_light:100 cebolla:20 queso_oaxaca:12 aceite:2", "Sofríe cebolla y jamón picado.|Agrega papa en cubos y caldo, 12 min; machaca un poco.|Agrega leche y espinaca, 3 min.|Sirve con queso.", "Machaca algunas papas en la olla: espesa sin crema."),
]
# cremas: verdura licuada con leche descremada, y la proteina encima
CREMA = {
    "calabacita": ("calabacita", "calabacita:220"), "brocoli": ("brócoli", "brocoli:160"), "zanahoria": ("zanahoria", "zanahoria:180"),
    "elote": ("elote", "elote:95"), "champinon": ("champiñones", "champinon:150"), "espinaca": ("espinaca", "espinaca:130 papa:50"),
    "poblano": ("chile poblano", "poblano:120 papa:50"), "papa": ("papa", "papa:170"), "frijol": ("frijol", "frijol:42"),
    "chayote": ("chayote", "chayote:220"), "coliflor": ("coliflor", "coliflor:180"),
}
ENCIMA = {
    "pollo": ("pollo", "pechuga:75", "el pollo deshebrado"),
    "jamon_queso": ("jamón y queso", "jamon:50 queso_oaxaca:15", "el jamón dorado y el queso"),
    "panela": ("panela y pan tostado", "panela:55 pan_integral:30", "la panela en cubos y el pan tostado"),
    "atun": ("atún", "atun:70", "el atún"),
    "huevo": ("huevo y queso fresco", "huevo:100 queso_fresco:15", "el huevo cocido picado y el queso"),
}
CREMAS = ("calabacita:pollo calabacita:panela calabacita:jamon_queso brocoli:pollo brocoli:jamon_queso brocoli:panela zanahoria:pollo "
          "zanahoria:panela elote:pollo elote:jamon_queso elote:panela champinon:pollo champinon:huevo espinaca:huevo "
          "espinaca:pollo espinaca:panela poblano:pollo poblano:panela papa:atun papa:jamon_queso papa:pollo frijol:huevo "
          "frijol:panela chayote:pollo chayote:jamon_queso coliflor:pollo coliflor:jamon_queso")


def _cremas() -> list[Variante]:
    out = []
    for x in CREMAS.split():
        v, e = x.split(":")
        dicho, g_v = CREMA[v]
        con, g_e, poner = ENCIMA[e]
        base = "leche_light:120 cebolla:15 aceite:2" if v == "frijol" else "leche_light:200 cebolla:20 aceite:2"
        cocer = ("Licúa los frijoles con su caldo, la leche y la cebolla sofrita." if v == "frijol" else
                 f"Cuece {'el' if v in ('elote', 'brocoli', 'poblano', 'chayote') else 'los' if v == 'champinon' else 'la'} {dicho} con la cebolla en poca agua hasta que se ablande y licúa todo con la leche.")
        out.append(Variante(f"crema_{v}_{e}", f"Crema de {dicho} con {con}", T, ing(g_v, base, g_e),
                            pasos(cocer, "Hierve la crema 4 min a fuego bajo, con sal y pimienta.", f"Sirve con {poner} encima."), (),
                            "Espesa con la misma verdura: leche descremada y nada de harina ni crema."))
    return out

# ── huevos de cena, con verdura ──────────────────────────────────────────────
HUEVOS = [
    n("omelette_nopales_ensalada", "Omelette de nopales con ensalada de jitomate", "huevo:100 claras:60 nopales:100 jitomate:80 cebolla:15 queso_fresco:15 limon:5 aceite:3", "Asa los nopales en tiras 6 min.|Cuaja los huevos con las claras, rellena y dobla.|Sirve con jitomate, cebolla y limón.", "Sin tortilla y llenadora.", "bajo_carbos"),
    n("omelette_atun_espinaca", "Omelette de atún con espinaca", "huevo:100 claras:30 atun:50 espinaca:60 jitomate:50 aceite:3", "Saltea la espinaca 2 min y mézclala con el atún.|Cuaja los huevos, rellena y dobla.|Sirve con jitomate.", "Mucha proteína y pocas calorías: buena para después de entrenar tarde.", "bajo_carbos"),
    n("omelette_rajas_elote_cena", "Omelette de rajas con elote y ensalada", "huevo:100 claras:50 poblano:60 elote:35 queso_oaxaca:15 lechuga:50 limon:5 aceite:3", "Saltea las rajas con el elote.|Cuaja los huevos, rellena con rajas y queso y dobla.|Sirve con ensalada.", "Fuego bajo y tapa: queda esponjoso."),
    n("omelette_verduras_panela_cena", "Omelette de calabacita y champiñones con panela", "huevo:100 claras:40 calabacita:80 champinon:50 panela:30 jitomate:50 aceite:3", "Saltea calabacita y champiñones 5 min.|Cuaja los huevos, rellena con verdura y panela y dobla.|Sirve con jitomate.", "Dora la verdura antes o el omelette suelta agua.", "bajo_carbos"),
    n("huevos_caldillo_calabacita", "Huevos en caldillo de jitomate con calabacita", "huevo:100 claras:50 jitomate:120 calabacita:110 cebolla:15 chile:4 tortilla:30 aceite:2", "Licúa jitomate con chile y ajo y hiérvelo con la calabacita, 7 min.|Rompe los huevos y las claras dentro y tapa 4 min.|@T", "Un solo sartén y casi sin aceite."),
    n("huevos_verde_nopales_cena", "Huevos ahogados en salsa verde con nopales", "huevo:100 claras:50 tomate_verde:120 nopales:100 cebolla:15 chile:6 tortilla:30 aceite:2", "Licúa los tomates verdes cocidos con chile y cilantro y hiérvelos con los nopales, 6 min.|Rompe los huevos y las claras dentro y tapa 4 min.|@T", "El cilantro al final para que no se amargue."),
    n("huevo_acelga_papa", "Revuelto de acelgas con papa y huevo", "huevo:100 claras:50 acelga:110 papa:90 cebolla:15 queso_fresco:12 aceite:3", "Dora la papa cocida en cubitos con la cebolla.|Agrega las acelgas picadas 3 min.|Agrega los huevos y las claras y revuelve.|Termina con queso.", "Con quelites queda todavía mejor."),
    n("huevos_sarten_frijol_panela", "Huevos al sartén con jitomate, frijol y panela", "huevo:100 jitomate:100 frijol:22 panela:30 cebolla:15 tortilla:30 aceite:2", "Sofríe jitomate y cebolla 5 min.|Agrega los frijoles machacados.|Rompe los huevos encima, tapa 4 min y termina con panela.|@T", "Tapado se cuecen por arriba sin voltearlos."),
    n("muffins_huevo_cena", "Muffins de huevo con jamón, verdura y ensalada", "huevo:100 claras:60 jamon:35 espinaca:40 pimiento:30 lechuga:50 jitomate:50 limon:5", "Reparte jamón y verdura picada en moldes.|Vacía los huevos con las claras batidos.|Hornea 18 min a 180 °C (12 en la freidora de aire).|Sirve con ensalada.", "Haz para 3 días y recaliéntalos 40 segundos.", "bajo_carbos"),
    n("tortilla_espanola_ligera", "Tortilla de papa y calabacita con ensalada", "huevo:100 claras:70 papa:80 calabacita:70 cebolla:25 lechuga:50 jitomate:40 aceite:4", "Cuece papa, calabacita y cebolla en láminas, tapadas a fuego bajo, 10 min.|Mezcla con los huevos y las claras.|Cuaja 5 min por lado.|Sirve con ensalada.", "La mitad de papa y la mitad de calabacita: más ligera."),
    n("huevos_cocidos_guacamole", "Huevos rellenos de guacamole con pepino", "huevo:100 claras:60 aguacate:40 jitomate:40 cebolla:10 limon:8 pepino:90 galletas_saladas:14", "Cuece los huevos 10 min y pártelos.|Mezcla las yemas con aguacate, jitomate, cebolla y limón.|Rellénalos y sirve con pepino, las claras cuajadas y galletas.", "Cambia la mayonesa por aguacate y sales ganando."),
]

# ── a la plancha, ligero y con verdura ───────────────────────────────────────
PLANCHA = {
    "pechuga": ("Pechuga asada", "pechuga:120 aceite:3 limon:5", "Asa la pechuga con ajo y limón 4 min por lado y déjala reposar."),
    "pescado": ("Pescado asado", "tilapia:150 aceite:4 limon:8", "Asa el pescado con ajo y sal 3 min por lado y termina con limón."),
    "cerdo": ("Lomo de cerdo asado", "cerdo:115 aceite:3 limon:5", "Asa el lomo en bisteces delgados 3 min por lado."),
    "bistec": ("Bistec asado", "res_magra:105 aceite:3 limon:5", "Asa el bistec 2 min por lado a fuego muy alto."),
}
LADO = {
    "calabacita": ("calabacitas y elote", "calabacita:120 elote:40 cebolla:15", "Cocina calabacita, elote y cebolla tapados 7 min."),
    "nopales": ("ensalada de nopales", "nopales:130 jitomate:60 cebolla:15 queso_fresco:12 tortilla:30", "Mezcla nopales cocidos, jitomate, cebolla y queso."),
    "ensalada": ("ensalada y aguacate", "lechuga:70 pepino:70 jitomate:60 aguacate:30", "Pica la ensalada y alíñala con limón y sal."),
    "pure_camote": ("puré de camote", "camote:150 leche_light:20", "Cuece el camote 8 min en el microondas y machácalo con la leche."),
    "ejotes": ("ejotes al jitomate", "ejotes:110 jitomate:60 cebolla:15 tortilla:30", "Cuece los ejotes 6 min y saltéalos con jitomate y cebolla."),
    "brocoli": ("brócoli al ajo", "brocoli:140 tortilla:45", "Saltea el brócoli con ajo y 2 cucharadas de agua, 5 min."),
    "col": ("ensalada de col y zanahoria", "col:100 zanahoria:40 yogur_griego:25", "Rebana la col, ralla la zanahoria y alíñalas con yogur y limón."),
    "chayote": ("chayote y queso", "chayote:170 queso_fresco:15 tortilla:30", "Cuece el chayote en gajos 12 min y ponle queso y orégano."),
    "papa": ("papa al horno y pepino", "papa:140 pepino:80 yogur_griego:20", "Cuece la papa entera 7 min en el microondas; sírvela con yogur y pepino."),
    "champinon": ("champiñones y espinaca", "champinon:90 espinaca:60 cebolla:15 tortilla:30", "Saltea champiñones y cebolla 5 min y agrega la espinaca."),
    "elote": ("elote asado y ensalada", "elote:85 lechuga:50 jitomate:50", "Asa el elote 10 min y pica la ensalada."),
    "coliflor": ("puré de coliflor", "coliflor:180 leche_light:40 queso_fresco:12 tortilla:30", "Cuece la coliflor 8 min y licúala con la leche y el queso."),
    "betabel": ("betabel y naranja", "betabel:90 naranja:80 lechuga:30", "Mezcla el betabel cocido con gajos de naranja y lechuga."),
    "frijol": ("frijoles y pico de gallo", "frijol:28 jitomate:60 cebolla:15 chile:3 tortilla:30", "Calienta los frijoles y haz el pico de gallo."),
}
PLANCHAS = {
    "pechuga": "calabacita nopales pure_camote ejotes col chayote papa elote coliflor betabel frijol champinon",
    "pescado": "calabacita nopales ensalada pure_camote col chayote papa champinon elote coliflor frijol",
    "cerdo": "calabacita nopales pure_camote ejotes brocoli col papa ensalada betabel elote",
    "bistec": "calabacita ensalada ejotes brocoli papa champinon col",
}


def _plancha() -> list[Variante]:
    out = []
    for k, lista in PLANCHAS.items():
        carne, gramos, hacer = PLANCHA[k]
        for x in lista.split():
            con, g_l, p_l = LADO[x]
            out.append(Variante(f"cena_{k}_{x}", f"{carne} con {con}", T, ing(gramos, g_l), pasos(p_l, hacer), (),
                                "Cena de sartén en 15 minutos: primero la verdura, la carne al último."))
    return out


# ── rellenos, pizzas de tortilla, nachos y otros ─────────────────────────────
RELLENOS = [
    n("papa_microondas_pollo", "Papa rellena de pollo con yogur y rajas", "papa:170 pechuga:80 poblano:40 yogur_griego:35 queso_oaxaca:12 cebolla:10", "Cuece la papa entera 7 min en el microondas.|Saltea pollo deshebrado, rajas y cebolla.|Abre la papa, rellénala y pon yogur y queso.", "Come la cáscara: es fibra gratis."),
    n("papa_microondas_atun", "Papa rellena de atún con elote", "papa:170 atun:80 elote:30 yogur_griego:35 limon:5 cebolla:10", "Cuece la papa entera 7 min en el microondas.|Mezcla atún, elote, yogur y limón.|Abre la papa y rellénala.", "Diez minutos y sin estufa."),
    n("papa_microondas_frijol_queso", "Papa rellena de frijol con queso y pico de gallo", "papa:170 frijol:25 queso_oaxaca:38 jitomate:50 cebolla:10 yogur_griego:35", "Cuece la papa entera 7 min en el microondas.|Rellénala de frijoles y queso y caliéntala 1 min más.|Termina con pico de gallo y yogur.", "Sin carne y con la proteína completa."),
    n("papa_microondas_jamon_brocoli", "Papa rellena de jamón, brócoli y queso", "papa:170 jamon:60 brocoli:80 queso_oaxaca:20 yogur_griego:30", "Cuece la papa entera 7 min en el microondas.|Cuece el brócoli picado 2 min con un poco de agua.|Rellena con jamón, brócoli y queso y termina con yogur.", "El yogur griego sustituye la crema."),
    n("camote_relleno_pollo", "Camote relleno de pollo al chipotle", "camote:170 pechuga:85 jitomate:40 chipotle:4 cebolla:15 yogur_griego:25", "Cuece el camote entero 8 min en el microondas.|Calienta el pollo con jitomate licuado y chipotle, 6 min.|Rellena el camote y termina con yogur.", "Lo dulce del camote con el chipotle: mejor que un postre."),
    n("calabacitas_rellenas_pollo_cena", "Calabacitas rellenas de pollo y queso", "calabacita:220 pechuga:80 queso_oaxaca:20 jitomate:50 cebolla:15 elote:25 aceite:2", "Precuece las calabacitas 3 min en el microondas y ahuécalas.|Saltea la pulpa con cebolla, jitomate, elote y pollo.|Rellena, pon queso y gratina 8 min (5 en la freidora de aire).", "La pulpa también va al relleno."),
    n("calabacitas_rellenas_requeson", "Calabacitas rellenas de requesón y elote", "calabacita:220 requeson:110 elote:40 poblano:30 huevo:25 queso_fresco:12 cebolla:10", "Precuece las calabacitas 3 min en el microondas y ahuécalas.|Mezcla la pulpa con requesón, elote, rajas y huevo.|Rellena, pon queso y hornea 12 min a 190 °C.", "Ligera y cremosa a la vez."),
    n("calabacitas_rellenas_huevo", "Calabacitas rellenas de huevo con jamón", "calabacita:220 huevo:100 claras:20 jamon:35 jitomate:50 cebolla:10", "Precuece las calabacitas 3 min en el microondas y ahuécalas.|Pon jamón y jitomate y vacía el huevo batido.|Hornea 14 min a 180 °C (9 en la freidora de aire).", "Sirven igual para el desayuno.", "bajo_carbos"),
    n("pimientos_rellenos_atun_cena", "Pimientos rellenos de atún y arroz", "pimiento:180 atun:80 arroz:20 jitomate:50 elote:25 queso_oaxaca:12 cebolla:10", "Mezcla arroz cocido, atún, jitomate, elote y cebolla.|Rellena los pimientos y pon queso.|Hornea 20 min a 190 °C (12 en la freidora de aire).", "Con el arroz que sobró de la comida."),
    n("pimientos_rellenos_huevo", "Pimientos rellenos de huevo y queso", "pimiento:180 huevo:100 claras:30 queso_oaxaca:18 espinaca:40 cebolla:10", "Parte los pimientos a la mitad.|Pon espinaca y cebolla y vacía el huevo batido.|Pon queso y hornea 18 min a 190 °C.", "El pimiento hace de molde: nada se pega.", "bajo_carbos"),
    n("poblano_relleno_pollo_elote", "Chile poblano relleno de pollo con elote", "poblano:140 pechuga:85 elote:35 yogur_griego:35 cebolla:15 queso_fresco:12 tortilla:30", "Asa y pela el chile.|Saltea cebolla, elote y pollo deshebrado.|Rellena el chile y báñalo con yogur sin hervir; termina con queso.", "Sin capear y sin crema: se siente el chile."),
    n("poblano_relleno_frijol_panela", "Chile poblano relleno de frijol y panela", "poblano:140 frijol:28 panela:55 jitomate:80 cebolla:15 tortilla:30 aceite:2", "Asa y pela el chile.|Rellénalo de frijoles y panela.|Caliéntalo en salsa de jitomate 5 min.", "También frío, con cebolla desflemada."),
    n("aguacate_relleno_atun", "Aguacate relleno de atún con pepino y galletas", "aguacate:75 atun:90 jitomate:50 cebolla:10 limon:10 pepino:80 galletas_saladas:14", "Mezcla el atún con jitomate, cebolla y limón.|Rellena medio aguacate.|Sirve con pepino y galletas saladas.", "Medio aguacate es la porción: grasa buena, pero cuenta."),
    n("nopales_rellenos_queso", "Nopales rellenos de frijol y panela", "nopales:200 frijol:28 panela:50 jitomate:70 cebolla:15 huevo:25 aceite:3", "Asa los nopales enteros 4 min por lado.|Rellena de a dos con frijol y panela, ciérralos con palillos y pásalos por huevo.|Dóralos y sirve con salsa de jitomate.", "El Platillo Sabio de Profeco, en versión de cena."),
    n("jitomates_rellenos_atun", "Jitomates rellenos de atún con ensalada", "jitomate:180 atun:95 zanahoria:30 elote:30 yogur_griego:30 lechuga:40 limon:6 galletas_saladas:14", "Ahueca los jitomates.|Mezcla atún, zanahoria rallada, elote, yogur y limón.|Rellénalos y sirve sobre lechuga con galletas.", "Cuando el jitomate esté barato y maduro."),
    n("pizza_tortilla_jamon_pina", "Pizza de tortilla con jamón y piña", "tortilla_harina:52 jamon:60 pina:50 jitomate:60 queso_oaxaca:35", "Unta las tortillas con salsa de jitomate con orégano.|Pon queso, jamón y piña.|Tapa en el comal 4 min o 5 min en la freidora de aire.", "Tortilla de base: queda delgada y crujiente."),
    n("pizza_tortilla_champinon", "Pizza de tortilla con champiñones, pimiento y pollo", "tortilla_harina:52 pechuga:55 champinon:50 pimiento:35 jitomate:60 queso_oaxaca:28", "Saltea champiñones y pimiento.|Unta las tortillas con salsa de jitomate con orégano.|Pon queso, pollo y verdura y tapa en el comal 4 min.", "Verdura salteada antes para que no moje la tortilla."),
    n("pizza_tortilla_atun", "Pizza de tortilla con atún, pimiento y cebolla", "tortilla_harina:52 atun:70 pimiento:35 cebolla:15 jitomate:60 queso_oaxaca:28", "Unta las tortillas con salsa de jitomate con orégano.|Pon queso, atún, pimiento y cebolla.|Tapa en el comal 4 min.", "Atún bien escurrido."),
    n("pizza_bolillo_pollo", "Pan pizza en bolillo con pollo y pimiento", "bolillo:65 pechuga:65 pimiento:35 jitomate:60 queso_oaxaca:25 champinon:30", "Parte el bolillo y quítale el migajón.|Unta salsa de jitomate y pon pollo, verdura y queso.|Gratina 6 min a 200 °C (4 en la freidora de aire).", "El molletito que les gusta a todos."),
    n("nachos_frijol_res", "Nachos horneados con carne, frijol y pico de gallo", "tortilla:60 res:75 frijol:18 queso_oaxaca:15 jitomate:60 cebolla:15 chile:4", "Corta las tortillas en triángulos y hornéalas 8 min.|Dora la carne con cebolla y quita la grasa.|Arma con frijol, carne, queso y pico de gallo.", "Totopos de tu tortilla: sin la sal ni el aceite de los de bolsa."),
    n("nachos_atun_guacamole", "Nachos horneados con atún y guacamole", "tortilla:60 atun:85 aguacate:35 jitomate:50 cebolla:10 limon:8 chile:4", "Corta las tortillas en triángulos y hornéalas 8 min.|Haz el guacamole.|Mezcla el atún con jitomate, limón y chile y arma.", "En freidora de aire los totopos tardan 5 minutos."),
    n("esquites_pollo_queso", "Esquites con pollo, queso y yogur", "elote:120 pechuga:80 yogur_griego:35 queso_fresco:15 limon:10 mayonesa:4", "Cuece los granos de elote con epazote 10 min.|Agrega el pollo en cubitos.|Mezcla yogur, mayonesa y limón y sirve con queso y chile.", "Yogur griego y solo un toque de mayonesa: saben a los de la esquina."),
    n("esquites_jamon_panela", "Esquites con jamón y panela", "elote:120 jamon:60 panela:35 yogur_griego:40 limon:10", "Cuece los granos de elote con epazote 10 min.|Agrega jamón y panela en cubos.|Sirve con yogur, limón y chile.", "El elote entero es cereal: hoy no necesitas tortilla."),
    n("chayotes_rellenos_queso", "Chayotes rellenos de jamón y queso", "chayote:230 jamon:60 queso_oaxaca:28 leche_light:40 cebolla:15 pan_molido:8", "Cuece los chayotes partidos 20 min (8 en el microondas) y ahuécalos.|Mezcla la pulpa con jamón, cebolla y leche.|Rellena, pon queso y pan molido y gratina 8 min.", "El chayote es de lo más barato del mercado todo el año."),
    n("chayotes_rellenos_atun", "Chayotes rellenos de atún", "chayote:230 atun:80 jitomate:50 elote:30 cebolla:15 queso_oaxaca:15 aceite:2", "Cuece los chayotes partidos 20 min (8 en el microondas) y ahuécalos.|Saltea la pulpa con jitomate, elote, cebolla y atún.|Rellena, pon queso y gratina 6 min.", "Come también la semilla cocida: sabe a almendra."),
]

# ── guisos ligeros sin mucha vuelta ──────────────────────────────────────────
GUISADOS = [
    n("champinones_salsa_verde_panela", "Champiñones en salsa verde con panela", "champinon:130 tomate_verde:110 chile:6 cebolla:15 panela:75 tortilla:45 aceite:3", "Saltea los champiñones con cebolla hasta que se sequen.|Agrega la salsa verde licuada, 6 min.|Agrega la panela en cubos.|@T", "La panela no se funde: queda en cubitos suaves."),
    n("calabacitas_rajas_panela", "Calabacitas con rajas, elote, panela y frijol", "calabacita:150 poblano:60 elote:35 panela:62 frijol:18 cebolla:15 tortilla:30 aceite:3", "Saltea cebolla, rajas y elote 4 min.|Agrega la calabacita y tapa 6 min.|Agrega los frijoles cocidos y la panela en cubos.|@T", "Receta de fonda sin carne, para cenar ligero."),
    n("nopales_roja_huevo_cocido", "Nopales en salsa roja con huevo cocido y frijol", "nopales:150 jitomate:80 guajillo:5 cebolla:15 huevo:100 frijol:22 tortilla:30 aceite:3", "Licúa jitomate asado con guajillo remojado y ajo; fríe la salsa.|Agrega los nopales cocidos, 6 min.|Sirve con huevo cocido y frijoles.|@T", "Enjuaga los nopales con agua fría después de cocerlos."),
    n("ejotes_pollo_jitomate", "Ejotes guisados con pollo y jitomate", "ejotes:120 pechuga:95 jitomate:90 cebolla:20 tortilla:45 aceite:3", "Dora el pollo en tiras 4 min.|Agrega cebolla, jitomate y ejotes cocidos, 7 min.|@T", "Una cena completa en un sartén."),
    n("coliflor_queso_jamon", "Coliflor gratinada con jamón", "coliflor:200 jamon:70 queso_oaxaca:28 leche_light:60 cebolla:15 pan_molido:8", "Cuece la coliflor 6 min.|Mézclala con jamón, cebolla y leche.|Pon queso y pan molido y gratina 8 min a 200 °C.", "Gratinada le gusta hasta a quien no come coliflor."),
    n("brocoli_huevo_queso_gratinado", "Brócoli gratinado con huevo y queso", "brocoli:180 huevo:100 claras:30 queso_oaxaca:25 leche_light:40 pan_integral:30", "Cuece el brócoli 4 min.|Bate huevo, claras y leche y vacíalo encima.|Pon queso y hornea 15 min a 190 °C.|Sirve con pan tostado.", "Brócoli apenas cocido: verde y con mordida."),
    n("espinacas_garbanzo_huevo", "Espinacas con garbanzo y huevo", "espinaca:130 garbanzo:28 huevo:100 jitomate:60 cebolla:15 pan_integral:30 aceite:3", "Sofríe cebolla, ajo y jitomate.|Agrega garbanzo cocido y espinaca, 4 min.|Rompe los huevos encima y tapa 4 min.|Sirve con pan.", "Hierro, fibra y proteína en un plato barato."),
    n("lentejas_nopales_panela_cena", "Lentejas con nopales y panela", "lentejas:42 nopales:100 panela:45 jitomate:60 cebolla:15 tortilla:30 aceite:3", "Sofríe jitomate y cebolla.|Agrega lentejas y nopales cocidos, 6 min.|Termina con panela.|@T", "Con las lentejas ya cocidas está en 10 minutos."),
    n("frijoles_queso_nopal_cena", "Frijoles caldosos con nopales, panela y salsa", "frijol:42 nopales:80 panela:50 jitomate:50 chile:4 cebolla:15 tortilla:30", "Calienta los frijoles con bastante caldo.|Agrega los nopales cocidos, 5 min.|Sirve con panela, salsa y cebolla.|@T", "La cena más barata y más mexicana que hay."),
    n("soya_calabacita_cena", "Soya guisada con calabacita y jitomate", "soya:34 calabacita:130 jitomate:80 cebolla:20 chile:4 tortilla:45 aceite:4", "Hidrata la soya, exprímela y dórala con cebolla.|Agrega jitomate y calabacita, tapa 7 min.|@T", "Rinde un plato grande con pocas calorías."),
    n("pollo_calabacita_jitomate_cena", "Pollo con calabacita en jitomate", "pechuga:110 calabacita:140 jitomate:80 cebolla:20 elote:30 tortilla:30 aceite:3", "Dora el pollo en cubos 5 min.|Agrega cebolla, jitomate y elote, 4 min.|Agrega la calabacita, tapa 6 min.|@T", "Corta todo del mismo tamaño para que se cueza parejo."),
    n("sardina_nopales_guisada", "Sardinas guisadas con nopales", "sardina:110 nopales:120 jitomate:60 cebolla:20 chile:4 tortilla:45 aceite:2", "Sofríe cebolla, chile y jitomate.|Agrega los nopales cocidos, 5 min.|Agrega la sardina con su salsa y calienta sin romperla.|@T", "Omega 3 y calcio por menos de lo que cuesta un refresco."),
    n("salchicha_verduras_sarten", "Salchicha con brócoli, papa, pimiento y huevo", "salchicha:85 huevo:50 claras:20 brocoli:90 papa:80 pimiento:40 cebolla:15 aceite:2", "Dora la salchicha y la papa cocida.|Agrega pimiento, cebolla y brócoli con 2 cucharadas de agua, 6 min.|Agrega el huevo y las claras batidos y revuelve.", "Sin sal: la salchicha ya trae."),
    n("cerdo_calabacita_verde_cena", "Cerdo en salsa verde con calabacita (ligero)", "cerdo:105 calabacita:130 tomate_verde:100 chile:6 cebolla:15 tortilla:30 aceite:2", "Dora el cerdo en tiras delgadas 6 min.|Agrega la salsa verde licuada y la calabacita, 8 min.|@T", "En tiras delgadas el lomo se cuece en minutos."),
]

# ── cenas dulces y frias ─────────────────────────────────────────────────────
DULCES = [
    n("avena_cena_platano_canela", "Avena con leche, plátano, cacahuate y yogur griego", "avena:36 leche_light:220 platano:70 yogur_griego:80 cacahuate:8", "Hierve la avena en la leche con canela 5 min.|Sirve con plátano y el yogur.", "Tibia y antes de dormir cae muy bien."),
    n("avena_cena_pera", "Avena con leche, pera y almendras", "avena:38 leche_light:220 pera:100 almendra:10 yogur_griego:80", "Hierve la avena en la leche con canela 5 min.|Sirve con pera en cubos, almendras y yogur.", "Cuece la mitad de la pera con la avena: endulza sola."),
    n("avena_cena_claras_manzana", "Avena con claras, manzana y canela", "avena:40 claras:110 leche_light:150 manzana:90 nuez:7", "Hierve la avena en la leche con manzana y canela.|Baja el fuego y agrega las claras batidas moviendo 1 min.|Termina con nuez.", "Las claras no se notan y suben la proteína."),
    n("griego_cena_papaya_amaranto", "Yogur griego con papaya, amaranto y chía", "yogur_griego:190 papaya:140 amaranto:15 chia:5", "Pica la papaya.|Sirve con yogur, amaranto y chía.", "La papaya de noche cae ligera."),
    n("griego_cena_guayaba", "Yogur griego con guayaba y avena tostada", "yogur_griego:190 guayaba:100 avena:22 cacahuate:8", "Tuesta la avena en el sartén 3 min.|Pica la guayaba.|Sirve con yogur y cacahuate.", "Dos guayabas dan la vitamina C de todo el día."),
    n("griego_cena_mandarina", "Yogur griego con mandarina y nuez", "yogur_griego:200 mandarina:140 nuez:10 avena:15", "Separa la mandarina en gajos.|Sirve con yogur, avena y nuez.", "De temporada en invierno."),
    n("licuado_griego_platano_cena", "Licuado de plátano con yogur griego y canela", "leche_light:250 yogur_griego:110 platano:80 avena:15", "Pon todo en la licuadora con canela.|Licúa 40 segundos.", "Si llegas sin hambre después de entrenar, es la salida."),
    n("licuado_griego_guayaba_cena", "Licuado de guayaba con yogur griego", "leche_light:250 yogur_griego:120 guayaba:110 avena:18", "Licúa la guayaba con la leche y cuela.|Regresa a la licuadora con yogur y avena, 30 segundos.", "Colada queda sin semillas."),
    n("licuado_griego_papaya_cena", "Licuado de papaya con yogur griego y avena", "leche_light:250 yogur_griego:120 papaya:150 avena:20", "Pon todo en la licuadora.|Licúa 40 segundos.", "Usa papaya bien madura y no necesitas azúcar."),
    n("cereal_leche_huevo_cena", "Cereal con leche y huevos cocidos", "cereal:30 leche_light:220 huevo:100 fresa:60", "Cuece los huevos 10 min.|Sirve el cereal con leche y fresas.", "El huevo es lo que hace que esta cena sí llene."),
    n("pan_requeson_pera", "Pan tostado con requesón y pera", "pan_integral:60 requeson:110 pera:90 nuez:6", "Tuesta el pan.|Unta el requesón.|Pon la pera en rebanadas, canela y nuez.", "Dulce sin azúcar agregada."),
    n("pan_cacahuate_platano_griego", "Pan con crema de cacahuate, plátano y yogur griego", "pan_integral:30 crema_cacahuate:14 platano:70 yogur_griego:140", "Tuesta el pan y úntalo de crema de cacahuate.|Pon el plátano en rodajas.|Sirve con el yogur.", "Mide la crema de cacahuate: una cucharada rasa."),
    n("cafe_leche_sandwich_pollo", "Vaso de leche con medio sándwich de pollo", "leche_light:250 pan_integral:45 pechuga:60 jitomate:30 lechuga:10 aguacate:12", "Arma el sándwich con pollo cocido, jitomate, lechuga y aguacate.|Sirve con la leche tibia con canela.", "La merienda de toda la vida, con más proteína."),
    n("quesadilla_leche_cena", "Quesadillas de queso con un vaso de leche", "tortilla:60 queso_oaxaca:40 leche_light:250", "Rellena las tortillas de queso y dóralas en el comal.|Sirve con la leche.", "Suma pepino o jícama con limón si tienes más hambre."),
    n("fruta_cottage_cena", "Papaya con queso cottage y granola", "papaya:170 cottage:170 granola:14", "Pica la papaya.|Sirve con el queso cottage y la granola.", "Fresca y lista en 3 minutos."),
]

VARIANTES: list[Variante] = [*_tacos(), *OTROS_TACOS, *TOSTADAS, *QUESADILLAS, *PAN, *ENSALADAS, *SOPAS, *_cremas(), *HUEVOS,
                             *_plancha(), *RELLENOS, *GUISADOS, *DULCES]
