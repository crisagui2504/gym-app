"""Colaciones: variaciones de diario (ver variantes_mx.py).

La mayoria trae unos 20 g de proteina (la 4.a toma del dia); al final van las
ligeras de fruta y verdura, para las estrategias que no la piden.
"""
from __future__ import annotations

from variantes_mx import Variante, ing, pasos, var

T = "colacion"


def s(id_: str, nombre: str, ingredientes: str, hacer: str, como: str = "", tags: str = "") -> Variante:
    return var(id_, nombre, T, ingredientes, hacer, tags, como)


# ── yogur griego con algo ────────────────────────────────────────────────────
GRIEGO = {
    "papaya": ("papaya y limón", "papaya:120 limon:5"), "manzana": ("manzana y canela", "manzana:90"),
    "pera": ("pera y nuez", "pera:90 nuez:6"), "guayaba": ("guayaba", "guayaba:90"), "uva": ("uvas", "uva:80"),
    "mandarina": ("mandarina", "mandarina:120"), "pina": ("piña", "pina:110"), "melon": ("melón", "melon:130"),
    "amaranto": ("amaranto y canela", "amaranto:18"), "avena": ("avena tostada y plátano", "avena:15 platano:50"),
    "almendra": ("almendras", "almendra:12"), "cereal": ("cereal de maíz", "cereal:20"),
    "marias": ("galletas Marías", "galletas_maria:18"), "toronja": ("toronja", "toronja:130"),
    "platano_cacahuate": ("plátano y cacahuate", "platano:60 cacahuate:10"),
}
LICUADO = {
    "platano": ("plátano", "platano:80"), "papaya": ("papaya", "papaya:140"), "mango": ("mango", "mango:90"),
    "guayaba": ("guayaba", "guayaba:90"), "manzana_avena": ("manzana y avena", "manzana:80 avena:12"),
    "melon": ("melón", "melon:140"), "pina": ("piña", "pina:110"), "pera": ("pera y canela", "pera:100"),
    "platano_cacahuate": ("plátano y crema de cacahuate", "platano:60 crema_cacahuate:10"),
    "platano_cafe": ("plátano y café", "platano:70 avena:10"),
}


def _griego() -> list[Variante]:
    out = [s(f"col_griego_{k}_v", f"Yogur griego con {dicho}", f"yogur_griego:205 {g}", "Pica la fruta.|Sirve sobre el yogur.",
             "El yogur griego natural trae casi el triple de proteína que el normal.") for k, (dicho, g) in GRIEGO.items()]
    out += [s(f"col_licuado_{k}_v", f"Licuado de {dicho} con yogur griego", f"yogur_griego:140 leche_light:200 {g}",
              "Pon todo en la licuadora.|Licúa 40 segundos y tómalo frío.", "Con hielo rinde un vaso grande.") for k, (dicho, g) in LICUADO.items()]
    return out


CON_LECHE = [
    s("col_dip_griego_verdura", "Dip de yogur griego con pepino, zanahoria y jícama", "yogur_griego:205 pepino:80 zanahoria:50 jicama:60 limon:8", "Mezcla el yogur con ajo, limón, sal y eneldo o cilantro.|Sirve con la verdura en bastones.", "Salado también funciona: es como el tzatziki."),
    s("col_dip_griego_chipotle", "Dip de yogur al chipotle con galletas y pepino", "yogur_griego:190 chipotle:5 limon:6 galletas_saladas:18 pepino:80", "Licúa el yogur con chipotle, ajo y limón.|Sirve con pepino y galletas.", "Guárdalo 3 días en el refri."),
    s("col_gelatina_griego_fresa", "Gelatina de yogur griego con fresas", "yogur_griego:195 fresa:80 leche_light:60", "Hidrata 1 sobre de grenetina en la leche y caliéntala sin hervir.|Mézclala con el yogur y las fresas picadas.|Refrigera 3 horas.", "Haz 4 vasitos de una vez: duran 4 días."),
    s("col_gelatina_griego_mandarina", "Gelatina de yogur griego con mandarina", "yogur_griego:195 mandarina:100 leche_light:60", "Hidrata 1 sobre de grenetina en la leche y caliéntala sin hervir.|Mézclala con el yogur y los gajos de mandarina.|Refrigera 3 horas.", "Sin azúcar: la fruta endulza."),
    s("col_paletas_griego_mango", "Paletas de yogur griego con mango", "yogur_griego:195 mango:90 leche_light:50", "Licúa el mango con la leche.|Mézclalo con el yogur y viértelo en moldes.|Congela 4 horas.", "Para el calor: son helado con proteína."),
    s("col_paletas_griego_platano", "Paletas de yogur griego con plátano y cacahuate", "yogur_griego:190 platano:70 cacahuate:8 leche_light:50", "Licúa el plátano con la leche.|Mézclalo con el yogur y el cacahuate y viértelo en moldes.|Congela 4 horas.", "El plátano muy maduro las deja cremosas."),
    s("col_avena_griego_fria", "Avena remojada con yogur griego y canela", "yogur_griego:170 avena:20 leche_light:80", "Mezcla todo con canela en un vaso.|Déjalo en el refri 2 horas o toda la noche.", "Se lleva en el mismo vaso."),
    s("col_leche_pan_panela", "Vaso de leche con pan tostado y panela", "leche_light:250 pan_integral:30 panela:40", "Tuesta el pan y ponle la panela.|Sirve con la leche.", "Merienda de siempre, con proteína suficiente."),
    s("col_leche_quesadilla", "Vaso de leche con una quesadilla", "leche_light:250 tortilla:30 queso_oaxaca:42", "Dora la quesadilla en el comal.|Sirve con la leche.", "Una sola quesadilla, bien rellena."),
    s("col_leche_huevos", "Vaso de leche con dos huevos cocidos", "leche_light:250 huevo:100", "Cuece los huevos 10 min.|Sirve con la leche.", "Barato y lleno de proteína."),
    s("col_cafe_leche_jamon", "Café con leche y taco de jamón", "leche_light:250 tortilla:30 jamon:60", "Calienta la leche con café y canela.|Dora el jamón y sírvelo en la tortilla.", "El café, si no es muy tarde."),
]

# ── huevo ────────────────────────────────────────────────────────────────────
HUEVO = [
    s("col_huevo_pepino_jicama", "Huevos cocidos con pepino y jícama", "huevo:100 claras:65 pepino:80 jicama:60 limon:8", "Cuece los huevos 10 min; cuaja las claras en el sartén.|Pica la verdura y ponle limón y chile.", "Cuece una docena el domingo: duran 7 días en el refri."),
    s("col_tostada_huevo_pico", "Tostada de huevo con pico de gallo", "huevo:100 claras:60 tostada:12 jitomate:40 cebolla:10 limon:4", "Pica el huevo cocido con las claras cuajadas.|Mezcla con pico de gallo y sirve en la tostada.", "Crujiente si la armas al momento."),
    s("col_taco_huevo_nopal", "Taco de huevo con nopales", "huevo:100 claras:55 nopales:70 tortilla:30 aceite:1", "Asa los nopales en tiras 5 min.|Agrega huevo y claras y revuelve.|Sirve en la tortilla.", "Más grande con pocas calorías."),
    s("col_taco_huevo_ejote", "Taco de huevo con ejotes", "huevo:100 claras:55 ejotes:60 tortilla:30 aceite:1", "Saltea los ejotes cocidos.|Agrega huevo y claras y revuelve.|Sirve en la tortilla.", "Con los ejotes que sobraron."),
    s("col_huevos_rellenos_atun", "Huevos rellenos de atún", "huevo:100 atun:35 limon:5 yogur_griego:15 pepino:60", "Cuece los huevos 10 min y pártelos.|Mezcla las yemas con atún, yogur y limón y rellénalos.|Sirve con pepino.", "Una lata alcanza para tres colaciones."),
    s("col_muffin_huevo_jamon", "Muffins de huevo con jamón y espinaca", "huevo:100 claras:40 jamon:25 espinaca:25", "Bate todo y repártelo en moldes.|Hornea 16 min a 180 °C (10 en la freidora de aire).", "Haz una charola: aguantan 4 días."),
    s("col_claras_queso_taco", "Taco de claras con queso", "claras:130 queso_oaxaca:20 tortilla:30 jitomate:30 aceite:1", "Cuaja las claras con sal.|Pon el queso y dobla en la tortilla con jitomate.", "Las claras en envase cuestan menos que tirar las yemas."),
    s("col_huevo_frijol_taco", "Taco de huevo con frijoles", "huevo:100 claras:30 frijol:15 tortilla:30", "Calienta los frijoles y agrega huevo y claras.|Revuelve y sirve en la tortilla.", "Un taco que sí llena."),
]

# ── atun, sardina y pollo ────────────────────────────────────────────────────
ATUN_POLLO = [
    s("col_atun_zanahoria_galletas", "Atún con zanahoria y yogur en galletas", "atun:75 zanahoria:40 yogur_griego:25 limon:5 galletas_saladas:18", "Ralla la zanahoria.|Mezcla todo y sirve en las galletas.", "Yogur en lugar de mayonesa."),
    s("col_atun_jicama", "Atún con jícama, limón y chile", "atun:80 jicama:120 limon:10 cebolla:10", "Corta la jícama en rebanadas.|Pon encima el atún con cebolla, limón y chile.", "La jícama hace de tostada."),
    s("col_pepinos_rellenos_atun", "Pepinos rellenos de atún", "pepino:180 atun:80 yogur_griego:20 limon:6 elote:20", "Parte los pepinos a lo largo y quita las semillas.|Rellénalos con atún, elote, yogur y limón.", "Fresco y sin cocinar."),
    s("col_atun_elote_taza", "Atún con elote y pico de gallo", "atun:80 elote:35 jitomate:50 cebolla:10 limon:8", "Mezcla todo en una taza con chile y cilantro.|Come con cuchara.", "Listo en 3 minutos."),
    s("col_rollitos_lechuga_atun", "Rollitos de lechuga con atún y aguacate", "atun:80 lechuga:50 aguacate:20 jitomate:30 limon:6", "Mezcla atún, jitomate y limón.|Enróllalo en la lechuga con aguacate.", "Cero harina y muy llenador."),
    s("col_atun_manzana", "Atún con manzana y galletas saladas", "atun:75 manzana:60 yogur_griego:25 galletas_saladas:14 limon:4", "Pica la manzana.|Mezcla con atún, yogur y limón y sirve en galletas.", "Dulce y salado."),
    s("col_sardina_galletas", "Sardina con galletas saladas y limón", "sardina:105 galletas_saladas:14 limon:8 cebolla:10", "Machaca la sardina con cebolla y limón.|Sirve en las galletas.", "Una de las proteínas más baratas que hay."),
    s("col_sardina_pepino", "Sardina con pepino y jitomate", "sardina:110 pepino:90 jitomate:50 limon:8", "Pica la verdura y ponle limón y chile.|Sirve con la sardina.", "Con calcio y omega 3."),
    s("col_taco_sardina", "Taco de sardina con col", "sardina:100 tortilla:30 col:40 limon:6 chile:3", "Calienta la sardina.|Sirve en la tortilla con col y limón.", "La col cruda le da frescura."),
    s("col_tostada_pollo_frijol", "Tostada de pollo con frijol", "pechuga:75 frijol:10 tostada:12 lechuga:20 jitomate:30", "Unta la tostada de frijol.|Pon pollo deshebrado, lechuga y salsa.", "Con el pollo de la comida."),
    s("col_taco_pollo_verde", "Taco de pollo en salsa verde", "pechuga:80 tomate_verde:50 chile:3 tortilla:30 cebolla:10", "Calienta el pollo deshebrado en la salsa verde.|Sirve en la tortilla con cebolla.", "Salsa casera: casi sin calorías."),
    s("col_rollitos_lechuga_pollo", "Rollitos de lechuga con pollo y zanahoria", "pechuga:85 lechuga:50 zanahoria:30 yogur_griego:20 limon:6", "Mezcla pollo deshebrado, zanahoria, yogur y limón.|Enróllalo en la lechuga.", "Se preparan en la mañana y se llevan."),
    s("col_pollo_pepino_limon", "Pollo con pepino, limón y cacahuate", "pechuga:80 pepino:100 limon:10 cacahuate:8", "Mezcla el pollo deshebrado con pepino y limón.|Pon el cacahuate picado y chile.", "Botana salada con proteína de verdad."),
    s("col_medio_sandwich_pollo", "Medio sándwich de pollo con jitomate", "pan_integral:30 pechuga:75 jitomate:30 lechuga:10 aguacate:10", "Tuesta el pan.|Arma con pollo, aguacate, jitomate y lechuga.", "Mitad de pan, doble de relleno."),
    s("col_quesadilla_pollo", "Quesadilla de pollo con queso", "tortilla:30 pechuga:55 queso_oaxaca:22 jitomate:30", "Rellena la tortilla con queso y pollo.|Dórala en el comal y sirve con salsa.", "Una bien rellena vale por dos."),
    s("col_caldito_pollo", "Caldito de pollo con verdura", "pechuga:80 zanahoria:40 calabacita:60 cebolla:10 limon:6", "Calienta caldo con la verdura en cubitos 6 min.|Agrega el pollo deshebrado y limón.", "Para las tardes de frío."),
    s("col_pollo_jicama_mandarina", "Pollo con jícama y mandarina", "pechuga:80 jicama:80 mandarina:70 limon:6", "Corta la jícama en tiras y separa la mandarina.|Mezcla con el pollo, limón y chile.", "Fresca, crujiente y de temporada."),
]

# ── jamon, panela y otros quesos ─────────────────────────────────────────────
QUESO = [
    s("col_rollitos_jamon_oaxaca", "Rollitos de jamón con queso Oaxaca y pepino", "jamon:70 queso_oaxaca:28 pepino:80 limon:4", "Enrolla el jamón con el queso y tiras de pepino.|Ponles limón.", "Listos en 2 minutos."),
    s("col_rollitos_jamon_pina", "Rollitos de jamón con piña y panela", "jamon:70 panela:35 pina:60", "Enrolla el jamón con panela y piña.|Dóralos 1 min si los quieres calientes.", "Hawaiana sin la pizza."),
    s("col_rollitos_jamon_aguacate", "Rollitos de jamón con aguacate y zanahoria", "jamon:110 aguacate:20 zanahoria:30 limon:4", "Unta el jamón con aguacate.|Enróllalo con la zanahoria en tiras.", "El jamón ya trae mucha sal: acompaña con agua."),
    s("col_panela_manzana", "Panela con manzana y canela", "panela:90 manzana:80", "Corta la panela y la manzana en rebanadas.|Espolvorea canela.", "Queso con fruta: el postre más sencillo."),
    s("col_panela_uvas", "Panela con uvas", "panela:90 uva:70", "Corta la panela en cubos.|Sirve con las uvas.", "Brocheta si lo llevas al trabajo."),
    s("col_panela_guayaba", "Panela con guayaba", "panela:90 guayaba:80", "Corta la guayaba y la panela en rebanadas.|Sirve una sobre otra.", "Como el ate con queso, pero sin azúcar."),
    s("col_panela_papaya", "Panela con papaya y limón", "panela:92 papaya:120 limon:5", "Pica la papaya y la panela.|Ponles limón y chile.", "Media tarde de calor."),
    s("col_panela_pepino_jicama", "Panela con pepino, jícama y limón", "panela:92 pepino:80 jicama:60 limon:8", "Corta todo en bastones.|Ponle limón y chile.", "Mucho volumen y crujiente."),
    s("col_panela_jitomate", "Panela con jitomate y orégano", "panela:92 jitomate:90 limon:4 pan_integral:15", "Alterna rebanadas de panela y jitomate.|Aliña con limón y orégano.|Acompaña con media rebanada de pan.", "Tipo caprese con lo del mercado."),
    s("col_panela_nopal", "Panela asada con nopal", "panela:90 nopales:90 jitomate:30 chile:3", "Asa el nopal y la panela 2 min por lado.|Sirve con salsa.", "Caliente y llena mucho."),
    s("col_brochetas_jamon_panela", "Brochetas de jamón, panela y uva", "jamon:55 panela:55 uva:50", "Corta la panela en cubos y enrolla el jamón.|Ensarta con las uvas.", "Para llevar en un recipiente."),
    s("col_brochetas_jamon_melon", "Jamón con melón y panela", "jamon:65 panela:48 melon:120", "Corta el melón en gajos y envuélvelos con jamón.|Sirve con la panela.", "El clásico de verano."),
    s("col_tostada_panela_frijol", "Tostada de frijol con panela", "tostada:12 frijol:15 panela:75 jitomate:30", "Unta la tostada de frijol.|Pon la panela y salsa.", "Maíz, frijol y queso."),
    s("col_taco_panela_verde", "Taco de panela en salsa verde", "tortilla:30 panela:88 tomate_verde:60 chile:3", "Calienta la panela en cubos en la salsa verde.|Sirve en la tortilla.", "Cinco minutos."),
    s("col_sincronizada_media", "Media sincronizada de jamón y queso", "tortilla_harina:26 jamon:65 queso_oaxaca:30 jitomate:30", "Pon jamón y queso en la tortilla y dóblala.|Dórala en el comal y sirve con jitomate.", "Con una sola tortilla."),
    s("col_pepino_requeson", "Pepino con requesón y chile", "requeson:150 pepino:120 limon:6 chile:3", "Unta el requesón en rebanadas gruesas de pepino.|Ponles chile y limón.", "Canapés de 2 minutos."),
    s("col_cottage_papaya", "Queso cottage con papaya", "cottage:165 papaya:120", "Pica la papaya.|Sirve con el cottage.", "Un poco más caro: para variar."),
    s("col_cottage_jitomate", "Queso cottage con jitomate y pepino", "cottage:170 jitomate:60 pepino:60 limon:4", "Pica la verdura.|Mezcla con el cottage, pimienta y limón.", "Versión salada."),
]

# ── frijol, soya y maiz ──────────────────────────────────────────────────────
VEGETAL = [
    s("col_tostada_ceviche_soya", "Tostada de ceviche de soya", "soya:32 tostada:12 jitomate:50 pepino:40 cebolla:10 limon:20", "Hidrata la soya con limón y exprímela.|Mézclala con jitomate, pepino, cebolla y chile.|Sirve en la tostada.", "Hazlo en la mañana: en la tarde sabe mejor."),
    s("col_taco_soya_mexicana", "Taco de soya a la mexicana", "soya:34 jitomate:50 cebolla:15 chile:4 tortilla:30 aceite:2", "Hidrata la soya, exprímela y dórala.|Agrega jitomate, cebolla y chile, 5 min.|Sirve en la tortilla.", "Rinde y casi no cuesta."),
    s("col_frijoles_panela_nopal", "Frijolitos con panela y nopales", "frijol:25 panela:70 nopales:60 jitomate:30", "Calienta los frijoles con su caldo y los nopales.|Sirve con panela y salsa.", "Media taza que llena como comida."),
    s("col_garbanzos_horneados", "Garbanzos tostados con chile y limón", "garbanzo:50 limon:8 aceite:3 huevo:50 claras:40", "Seca los garbanzos cocidos y hornéalos 30 min a 200 °C (15 en la freidora de aire).|Ponles chile, limón y sal.|Acompaña con un huevo cocido y las claras cuajadas.", "Botana crujiente que sustituye a las papitas."),
    s("col_esquite_panela", "Esquite chico con panela y yogur", "elote:70 panela:55 yogur_griego:60 limon:8", "Cuece los granos de elote con epazote.|Sirve con panela, yogur, limón y chile.", "Yogur en vez de mayonesa."),
    s("col_habas_limon", "Habas tiernas con limón y chile", "habas:62 limon:10 aceite:2 claras:40", "Cuece las habas hasta que estén suaves pero enteras y escúrrelas.|Saltéalas con ajo, chile y limón.|Acompaña con las claras cuajadas.", "Fibra para toda la tarde."),
]

# ── ligeras de fruta y verdura ───────────────────────────────────────────────
LIGERAS = [
    s("col_jicama_mandarina", "Jícama con mandarina y chile", "jicama:120 mandarina:100 limon:8", "Corta la jícama en tiras y separa la mandarina.|Ponles limón y chile.", "Postre del recreo, de temporada en invierno."),
    s("col_pico_fruta", "Pico de gallo de fruta (naranja, jícama y pepino)", "naranja:100 jicama:80 pepino:80 limon:8", "Pica todo en cubos.|Ponle limón y chile.", "El de Jalisco: fresco y con fibra."),
    s("col_betabel_naranja", "Betabel con naranja y cacahuate", "betabel:90 naranja:90 cacahuate:10 limon:5", "Cuece el betabel 12 min en el microondas y pícalo.|Mezcla con naranja, limón y cacahuate.", "La ensalada de Nochebuena en chiquito."),
    s("col_zanahoria_cacahuate", "Zanahoria rallada con limón, chile y cacahuate", "zanahoria:120 limon:12 cacahuate:15", "Ralla la zanahoria.|Ponle limón, chile y el cacahuate.", "Crujiente y muy barata."),
    s("col_sandia_pepino", "Sandía con pepino, limón y chile", "sandia:200 pepino:100 limon:8", "Corta en cubos.|Ponle limón y chile.", "Pura agua y sabor: ideal con calor."),
    s("col_coctel_invierno", "Coctel de papaya, naranja y plátano", "papaya:120 naranja:80 platano:50 limon:5", "Pica la fruta.|Ponle limón.", "El de la esquina, sin azúcar ni crema."),
    s("col_manzana_horno", "Manzana al horno con canela y yogur", "manzana:150 yogur:80 nuez:6", "Quita el corazón a la manzana y ponle canela.|Hornéala 20 min a 190 °C (o 4 en el microondas).|Sirve con yogur y nuez.", "Sabe a pay y es una fruta."),
    s("col_platano_yogur_amaranto", "Plátano con yogur natural y amaranto", "platano:90 yogur:150 amaranto:12", "Rebana el plátano.|Sirve con yogur y amaranto.", "Antes de entrenar cae muy bien."),
    s("col_guayaba_leche", "Licuado de guayaba con leche", "guayaba:100 leche_light:250", "Licúa la guayaba con la leche y cuélala.|Sirve con canela.", "Mucha vitamina C y calcio."),
    s("col_esquite_ligero", "Esquite con limón, chile y queso", "elote:110 limon:10 queso_fresco:15", "Cuece los granos con epazote.|Sirve con limón, chile y queso.", "Sin mayonesa: se antoja igual."),
    s("col_palomitas_chile", "Palomitas con chile, limón y un vaso de leche", "palomitas:22 limon:8 leche_light:250 aceite:2", "Haz las palomitas en olla con unas gotas de aceite.|Ponles chile y limón.|Sirve con la leche.", "Un tazón grande por pocas calorías."),
    s("col_toronja_cacahuate", "Toronja con cacahuate y chile", "toronja:160 cacahuate:14", "Pela los gajos de toronja.|Ponles chile y cacahuate.", "Si tomas medicinas para la presión o el colesterol, pregunta antes: la toronja interfiere con algunas."),
    s("col_pina_pepino_chile", "Piña con pepino, limón y chile", "pina:120 pepino:100 limon:8", "Corta en cubos.|Ponle limón y chile.", "Dulce, ácida y picosita."),
    s("col_pera_queso", "Pera con queso fresco", "pera:120 queso_fresco:30", "Rebana la pera.|Sirve con el queso.", "Tres minutos y sin azúcar."),
    s("col_melon_yogur", "Melón con yogur natural y chía", "melon:160 yogur:120 chia:5", "Pica el melón.|Sirve con yogur y chía.", "Muy fresco."),
]

VARIANTES: list[Variante] = [*_griego(), *CON_LECHE, *HUEVO, *ATUN_POLLO, *QUESO, *VEGETAL, *LIGERAS]
