"""Comidas: variaciones de diario (ver variantes_mx.py).

Casi todas llevan la etiqueta "olla": aguantan para el dia siguiente (se cocina
para 2 dias). Lo asado y lo empanizado tambien, pero dejando la otra porcion
marinada o empanizada en el refri para hacerla al momento.
"""
from __future__ import annotations

from variantes_mx import Variante, ing, pasos, var, y

T = "comida"


def c(id_: str, nombre: str, ingredientes: str, hacer: str, como: str = "", tags: str = "olla") -> Variante:
    return var(id_, nombre, T, ingredientes, hacer, tags, como)


# ── guisos: carne + salsa + verdura + con que se sirve ───────────────────────
# carne: (como se dice, gramos, primer paso, minutos en la salsa, con su articulo)
CARNE = {
    "pollo": ("Pollo", "pollo:145", "Dora el pollo sin piel 4 min por lado.", 25, "el pollo"),
    "pechuga": ("Pechuga", "pechuga:135", "Corta la pechuga en tiras y dórala 4 min; no la pases o se seca.", 8, "la pechuga"),
    "cerdo": ("Cerdo", "cerdo:135", "Cuece el cerdo en trozos con ajo y sal 40 min (20 en olla exprés) y dóralo.", 10, "la carne"),
    "res": ("Bistec", "res_magra:110", "Corta el bistec en tiras y dóralo 3 min a fuego alto; sácalo del sartén.", 10, "la carne"),
    "alb": ("Albóndigas", "res:112 huevo:12 arroz:6",
            "Mezcla la carne con huevo, arroz crudo, ajo, hierbabuena y sal, y forma bolitas.", 25, "las albóndigas"),
    "pescado": ("Pescado", "tilapia:165", "Sazona el filete con sal, pimienta y unas gotas de limón.", 8, "el pescado"),
    "panela": ("Panela", "panela:90", "Corta la panela en cubos y dórala 1 min por lado.", 3, "la panela"),
    "salchicha": ("Salchichas", "salchicha:120", "Rebana las salchichas y dóralas 3 min.", 8, "las salchichas"),
    "higado": ("Hígado", "higado:130", "Remoja el hígado 20 min en leche, escúrrelo y dóralo 2 min por lado.", 3, "el hígado"),
}
# salsa: (como se dice, gramos, como se hace, el consejo)
SALSA = {
    "verde": ("en salsa verde", "tomate_verde:130 chile:8 cebolla:20 aceite:4",
              "Hierve los tomates verdes y el chile 8 min, hasta que cambien de color, y lícualos con cebolla, ajo y cilantro.",
              "Apaga antes de que el tomate verde se reviente: si se pasa, la salsa amarga."),
    "roja": ("en salsa roja", "jitomate:95 guajillo:7 cebolla:20 aceite:4",
             "Remoja 2 chiles guajillo sin semillas en agua caliente 10 min; lícualos con jitomate asado, ajo y cebolla, y cuela.",
             "El guajillo da color y sabor sin picar; pásalo por el comal solo unos segundos o amarga."),
    "chipotle": ("al chipotle", "jitomate:105 chipotle:8 cebolla:20 aceite:4",
                 "Asa el jitomate y lícualo con 1 chipotle adobado, ajo y cebolla.",
                 "Empieza con medio chipotle y prueba: pica más cuando reposa."),
    "crema_chipotle": ("en crema de chipotle", "jitomate:60 chipotle:8 crema:22 cebolla:20 aceite:3",
                       "Licúa el jitomate asado con la crema, 1 chipotle adobado y ajo.",
                       "La crema va al final y a fuego bajo: si hierve, se corta."),
    "poblano": ("en salsa poblana", "poblano:80 leche:60 crema:16 cebolla:20 aceite:3",
                "Asa y pela el poblano y lícualo con la leche, la crema y ajo.",
                "Suda el poblano en una bolsa 10 min: se pela solo y la salsa queda verde."),
    "pasilla": ("en chile pasilla", "jitomate:70 pasilla:9 cebolla:20 aceite:4",
                "Tuesta unos segundos 3 chiles pasilla sin semillas, remójalos 10 min y lícualos con jitomate asado, ajo y cebolla.",
                "El pasilla casi no pica y sabe un poco a cacao: va muy bien con nopales y papa."),
    "adobo": ("en adobo", "guajillo:11 jitomate:50 cebolla:20 aceite:4",
              "Remoja 4 chiles guajillo y ancho sin semillas y lícualos con jitomate, ajo, cebolla, comino, orégano y un chorrito de vinagre.",
              "Fríe el adobo hasta que cambie de color: ahí es donde agarra sabor."),
    "mexicana": ("a la mexicana", "jitomate:105 cebolla:35 chile:8 aceite:4",
                 "Pica jitomate, cebolla y chile y sofríelos 5 min.",
                 "La sal al final: el jitomate suelta jugo y no hace falta agregar agua."),
    "mole": ("en mole", "mole:28 jitomate:30",
             "Disuelve el mole en 1 taza de caldo con el jitomate licuado, a fuego bajo y moviendo, 10 min.",
             "El mole de pasta ya trae sal y grasa: no le pongas más aceite ni consomé."),
    "pipian": ("en pipián verde", "pepitas:16 tomate_verde:100 chile:6 cebolla:15 aceite:3",
               "Dora las pepitas hasta que truenen y lícualas con tomate verde cocido, chile, ajo, cilantro y caldo.",
               "A fuego bajo y moviendo: si hierve fuerte, la pepita se corta."),
    "cacahuate": ("en salsa de cacahuate", "cacahuate:18 jitomate:90 guajillo:4 cebolla:15 aceite:3",
                  "Dora el cacahuate y lícualo con jitomate asado, 1 chile guajillo remojado, ajo y caldo.",
                  "Dora el cacahuate en seco: con poquito ya sabe mucho."),
    "entomatado": ("entomatado", "jitomate:60 tomate_verde:80 chile:5 cebolla:20 aceite:4",
                   "Pica jitomate, tomate verde, cebolla y chile y cuécelos tapados 8 min hasta que se deshagan.",
                   "Mitad jitomate y mitad tomate verde: más barato y con el ácido justo."),
    "ajillo": ("al ajillo", "guajillo:5 aceite:7 cebolla:20",
               "Dora a fuego bajo 4 dientes de ajo en láminas y 1 chile guajillo en aritos; sácalos antes de que se quemen.",
               "El ajo se dora a fuego bajo y se saca: quemado amarga todo el plato."),
    "encebollado": ("con cebolla dorada", "cebolla:90 aceite:5",
                    "Cocina la cebolla en rodajas 10 min a fuego medio hasta que quede dorada.",
                    "La carne se dora primero a fuego alto y vuelve al final: así queda suave."),
}
# verdura que va dentro del guiso: (como se dice, gramos, que se le hace)
VERDURA = {
    "": ("", "", ""),
    "nopales": ("nopales", "nopales:110", "Cuece los nopales en tiras 8 min con un trozo de cebolla y enjuágalos."),
    "papa": ("papas", "papa:110", "Corta la papa en cubos."),
    "papa_zan": ("papas y zanahoria", "papa:90 zanahoria:50", "Corta la papa y la zanahoria en cubos."),
    "calabacita": ("calabacitas", "calabacita:130", "Corta las calabacitas en medias lunas."),
    "cal_elote": ("calabacitas y elote", "calabacita:100 elote:40", "Pica las calabacitas y desgrana el elote."),
    "elote": ("elote", "elote:55", "Desgrana el elote."),
    "ejotes": ("ejotes", "ejotes:90", "Corta los ejotes y cuécelos 5 min."),
    "chayote": ("chayote", "chayote:140", "Pela el chayote y córtalo en gajos."),
    "acelga": ("acelgas", "acelga:100", "Lava y pica las acelgas (si hay verdolagas o quelites en el tianguis, úsalos igual)."),
    "espinaca": ("espinacas", "espinaca:90", "Lava y pica las espinacas."),
    "champinon": ("champiñones", "champinon:80", "Rebana los champiñones."),
    "brocoli": ("brócoli", "brocoli:90", "Separa el brócoli en ramitos."),
    "coliflor": ("coliflor", "coliflor:110", "Separa la coliflor en ramitos."),
    "chicharo": ("chícharos y zanahoria", "chicharo:40 zanahoria:50", "Corta la zanahoria en cubitos."),
}
# lo que tarda cada verdura en la salsa: la que se cuece rapido entra al final, no con la carne
TARDA = {"nopales": ("los nopales", 5), "papa": ("las papas", 15), "papa_zan": ("las papas y la zanahoria", 15),
         "calabacita": ("las calabacitas", 8), "cal_elote": ("las calabacitas y el elote", 8), "elote": ("el elote", 8),
         "ejotes": ("los ejotes", 6), "chayote": ("el chayote", 12), "acelga": ("las acelgas", 5), "espinaca": ("las espinacas", 3),
         "champinon": ("los champiñones", 8), "brocoli": ("el brócoli", 5), "coliflor": ("la coliflor", 8),
         "chicharo": ("los chícharos y la zanahoria", 8)}


def _en_la_salsa(carne: str, minutos: int, verdura: str) -> str:
    if not verdura:
        return f"agrega {carne} y cocina tapado a fuego bajo {minutos} min."
    dicho, tarda = TARDA[verdura]
    if tarda < minutos:
        return f"agrega {carne} y cocina tapado a fuego bajo {minutos} min; {dicho}, solo los últimos {tarda}."
    if tarda - minutos < 3:
        return f"agrega {y(carne, dicho)} y cocina tapado a fuego bajo {tarda} min."
    return f"agrega {dicho} y cocina tapado {tarda - minutos} min; agrega {carne} y cocina {minutos} min más."


SOPA = "Sopa: dora el fideo en una gota de aceite, agrega jitomate licuado y 2 tazas de caldo y cuécelo 8 min."
# con que se sirve: (como se dice, gramos, pasos)
CON = {
    "frijol": ("frijoles", "frijol:32 tortilla:60", "@F"),
    "arroz": ("arroz", "arroz:45 tortilla:30", "@A"),
    "ambos": ("arroz y frijoles", "arroz:32 frijol:25 tortilla:30", "@A|@F"),
    "sopa": ("sopa de fideo", "pasta:28 jitomate:40 tortilla:45", SOPA),
    "espagueti": ("espagueti", "pasta:48", "Cuece el espagueti 9 min y saltéalo con ajo y una gota de aceite."),
}
GUISOS = {
    "verde": "pollo:nopales:frijol pollo:ejotes:arroz pollo:chayote:arroz pollo:acelga:frijol pollo:champinon:arroz "
             "pollo:cal_elote:frijol pollo:espinaca:arroz cerdo:nopales:arroz cerdo:papa:frijol cerdo:acelga:frijol "
             "cerdo:ejotes:arroz cerdo:chayote:frijol cerdo:espinaca:arroz res:nopales:frijol res:papa:arroz "
             "res:calabacita:frijol res:ejotes:arroz alb:calabacita:arroz alb:papa_zan:frijol alb:nopales:arroz "
             "pescado:nopales:arroz pescado:calabacita:arroz pescado:acelga:arroz panela:nopales:frijol "
             "panela:calabacita:arroz panela:ejotes:frijol",
    "roja": "pollo:papa:arroz pollo:ejotes:frijol pollo:chayote:arroz pollo:papa_zan:frijol pollo:acelga:arroz "
            "cerdo:nopales:arroz cerdo:papa:frijol cerdo:calabacita:arroz cerdo:ejotes:frijol cerdo:coliflor:arroz "
            "res:nopales:frijol res:ejotes:arroz res:calabacita:arroz alb:papa_zan:arroz alb:calabacita:frijol "
            "alb:chayote:arroz alb:ejotes:arroz pescado:papa:arroz pescado:nopales:arroz panela:nopales:frijol "
            "panela:papa:frijol",
    "chipotle": "pollo:calabacita:arroz pollo:champinon:frijol pollo:papa_zan:arroz pollo:nopales:frijol "
                "cerdo:papa:frijol cerdo:nopales:arroz cerdo:calabacita:arroz res:papa:arroz res:nopales:frijol "
                "res:champinon:arroz alb::ambos alb:papa:arroz alb:calabacita:arroz alb:nopales:frijol alb::sopa "
                "pescado:calabacita:arroz pescado:papa:arroz salchicha:papa:frijol salchicha:nopales:frijol "
                "panela:calabacita:arroz",
    "crema_chipotle": "pechuga:champinon:espagueti pechuga:brocoli:arroz pechuga:calabacita:espagueti pechuga:papa:arroz "
                      "pescado:ejotes:arroz cerdo:papa:arroz",
    "poblano": "pechuga:elote:arroz pechuga:champinon:espagueti pechuga:papa:arroz pechuga:calabacita:arroz "
               "cerdo:elote:arroz pescado:elote:arroz",
    "pasilla": "cerdo:papa:frijol cerdo:nopales:arroz cerdo:calabacita:frijol pollo:papa:arroz pollo:nopales:frijol "
               "pollo:ejotes:arroz res:papa:arroz res:nopales:frijol alb:calabacita:arroz alb:papa:frijol "
               "panela:nopales:frijol pescado:papa:arroz",
    "adobo": "pollo:papa:frijol pollo:papa_zan:arroz pollo:nopales:arroz pollo:calabacita:frijol cerdo:papa:arroz "
             "cerdo:nopales:frijol cerdo:ejotes:arroz cerdo:calabacita:frijol pescado:calabacita:arroz",
    "mexicana": "res:papa:arroz res:nopales:frijol res:ejotes:arroz res:calabacita:arroz cerdo:calabacita:frijol "
                "cerdo:nopales:frijol cerdo:papa:arroz cerdo:ejotes:frijol pollo:papa:frijol pollo:nopales:arroz "
                "pollo:ejotes:arroz pollo:chayote:frijol pescado:nopales:arroz pescado:calabacita:frijol "
                "salchicha:nopales:frijol higado:nopales:frijol",
    "mole": "pollo:papa:arroz pollo:ejotes:arroz pollo:nopales:arroz cerdo::arroz cerdo:nopales:frijol cerdo:papa:frijol",
    "pipian": "pollo:calabacita:arroz pollo:chayote:arroz pollo:nopales:frijol cerdo:nopales:arroz cerdo:calabacita:frijol",
    "cacahuate": "pollo:papa:arroz pollo:chayote:arroz cerdo::ambos cerdo:papa:arroz",
    "entomatado": "res:papa:frijol res:nopales:arroz pollo:calabacita:arroz pollo:ejotes:frijol cerdo:calabacita:arroz "
                  "cerdo:nopales:frijol",
    "ajillo": "pechuga:champinon:arroz pescado:champinon:arroz pescado:brocoli:arroz",
    "encebollado": "cerdo:papa:frijol cerdo:nopales:arroz pollo:papa:arroz higado::ambos higado:papa:frijol",
}


def _guisos() -> list[Variante]:
    out = []
    for s, lista in GUISOS.items():
        en, g_salsa, hacer, consejo = SALSA[s]
        for x in lista.split():
            k, v, con = x.split(":")
            carne, g_carne, primero, minutos, la_carne = CARNE[k]
            verdura, g_verd, picar = VERDURA[v]
            dicho, g_con, p_con = CON[con]
            if v.startswith("papa"):                       # la papa ya es el cereal: menos arroz o tortilla
                g_con = {"arroz": "arroz:35 tortilla:30", "frijol": "frijol:32 tortilla:45"}.get(con, g_con)
            tapado = "Fríe la salsa 3 min, " + _en_la_salsa(la_carne, minutos, v)
            if s == "encebollado":
                tapado = "Con la cebolla en el sartén, " + _en_la_salsa(la_carne, minutos, v)
            elif s == "ajillo":
                tapado = f"En ese aceite cocina {y(la_carne, TARDA[v][0])} {minutos} min y regresa el ajo al final."
            nombre = f"{carne} con {y('cebolla dorada', verdura, dicho)}" if s == "encebollado" else f"{carne} {en} con {y(verdura, dicho)}"
            out.append(Variante(f"{s}_{k}_{v or con}", nombre,
                                T, ing(g_carne, g_salsa, g_verd, g_con), pasos(primero, hacer, picar, tapado, p_con),
                                ("olla",), consejo))
    return out


# ── cochinita, birria, barbacoa y otros guisos de olla ───────────────────────
OLLA = [
    c("cochinita_frijol", "Cochinita pibil casera con frijoles", "cerdo:140 naranja:70 cebolla:45 limon:8 frijol:32 tortilla:75 aceite:3",
      "Disuelve 1 cubo de achiote en el jugo de naranja con ajo, orégano y un chorrito de vinagre.|Marina el cerdo 1 h (o toda la noche).|"
      "Cuécelo tapado a fuego bajo 1½ h (40 min en olla exprés) y deshébralo.|Desflema la cebolla morada en limón con sal.|@F",
      "El achiote y la naranja ablandan la carne: con pierna de cerdo queda igual de rica y con menos grasa que la maciza de hombro."),
    c("pollo_pibil", "Pollo pibil con arroz y frijoles", "pollo:145 naranja:70 cebolla:45 limon:8 arroz:32 frijol:25 tortilla:45 aceite:3",
      "Disuelve 1 cubo de achiote en el jugo de naranja con ajo, orégano y vinagre.|Marina el pollo sin piel 30 min.|"
      "Cuécelo tapado a fuego bajo 35 min y deshébralo.|Desflema la cebolla en limón con sal.|@A|@F",
      "Deshebrado dentro de su jugo no se seca y rinde más."),
    c("pescado_pibil", "Pescado pibil al sartén con arroz", "tilapia:170 naranja:60 cebolla:35 jitomate:40 arroz:45 tortilla:30 aceite:4",
      "Unta el pescado con achiote disuelto en jugo de naranja, ajo y orégano; déjalo 15 min.|Pon jitomate y cebolla en rodajas en el sartén y el pescado encima.|"
      "Tapa y cocina 8 min.|@A", "El pescado está listo cuando se separa en láminas; si lo pasas, se seca."),
    c("birria_res", "Birria de res casera con cebolla y limón", "res_magra:120 guajillo:11 jitomate:60 cebolla:35 limon:10 frijol:30 tortilla:75",
      "Remoja 4 chiles guajillo y ancho sin semillas y lícualos con jitomate, ajo, comino, clavo y vinagre.|Cuece la carne en el adobo con 2 tazas de agua 2 h (45 min en olla exprés).|"
      "Deshebra la carne en su consomé.|Sirve con cebolla, cilantro y limón.|@F", "En olla exprés usa chambarete o pulpa: el corte barato es el que mejor queda."),
    c("birria_pollo", "Birria de pollo con frijoles", "pollo:150 guajillo:10 jitomate:60 cebolla:35 limon:10 frijol:30 tortilla:75",
      "Remoja 4 chiles guajillo y ancho sin semillas y lícualos con jitomate, ajo, comino y vinagre.|Cuece el pollo sin piel en el adobo con 2 tazas de agua 40 min.|"
      "Deshébralo y regrésalo al caldo.|Sirve con cebolla, cilantro y limón.|@F", "Sabe muy parecida a la de res y cuesta mucho menos."),
    c("barbacoa_res_olla", "Barbacoa de res en olla exprés con su consomé", "res_magra:120 guajillo:7 cebolla:35 jitomate:40 limon:8 garbanzo:28 arroz:18 tortilla:60",
      "Licúa 3 chiles guajillo remojados con jitomate, ajo, vinagre y orégano.|Pon la carne con el adobo y hojas de aguacate o laurel en la olla exprés, 50 min.|"
      "Deshebra la carne.|Sirve en tacos con cebolla, cilantro y limón, y el consomé con garbanzo y arroz cocidos.", "El consomé es la mitad de la barbacoa: cuélalo y quítale la grasa de arriba."),
    c("barbacoa_pollo", "Barbacoa de pollo con nopales", "pollo:150 guajillo:7 jitomate:40 cebolla:30 nopales:110 limon:8 tortilla:75",
      "Licúa 3 chiles guajillo remojados con jitomate, ajo, vinagre y orégano.|Unta el pollo sin piel y ponlo sobre los nopales en tiras.|"
      "Cuécelo tapado a fuego bajo 40 min.|Sirve con cebolla, cilantro y limón.|@T", "Los nopales de abajo absorben el jugo y evitan que se pegue."),
    c("tinga_salchicha", "Tinga de salchicha con frijoles", "salchicha:110 jitomate:110 chipotle:8 cebolla:60 frijol:35 tortilla:60 aceite:3",
      "Corta las salchichas en tiras y dóralas 3 min.|Sofríe la cebolla fileteada hasta que quede transparente.|"
      "Agrega el jitomate licuado con chipotle y cuece 10 min.|@F", "Una vez a la semana está bien: la salchicha trae mucho sodio, así que no le pongas sal."),
    c("tinga_cerdo", "Tinga de cerdo con frijoles", "cerdo:135 jitomate:110 chipotle:8 cebolla:60 frijol:32 tortilla:75 aceite:3",
      "Cuece el cerdo 40 min y deshébralo.|Sofríe la cebolla fileteada.|Agrega el jitomate licuado con chipotle y la carne, 10 min.|@F",
      "Es la tinga original de Puebla: con cerdo y su poco de caldo."),
    c("tinga_atun", "Tinga de atún con arroz", "atun:110 jitomate:110 chipotle:7 cebolla:60 arroz:45 tortilla:45 aceite:4",
      "Sofríe la cebolla fileteada 5 min.|Agrega el jitomate licuado con chipotle y cuece 8 min.|Agrega el atún escurrido y calienta 3 min.|@A",
      "El atún va al final y sin mover mucho para que no se deshaga."),
    c("tinga_champinon_panela", "Tinga de champiñones con panela y frijoles", "champinon:130 panela:70 jitomate:110 chipotle:7 cebolla:60 frijol:32 tortilla:60 aceite:4",
      "Sofríe la cebolla fileteada y los champiñones en láminas 6 min.|Agrega el jitomate licuado con chipotle y cuece 8 min.|"
      "Sirve con la panela en cubos.|@F", "Deja que el champiñón suelte su agua y se seque: ahí toma textura de carne."),
    c("chilorio_cerdo", "Chilorio de cerdo con frijoles", "cerdo:140 pasilla:10 naranja:50 cebolla:20 frijol:32 tortilla:60 aceite:3",
      "Cuece el cerdo con sal y ajo 40 min y deshébralo.|Remoja 4 chiles pasilla o ancho y lícualos con naranja, vinagre, comino y orégano.|"
      "Fríe la carne con el adobo hasta que se seque, 10 min.|@F", "Dura 4 días en el refri: también sirve para burritos."),
    c("discada_casera", "Discada casera (res, chorizo y salchicha) con frijoles", "res_magra:80 chorizo:20 salchicha:35 jitomate:60 pimiento:40 cebolla:30 frijol:28 tortilla:75",
      "Fríe el chorizo desmenuzado.|Agrega la carne en trocitos y dórala 4 min.|Agrega salchicha, cebolla, pimiento y jitomate y cocina 8 min.|@F",
      "Un poco de chorizo da sabor a todo: no hace falta más aceite ni sal."),
    c("alambre_pollo", "Alambre de pollo con pimiento y queso", "pechuga:120 pimiento:60 cebolla:40 queso_oaxaca:25 jamon:20 tortilla:90 aceite:4",
      "Dora la pechuga en cubos a fuego alto 5 min.|Agrega jamón, pimiento y cebolla y cocina 4 min.|Pon el queso encima y tapa hasta que se derrita.|@T",
      "Fuego alto y sartén sin amontonar: así se dora y no se cuece en su agua."),
    c("alambre_bistec", "Alambre de bistec con pimiento y queso", "res_magra:110 pimiento:60 cebolla:40 queso_oaxaca:25 tortilla:90 aceite:4",
      "Dora el bistec en cubos a fuego alto 4 min.|Agrega pimiento y cebolla y cocina 4 min.|Pon el queso encima y tapa hasta que se derrita.|@T",
      "Seca la carne con una servilleta antes de ponerla: se dora en lugar de hervirse."),
    c("alambre_cerdo_nopal", "Alambre de cerdo con nopales y queso", "cerdo:125 nopales:90 cebolla:40 queso_oaxaca:22 chile:6 tortilla:90 aceite:4",
      "Asa los nopales en tiras 6 min.|Dora el cerdo en cubos 6 min.|Junta todo con la cebolla y el chile, 3 min.|Pon el queso encima y tapa.|@T",
      "Usa lomo o pierna: es la carne magra más barata del súper."),
    c("estofado_res_verduras", "Estofado de res con papa, zanahoria y chícharos", "res_magra:112 papa:100 zanahoria:50 chicharo:35 jitomate:70 cebolla:20 arroz:32 aceite:4 tortilla:30",
      "Dora la carne en cubos.|Agrega jitomate licuado con ajo y cebolla y 1 taza de caldo; cuece 40 min (20 en olla exprés).|"
      "Agrega papa y zanahoria 12 min y los chícharos al final.|@A", "Dora bien la carne antes de mojarla: ese dorado es el sabor del caldo."),
    c("estofado_pollo_verduras", "Estofado de pollo con papa, zanahoria y chícharos", "pollo:145 papa:100 zanahoria:50 chicharo:35 jitomate:70 cebolla:20 arroz:32 aceite:4 tortilla:30",
      "Dora el pollo sin piel.|Agrega jitomate licuado con ajo y cebolla y ½ taza de caldo.|Agrega papa y zanahoria y cuece tapado 20 min.|Los chícharos van al final.|@A",
      "Quita la piel antes de guisar: bajas a la mitad la grasa y el sabor queda en la salsa."),
    c("estofado_cerdo_camote", "Estofado de cerdo con camote y ejotes", "cerdo:135 camote:110 ejotes:70 jitomate:70 cebolla:20 arroz:32 aceite:4 tortilla:30",
      "Dora el cerdo en trozos.|Agrega jitomate licuado con ajo, laurel y ½ taza de caldo; cuece 35 min.|Agrega camote en cubos 12 min y los ejotes 6 min.|@A",
      "El camote endulza la salsa solo: no necesita azúcar."),
    c("pollo_naranja", "Pollo a la naranja con zanahoria y arroz", "pollo:145 naranja:130 zanahoria:80 cebolla:25 arroz:45 aceite:4 tortilla:30",
      "Dora el pollo sin piel 4 min por lado.|Agrega cebolla y zanahoria en rodajas.|Baña con el jugo de naranja, sal y pimienta y cuece tapado 20 min.|Destapa y deja que espese.|@A",
      "Reduce el jugo hasta que brille: es una salsa dulce sin azúcar agregada."),
    c("cerdo_naranja_camote", "Cerdo a la naranja con camote", "cerdo:140 naranja:120 camote:140 cebolla:25 ejotes:60 aceite:4 tortilla:45",
      "Dora el cerdo en medallones 3 min por lado.|Agrega cebolla, jugo de naranja y romero u orégano.|Cocina tapado 12 min con los ejotes.|Cuece el camote al vapor o en microondas 8 min y sírvelo a un lado.",
      "El lomo queda jugoso si lo sacas cuando apenas perdió lo rosa (63 °C) y lo dejas reposar 3 min."),
    c("pollo_mostaza", "Pollo a la mostaza con papas y ejotes", "pollo:145 papa:130 ejotes:80 crema:18 cebolla:25 aceite:4 tortilla:45",
      "Dora el pollo sin piel.|Agrega cebolla, 1 cucharada de mostaza, la crema y ½ taza de caldo.|Agrega la papa en cubos y cuece tapado 20 min.|Los ejotes van los últimos 6 min.",
      "La mostaza da sabor con casi nada de calorías."),
    c("cerdo_mostaza", "Lomo de cerdo a la mostaza con brócoli y arroz", "cerdo:140 brocoli:100 crema:15 cebolla:25 arroz:45 aceite:4 tortilla:30",
      "Unta los medallones de lomo con mostaza y pimienta.|Dóralos 3 min por lado y sácalos.|En el mismo sartén pon cebolla, crema y ½ taza de caldo, 4 min.|Regresa la carne y agrega el brócoli, tapa 5 min.|@A",
      "Desglasa el sartén con el caldo: lo pegado del fondo es la mejor parte de la salsa."),
    c("pollo_pina", "Pollo con piña y pimiento (agridulce casero)", "pechuga:140 pina:110 pimiento:70 cebolla:35 jitomate:50 arroz:48 aceite:4",
      "Dora la pechuga en cubos 5 min.|Agrega pimiento y cebolla en cuadros 3 min.|Agrega la piña y el jitomate licuado con un chorrito de vinagre; cuece 6 min.|@A",
      "La piña y el vinagre hacen lo agridulce: no lleva cátsup ni azúcar."),
    c("cerdo_manzana_pure", "Lomo de cerdo con manzana y puré de papa", "cerdo:140 manzana:80 papa:160 cebolla:30 leche_light:30 aceite:4 tortilla:30",
      "Dora el lomo en medallones 3 min por lado.|Agrega cebolla y manzana en gajos, 1 taza de caldo y canela; cuece tapado 12 min.|"
      "Cuece la papa 20 min y machácala con la leche.|Sirve la carne con su salsa.", "La manzana roja, que es la más barata, es la que mejor se deshace en la salsa."),
    c("pollo_limon_ejotes", "Pollo al limón con ejotes y papas", "pollo:150 limon:20 ejotes:90 papa:120 cebolla:25 aceite:5 tortilla:30",
      "Marina el pollo sin piel con limón, ajo, orégano y sal 20 min.|Dóralo 5 min por lado.|Agrega la papa en cubos con ½ taza de agua y tapa 15 min.|Los ejotes van los últimos 6 min.",
      "Pon más limón al servir: el jugo cocido pierde fuerza y la vitamina C ayuda a absorber el hierro."),
    c("pollo_olla_papas_zanahoria", "Pollo rostizado en olla con papas y zanahoria", "pollo:150 papa:130 zanahoria:70 cebolla:30 aceite:3 tortilla:45",
      "Unta el pollo sin piel con ajo, paprika, orégano, sal y limón.|Pon en la olla cebolla, papa y zanahoria y encima el pollo.|"
      "Tapa y cocina a fuego bajo 45 min sin agua (20 min en olla exprés).|Destapa 5 min para que dore.",
      "La verdura suelta su jugo: por eso no lleva agua y no se pega."),
]

# ── tortitas en salsa ────────────────────────────────────────────────────────
_CALDILLO = "Licúa jitomate, ajo y cebolla y hiérvelo 6 min con 1 taza de agua.|"
_VERDE = "Hierve los tomates verdes y el chile 8 min y lícualos con cebolla, ajo y cilantro.|"
_ROJA = "Remoja 2 chiles guajillo sin semillas 10 min y lícualos con jitomate asado, ajo y cebolla.|"
_DORAR = "Forma las tortitas y dóralas con poco aceite 3 min por lado (o 12 min en la freidora de aire).|Báñalas con la salsa justo al servir.|"
_SIN_CAPEAR = "Doradas en poco aceite o en la freidora de aire llevan mucha menos grasa que capeadas."
TORTITAS = [
    c("tortitas_papa_panela", "Tortitas de papa con panela en caldillo y frijoles", "papa:150 panela:65 huevo:50 claras:30 jitomate:120 cebolla:20 frijol:30 tortilla:45 aceite:6",
      "Cuece y machaca la papa; mézclala con panela rallada, huevo y claras.|" + _CALDILLO + _DORAR + "@F", _SIN_CAPEAR),
    c("tortitas_brocoli", "Tortitas de brócoli con queso en salsa roja", "brocoli:130 queso_oaxaca:35 huevo:100 claras:40 pan_molido:12 jitomate:90 guajillo:6 cebolla:20 arroz:42 tortilla:30 aceite:6",
      "Cuece el brócoli 4 min y pícalo; mézclalo con queso, huevo, claras y pan molido.|" + _ROJA + _DORAR + "@A", _SIN_CAPEAR),
    c("tortitas_calabacita", "Tortitas de calabacita con queso en salsa verde", "calabacita:150 queso_fresco:35 huevo:100 claras:40 avena:15 tomate_verde:120 chile:6 cebolla:20 frijol:30 tortilla:45 aceite:6",
      "Ralla la calabacita con sal, déjala 10 min y exprímela; mézclala con queso, huevo, claras y avena molida.|" + _VERDE + _DORAR + "@F",
      "Exprime muy bien la calabacita: el agua es lo que deshace las tortitas."),
    c("tortitas_acelga", "Tortitas de acelga con queso en caldillo", "acelga:130 queso_fresco:35 huevo:100 claras:40 pan_molido:12 jitomate:120 cebolla:20 frijol:32 tortilla:45 aceite:6",
      "Cuece las acelgas 3 min, exprímelas y pícalas; mézclalas con queso, huevo, claras y pan molido.|" + _CALDILLO + _DORAR + "@F",
      "Con quelites, verdolagas o romeritos salen igual: usa la hoja más barata del puesto."),
    c("tortitas_espinaca_panela", "Tortitas de espinaca y panela en salsa verde", "espinaca:130 panela:50 huevo:100 claras:30 avena:15 tomate_verde:120 chile:6 cebolla:20 arroz:42 tortilla:30 aceite:6",
      "Saltea la espinaca, exprímela y pícala; mézclala con panela, huevo, claras y avena molida.|" + _VERDE + _DORAR + "@A", _SIN_CAPEAR),
    c("tortitas_ejotes", "Tortitas de ejotes con queso en salsa roja", "ejotes:130 queso_oaxaca:35 huevo:100 claras:40 pan_molido:10 jitomate:90 guajillo:6 cebolla:20 frijol:30 tortilla:45 aceite:6",
      "Cuece los ejotes 6 min y pícalos; mézclalos con queso, huevo, claras y pan molido.|" + _ROJA + _DORAR + "@F", _SIN_CAPEAR),
    c("tortitas_pollo_verde", "Tortitas de pollo en salsa verde con arroz", "pechuga:115 huevo:50 avena:15 tomate_verde:130 chile:7 cebolla:20 arroz:42 tortilla:30 aceite:6",
      "Deshebra el pollo cocido y mézclalo con huevo, avena molida, cebolla y cilantro.|" + _VERDE + _DORAR + "@A",
      "Rinde el pollo que sobró: media pechuga alcanza para 3 tortitas."),
    c("tortitas_pollo_rojo", "Tortitas de pollo en salsa roja con nopales", "pechuga:115 huevo:50 avena:15 jitomate:90 guajillo:6 nopales:100 cebolla:20 frijol:28 tortilla:45 aceite:6",
      "Deshebra el pollo cocido y mézclalo con huevo, avena molida y cebolla.|" + _ROJA + "Agrega los nopales cocidos a la salsa.|" + _DORAR + "@F", _SIN_CAPEAR),
    c("tortitas_carne", "Tortitas de carne molida en salsa verde con papas", "res:115 huevo:25 pan_molido:10 papa:100 tomate_verde:130 chile:7 cebolla:20 frijol:28 tortilla:45 aceite:4",
      "Mezcla la carne con huevo, pan molido, cebolla y perejil y forma tortitas.|" + _VERDE + "Dora las tortitas 3 min por lado y quita la grasa que suelten.|"
      "Cuécelas en la salsa con la papa en cubos, 15 min.|@F", "Quita con una cuchara la grasa que suelta la carne antes de poner la salsa."),
    c("tortitas_atun_papa", "Tortitas de atún y papa con ensalada y arroz", "atun:100 papa:110 huevo:50 claras:20 lechuga:50 jitomate:50 limon:8 arroz:35 aceite:6",
      "Cuece y machaca la papa; mézclala con atún, huevo, claras, cebolla y perejil.|Forma las tortitas y dóralas 3 min por lado (o 12 min en la freidora de aire).|Pica la ensalada y alíñala con limón.|@A",
      "La papa une el atún: no hace falta harina ni pan."),
    c("tortitas_sardina", "Tortitas de sardina en salsa roja con arroz", "sardina:120 huevo:50 avena:18 jitomate:90 guajillo:6 cebolla:20 arroz:42 tortilla:30 aceite:4",
      "Escurre y machaca la sardina con su hueso; mézclala con huevo, avena molida y cebolla.|" + _ROJA + _DORAR + "@A",
      "La sardina con hueso da calcio y omega 3 por muy poco dinero."),
    c("tortitas_lentejas", "Tortitas de lentejas en caldillo de jitomate", "lentejas:60 huevo:50 claras:40 queso_fresco:20 avena:15 jitomate:120 cebolla:25 arroz:35 aceite:6",
      "Cuece las lentejas, escúrrelas y machácalas; mézclalas con huevo, claras, avena, queso y cebolla.|" + _CALDILLO + _DORAR + "@A",
      "Lenteja con arroz: juntas dan la proteína completa."),
    c("tortitas_garbanzo_panela", "Tortitas de garbanzo con panela en salsa verde", "garbanzo:50 panela:45 huevo:50 avena:15 tomate_verde:120 chile:6 cebolla:20 arroz:35 tortilla:30 aceite:6",
      "Machaca el garbanzo cocido y mézclalo con panela, huevo, avena molida y ajo.|" + _VERDE + _DORAR + "@A",
      "Un garbanzo bien escurrido no se desbarata al dorarlo."),
    c("tortitas_soya", "Tortitas de soya en salsa verde con frijoles", "soya:40 huevo:50 claras:30 pan_molido:12 tomate_verde:130 chile:7 cebolla:25 frijol:28 tortilla:45 aceite:6",
      "Hidrata la soya 10 min en agua caliente con ajo y sal y exprímela muy bien.|Mézclala con huevo, claras, pan molido y cebolla.|" + _VERDE + _DORAR + "@F",
      "Exprime la soya con fuerza: ahí se va el sabor que no gusta."),
    c("tortitas_amaranto_panela", "Tortitas de amaranto y panela en chile pasilla con nopales", "amaranto:35 panela:50 huevo:100 claras:20 nopales:110 jitomate:70 pasilla:8 cebolla:20 frijol:28 tortilla:30 aceite:5",
      "Mezcla el amaranto con panela rallada, huevo y claras; déjalo 10 min.|Remoja 3 chiles pasilla y lícualos con jitomate asado y ajo; hierve con los nopales.|" + _DORAR + "@F",
      "Es la versión de diario de las tortitas de camarón con nopales."),
    c("tortitas_papa_oaxaca", "Tortitas de papa con queso Oaxaca y ensalada de nopales", "papa:140 queso_oaxaca:45 huevo:50 claras:40 nopales:110 jitomate:50 cebolla:15 frijol:30 tortilla:30 aceite:6",
      "Cuece y machaca la papa; mézclala con queso, huevo y claras.|Forma las tortitas y dóralas 3 min por lado.|Mezcla los nopales cocidos con jitomate, cebolla y limón.|@F", _SIN_CAPEAR),
    c("huevo_capeado_pasilla", "Tortitas de huevo con nopales en chile pasilla", "huevo:150 claras:60 nopales:120 jitomate:70 pasilla:8 cebolla:20 frijol:30 tortilla:45 aceite:6",
      "Bate las claras a punto de nieve e incorpora las yemas con sal.|Dora cucharadas de la mezcla en el sartén, 2 min por lado.|"
      "Remoja 3 chiles pasilla y lícualos con jitomate asado y ajo; hierve con los nopales 5 min.|Báñalas al servir.|@F", "Las claras a punto de nieve hacen que queden esponjosas con poco aceite."),
    c("coliflor_queso_horno", "Coliflor rellena de queso en salsa roja (sin capear)", "coliflor:170 queso_oaxaca:50 huevo:50 claras:40 pan_molido:10 jitomate:100 guajillo:6 cebolla:20 arroz:40 tortilla:30 aceite:4",
      "Cuece la coliflor en ramos 6 min y rellénalos con queso.|Pásalos por huevo batido y pan molido y hornéalos 15 min a 200 °C.|" + _ROJA + "Báñalos con la salsa al servir.|@A", _SIN_CAPEAR),
]

# ── picadillos y salteados de sarten ─────────────────────────────────────────
_PIC = "Dora la carne sola hasta que se seque y quita la grasa que suelte.|"
SARTEN = [
    c("picadillo_chicharo_papa", "Picadillo de res con papa, chícharos y frijoles", "res:110 papa:100 chicharo:40 zanahoria:40 jitomate:70 cebolla:20 frijol:28 tortilla:60",
      _PIC + "Agrega cebolla, papa y zanahoria en cubitos, 4 min.|Agrega el jitomate licuado con ajo, tapa y cuece 12 min; los chícharos van al final.|@F",
      "Escurre la grasa de la molida: le quitas buena parte de las calorías y el sabor se queda."),
    c("picadillo_calabacita_elote", "Picadillo de res con calabacita, elote y arroz", "res:115 calabacita:120 elote:45 jitomate:70 cebolla:20 arroz:42 tortilla:30",
      _PIC + "Agrega cebolla, calabacita y elote, 4 min.|Agrega el jitomate licuado con ajo y cuece tapado 8 min.|@A", "La calabacita va picada grande y al final para que no se haga agua."),
    c("picadillo_nopales", "Picadillo de res con nopales y frijoles", "res:115 nopales:120 jitomate:70 cebolla:25 chile:6 frijol:30 tortilla:60",
      _PIC + "Agrega cebolla, chile y jitomate picados, 4 min.|Agrega los nopales cocidos en cubitos y cocina 8 min.|@F", "Los nopales hacen que rinda más y suman fibra."),
    c("picadillo_ejotes_zanahoria", "Picadillo de res con ejotes, zanahoria y arroz", "res:115 ejotes:80 zanahoria:50 jitomate:70 cebolla:20 arroz:42 tortilla:30",
      _PIC + "Agrega cebolla, zanahoria en cubitos y ejotes picados, 4 min.|Agrega el jitomate licuado con ajo y cuece tapado 10 min.|@A", "Pica la verdura del mismo tamaño que la carne: se cuece pareja."),
    c("picadillo_verde", "Picadillo en salsa verde con papas y frijoles", "res:115 papa:110 tomate_verde:120 chile:7 cebolla:20 frijol:28 tortilla:45",
      _PIC + "Hierve los tomates verdes y el chile y lícualos con ajo y cilantro.|Agrega la salsa y la papa en cubitos y cuece tapado 14 min.|@F", "En salsa verde sale más barato que con jitomate cuando está caro."),
    c("picadillo_chipotle", "Picadillo al chipotle con papa y arroz", "res:115 papa:90 jitomate:80 chipotle:7 cebolla:25 arroz:35 tortilla:30",
      _PIC + "Agrega cebolla y papa en cubitos, 4 min.|Agrega el jitomate licuado con chipotle y cuece tapado 12 min.|@A", "Guarda la mitad: mañana es el relleno de unos chiles o de unas tostadas."),
    c("picadillo_cerdo_manzana", "Picadillo de cerdo con manzana, almendra y arroz", "cerdo:125 manzana:60 almendra:8 jitomate:80 cebolla:25 zanahoria:40 arroz:42 aceite:4 tortilla:30",
      "Pide que te muelan la pierna de cerdo y dórala 6 min.|Agrega cebolla, zanahoria y manzana en cubitos, 4 min.|Agrega jitomate licuado, canela y clavo y cuece 12 min; la almendra picada va al final.|@A",
      "Pierna molida a la vista: es mucho más magra que la molida ya empacada."),
    c("picadillo_pechuga_nopal", "Picadillo de pechuga con nopales y frijoles", "pechuga:135 nopales:110 jitomate:80 cebolla:25 chile:6 frijol:32 tortilla:60 aceite:5",
      "Pide la pechuga molida (o pícala chiquita) y dórala 5 min.|Agrega cebolla, chile y jitomate picados, 4 min.|Agrega los nopales cocidos y cocina 6 min.|@F",
      "Muy magro: agrega el jitomate pronto para que la pechuga no se seque."),
    c("picadillo_soya_papa", "Picadillo de soya con papa y zanahoria", "soya:45 papa:100 zanahoria:50 jitomate:90 cebolla:25 frijol:25 tortilla:60 aceite:5",
      "Hidrata la soya 10 min en agua caliente con sal y exprímela.|Dórala con la cebolla 4 min.|Agrega papa y zanahoria en cubitos y el jitomate licuado; tapa 12 min.|@F",
      "Dora la soya antes de mojarla: queda con textura de molida."),
    c("picadillo_lentejas", "Picadillo de lentejas con verduras y arroz", "lentejas:65 zanahoria:50 papa:70 jitomate:90 cebolla:25 queso_fresco:25 huevo:50 arroz:30 aceite:5",
      "Cuece las lentejas 25 min y escúrrelas.|Sofríe cebolla, zanahoria y papa en cubitos 5 min.|Agrega jitomate licuado con comino y las lentejas, 10 min.|Sirve con queso, huevo cocido y arroz.",
      "El huevo completa la proteína de la lenteja y cuesta muy poco."),
    c("picadillo_res_soya", "Picadillo rendidor de res con soya y verduras", "res:75 soya:20 zanahoria:50 papa:80 chicharo:25 jitomate:90 cebolla:25 arroz:32 tortilla:30",
      "Hidrata la soya 10 min y exprímela.|" + _PIC + "Agrega la soya, la cebolla y las verduras en cubitos, 5 min.|Agrega el jitomate licuado y cuece tapado 12 min.|@A",
      "Mitad carne y mitad soya: misma proteína, menos grasa y casi a mitad de precio."),
    c("calabacitas_cerdo_elote", "Calabacitas con cerdo, elote y queso", "cerdo:130 calabacita:150 elote:50 jitomate:70 cebolla:25 chile:6 queso_fresco:15 frijol:25 tortilla:60 aceite:4",
      "Dora el cerdo en cubos 8 min.|Agrega cebolla, chile, jitomate y elote, 5 min.|Agrega la calabacita, tapa y cuece 8 min.|Termina con queso y epazote.|@F",
      "Tapa sin agregar agua: la calabacita se cuece en su propio jugo."),
    c("calabacitas_pollo_rajas", "Calabacitas con pollo, rajas y queso", "pechuga:130 calabacita:150 poblano:60 elote:40 cebolla:25 queso_fresco:20 frijol:25 tortilla:60 aceite:5",
      "Dora el pollo en cubos 5 min.|Agrega cebolla, rajas y elote, 4 min.|Agrega la calabacita, tapa y cuece 7 min.|Termina con queso.|@F", "Es la milpa en un sartén: verdura, maíz y frijol."),
    c("calabacitas_res", "Calabacitas con carne molida y elote", "res:110 calabacita:160 elote:50 jitomate:70 cebolla:25 frijol:28 tortilla:60",
      _PIC + "Agrega cebolla, jitomate y elote, 4 min.|Agrega la calabacita en cubos y cuece tapado 7 min.|@F", "Escurre la grasa de la carne antes de poner la verdura."),
    c("rajas_crema_elote_pollo", "Rajas con crema, elote y pollo", "pechuga:130 poblano:120 elote:55 crema:22 cebolla:30 frijol:25 tortilla:60 aceite:4",
      "Asa, pela y corta los poblanos en tiras.|Dora el pollo en tiras 5 min y sácalo.|Saltea cebolla, rajas y elote 5 min.|Agrega la crema y el pollo a fuego bajo 3 min.|@F",
      "Con 1 cucharada de crema por porción basta: el sabor lo da el poblano bien asado."),
    c("rajas_crema_cerdo", "Cerdo con rajas, crema y arroz", "cerdo:130 poblano:120 elote:40 crema:18 cebolla:30 arroz:42 tortilla:30 aceite:3",
      "Asa, pela y corta los poblanos en tiras.|Dora el cerdo en tiras 7 min.|Agrega cebolla, rajas y elote, 5 min.|Agrega la crema a fuego bajo 2 min.|@A", "Fuego bajo al final: la crema hervida se corta."),
    c("rajas_papa_queso_huevo", "Rajas con papa, huevo y queso", "poblano:120 papa:120 huevo:100 claras:50 queso_oaxaca:30 cebolla:30 frijol:28 tortilla:45 aceite:5",
      "Asa, pela y corta los poblanos en tiras.|Cuece la papa en cubos y dórala con la cebolla 6 min.|Agrega las rajas y los huevos batidos y revuelve.|Pon el queso y tapa 1 min.|@F",
      "Los huevos van al final y a fuego bajo para que queden suaves."),
    c("col_guisada_res", "Col guisada con carne molida y arroz", "res:115 col:160 zanahoria:50 jitomate:80 cebolla:25 arroz:42 tortilla:30",
      _PIC + "Agrega cebolla, zanahoria rallada y jitomate picado, 4 min.|Agrega la col rebanada, tapa y cuece 10 min.|@A", "La col dura 3 semanas en el refri: cómprala una vez y úsala en varias comidas."),
    c("col_guisada_salchicha", "Col guisada con salchicha y papa", "salchicha:110 col:150 papa:100 zanahoria:40 cebolla:25 frijol:28 tortilla:45 aceite:4",
      "Dora la salchicha en rodajas 3 min.|Agrega cebolla, papa en cubitos y zanahoria, 6 min.|Agrega la col y un chorrito de vinagre, tapa 10 min.|@F", "Enjuaga la salchicha con agua caliente: le quitas parte del sodio."),
    c("nopales_chorizo_panela", "Nopales con chorizo, papa y panela", "nopales:150 chorizo:30 papa:90 panela:60 jitomate:50 cebolla:25 frijol:30 tortilla:60",
      "Asa los nopales en tiras 8 min.|Fríe el chorizo desmenuzado y quita el exceso de grasa.|Agrega la papa cocida, cebolla, jitomate y nopales, 6 min.|Termina con panela en cubos.|@F",
      "El chorizo es el condimento, no la proteína: esa la ponen la panela y el frijol."),
    c("nopales_camino_cerdo", "Nopales navegantes con cerdo en caldillo rojo", "cerdo:130 nopales:150 jitomate:80 guajillo:7 cebolla:25 papa:80 frijol:28 tortilla:45 aceite:3",
      "Cuece el cerdo en trozos 40 min y guarda el caldo.|Remoja 2 chiles guajillo y lícualos con jitomate y ajo.|Hierve la salsa con 2 tazas de caldo, la papa, los nopales cocidos y la carne, 12 min.|@F",
      "Receta de cuaresma de fonda: caldosita y llena mucho con pocas calorías."),
    c("nopales_huevo_caldillo", "Nopales en caldillo con huevo y panela", "nopales:150 huevo:100 claras:50 panela:40 jitomate:120 chile:6 cebolla:25 frijol:30 tortilla:60 aceite:3",
      "Licúa el jitomate con chile, ajo y cebolla y hiérvelo 6 min.|Agrega los nopales cocidos en tiras.|Rompe los huevos y las claras dentro del caldillo, tapa 5 min.|Termina con panela en cubos.|@F",
      "Los huevos se cuecen en el caldillo: nada de aceite extra."),
    c("champinones_pollo_mexicana", "Champiñones a la mexicana con pollo y arroz", "pechuga:130 champinon:120 jitomate:80 cebolla:30 chile:7 arroz:45 tortilla:30 aceite:5",
      "Dora el pollo en tiras 5 min.|Agrega los champiñones y deja que suelten su agua.|Agrega jitomate, cebolla y chile picados y epazote, 8 min.|@A", "No laves los champiñones bajo el chorro: límpialos con una servilleta."),
    c("champinones_chorizo_papa", "Champiñones con papa, chorizo y huevo", "champinon:120 papa:110 chorizo:25 huevo:100 claras:40 cebolla:25 frijol:28 tortilla:45",
      "Fríe el chorizo y quita el exceso de grasa.|Agrega papa cocida en cubos, cebolla y champiñones, 8 min.|Agrega los huevos batidos y revuelve.|@F", "La grasa del chorizo alcanza para dorar todo."),
    c("coliflor_guisada_pollo", "Coliflor guisada con pollo y chipotle", "pechuga:130 coliflor:150 jitomate:90 chipotle:6 cebolla:25 arroz:42 tortilla:30 aceite:5",
      "Dora el pollo en cubos 5 min.|Agrega la coliflor en ramitos, 3 min.|Agrega el jitomate licuado con chipotle y tapa 10 min.|@A", "La coliflor se termina de cocer en la salsa: así no queda aguada."),
    c("papas_chorizo_huevo_comida", "Papas con chorizo, huevo y frijoles", "papa:160 chorizo:35 huevo:100 claras:50 cebolla:25 frijol:32 tortilla:45",
      "Cuece las papas en cubos con sal 8 min.|Fríe el chorizo desmenuzado y quita el exceso de grasa.|Dora ahí las papas con la cebolla y agrega los huevos batidos.|@F", "El clásico de fonda, con huevo para que tenga proteína suficiente."),
    c("bistec_albanil", "Bistec al albañil con nopales, chorizo y queso", "res_magra:105 chorizo:15 nopales:110 cebolla:35 chile:6 queso_oaxaca:20 frijol:28 tortilla:75",
      "Fríe el chorizo.|Dora ahí el bistec en tiras 3 min.|Agrega cebolla, chile y nopales asados, 5 min.|Pon el queso encima y tapa.|@F", "Se llama así porque era la comida de obra: sartén, brasa y tortillas."),
    c("bistec_poblana", "Bistec con rajas, elote y arroz", "res_magra:112 poblano:90 elote:45 cebolla:35 jitomate:50 arroz:42 tortilla:30 aceite:4",
      "Dora el bistec en tiras 3 min y sácalo.|Saltea cebolla, rajas y elote 5 min.|Agrega el jitomate picado y la carne, 5 min.|@A", "Corta la carne en contra de la fibra: queda suave aunque sea barata."),
    c("bistec_papas_cambray", "Bistec con papas al ajillo y ensalada", "res_magra:115 papa:170 guajillo:4 lechuga:50 jitomate:40 limon:8 tortilla:45 aceite:6",
      "Cuece las papas en gajos 10 min.|Dora ajo en láminas y chile guajillo en aritos, y ahí las papas.|Asa el bistec 2 min por lado.|Alíña la ensalada con limón y sirve.", "Asa el bistec al último: 2 minutos por lado y a la mesa."),
    c("carne_deshebrada_poblano_papa", "Carne deshebrada al poblano con papas", "res_magra:112 poblano:80 papa:120 cebolla:25 jitomate:50 frijol:28 tortilla:45 aceite:4",
      "Cuece la carne con ajo y cebolla 1½ h (40 min en olla exprés) y deshébrala.|Asa los poblanos y córtalos en tiras.|Saltea cebolla, papa cocida y rajas; agrega jitomate y la carne, 6 min.|@F",
      "Deshebrada rinde el doble: 110 g por persona se ven como un plato lleno."),
    c("soya_nopales_mexicana", "Soya con nopales a la mexicana y arroz", "soya:45 nopales:110 jitomate:90 cebolla:30 chile:7 arroz:42 tortilla:45 aceite:5",
      "Hidrata la soya 10 min con sal y ajo y exprímela.|Dórala 4 min con la cebolla.|Agrega jitomate, chile y nopales cocidos, 8 min.|@A", "Sazona el agua donde hidratas la soya: es el momento en que toma sabor."),
    c("soya_roja_papa", "Soya en salsa roja con papas y frijoles", "soya:45 papa:110 jitomate:85 guajillo:7 cebolla:25 frijol:25 tortilla:60 aceite:5",
      "Hidrata la soya 10 min y exprímela.|Remoja 2 chiles guajillo y lícualos con jitomate, ajo y cebolla.|Dora la soya con la papa en cubos 5 min.|Agrega la salsa y tapa 12 min.|@F", "Con guajillo la soya queda muy parecida a un picadillo de fonda."),
    c("soya_verde_calabacita", "Soya en salsa verde con calabacitas y arroz", "soya:45 calabacita:130 tomate_verde:120 chile:7 cebolla:25 arroz:42 tortilla:45 aceite:5",
      "Hidrata la soya 10 min y exprímela.|Hierve los tomates verdes y el chile y lícualos con ajo y cilantro.|Dora la soya 4 min, agrega calabacita y salsa y tapa 8 min.|@A", "La proteína más barata del súper, y casi sin grasa."),
    c("higado_mexicana_papa", "Hígado a la mexicana con papas", "higado:130 papa:110 jitomate:90 cebolla:35 chile:7 frijol:28 tortilla:45 aceite:5",
      "Remoja el hígado 20 min en leche y escúrrelo; córtalo en tiras.|Dora la papa cocida con la cebolla.|Agrega jitomate y chile, 5 min.|Agrega el hígado los últimos 4 min.|@F",
      "Poco tiempo al fuego: el hígado muy cocido queda duro. Es de lo que más hierro tiene; una vez por semana basta."),
    c("calabacitas_elote_panela", "Calabacitas con elote, panela y frijoles", "calabacita:170 elote:60 panela:75 jitomate:70 cebolla:25 chile:6 frijol:38 tortilla:60 aceite:5",
      "Saltea cebolla, chile y elote 5 min.|Agrega jitomate y calabacita, tapa 8 min.|Agrega la panela en cubos y epazote.|@F", "Plato sin carne: la proteína la dan la panela y el frijol."),
    c("ejotes_huevo_panela", "Ejotes con huevo, jitomate y panela", "ejotes:140 huevo:100 claras:60 panela:30 jitomate:80 cebolla:25 arroz:40 tortilla:45 aceite:5",
      "Cuece los ejotes 6 min y escúrrelos.|Sofríe cebolla y jitomate 4 min y agrega los ejotes.|Agrega los huevos batidos y revuelve.|Termina con panela.|@A", "Ejote crujiente: 6 minutos de hervor y agua fría."),
]

# ── caldos, pozoles y sopas de plato completo ────────────────────────────────
CALDOS = [
    c("caldo_pollo_arroz_garbanzo", "Caldo de pollo con garbanzo, arroz y aguacate", "pollo:150 garbanzo:25 arroz:25 zanahoria:60 calabacita:80 cebolla:20 aguacate:25 limon:10 tortilla:45",
      "Cuece el pollo sin piel con ajo, cebolla y sal 35 min.|Agrega zanahoria y calabacita, 10 min.|Agrega el garbanzo y el arroz ya cocidos.|Sirve con aguacate, cilantro, chile y limón.",
      "Cuece a fuego bajo y quita la espuma: el caldo queda claro y con sabor."),
    c("caldo_tlalpeno_comida", "Caldo tlalpeño con pollo y arroz", "pechuga:120 garbanzo:28 zanahoria:60 ejotes:50 chipotle:6 aguacate:25 arroz:28 cebolla:20 limon:8 tortilla:30",
      "Cuece la pechuga 20 min y deshébrala; guarda el caldo.|En el caldo cuece zanahoria, ejotes y garbanzo con 1 chipotle, 12 min.|Regresa el pollo.|Sirve con arroz, aguacate y limón.",
      "El chipotle entero perfuma sin picar tanto; sácalo antes de servir."),
    c("caldo_xochitl", "Caldo xóchitl con pollo, arroz y aguacate", "pechuga:125 arroz:35 jitomate:60 cebolla:25 chile:5 aguacate:35 limon:10 calabacita:80 tortilla:45",
      "Cuece la pechuga con ajo y cebolla 20 min y deshébrala.|Agrega la calabacita al caldo, 8 min.|Sirve el arroz cocido con el pollo y el caldo muy caliente.|Termina con jitomate, cebolla, chile, cilantro, aguacate y limón.",
      "El pico de gallo va crudo encima: le da frescura y vitamina C."),
    c("caldo_pollo_milpa", "Sopa de milpa con pollo", "pechuga:120 elote:60 calabacita:100 champinon:60 poblano:50 cebolla:25 frijol:25 tortilla:60",
      "Cuece la pechuga 20 min y deshébrala; guarda el caldo.|Saltea cebolla, rajas y champiñones 4 min.|Agrega el caldo, elote y calabacita, 10 min.|Agrega frijoles cocidos, el pollo y epazote.",
      "Todo lo de la milpa en un plato; con flor de calabaza, si la encuentras, queda de lujo."),
    c("caldo_pollo_papa_col", "Caldo de pollo con col, papa y zanahoria", "pollo:150 col:100 papa:100 zanahoria:60 cebolla:20 arroz:25 limon:8 tortilla:30",
      "Cuece el pollo sin piel con ajo y cebolla 30 min.|Agrega papa y zanahoria, 10 min.|Agrega la col en gajos, 8 min.|Sirve con arroz, limón y chile picado.", "La col va al final: muy cocida huele fuerte."),
    c("caldo_pollo_rojo", "Caldo rojo de pollo con verduras (tipo piedra)", "pollo:150 papa:90 chayote:90 ejotes:50 guajillo:7 jitomate:50 cebolla:20 arroz:25 tortilla:45",
      "Cuece el pollo sin piel 30 min.|Licúa 2 chiles guajillo remojados con jitomate y ajo y agrégalo colado.|Agrega papa, chayote y ejotes, 15 min.|Sirve con arroz, epazote y limón.", "Fríe el chile licuado 2 min antes de echarlo al caldo: sabe más y no queda crudo."),
    c("caldo_res_chambarete", "Caldo de res con chayote, elote y col", "res_magra:115 chayote:100 elote:70 col:80 zanahoria:50 cebolla:20 limon:8 arroz:25 tortilla:45",
      "Cuece la carne con ajo, cebolla y sal 1½ h (45 min en olla exprés).|Agrega elote y zanahoria, 10 min.|Agrega chayote y col, 12 min.|Sirve con arroz, cilantro, chile y limón.", "Pide chambarete con hueso: es de lo más barato y hace el mejor caldo."),
    c("caldo_res_rojo_papa", "Caldo de res en chile guajillo con papas y nopales", "res_magra:115 papa:110 nopales:100 guajillo:8 jitomate:50 cebolla:20 limon:8 tortilla:60",
      "Cuece la carne 1½ h (45 min en olla exprés).|Licúa 3 chiles guajillo remojados con jitomate y ajo y agrégalo colado.|Agrega papa y nopales cocidos, 12 min.|Sirve con cebolla, cilantro y limón.", "Haz el doble y congela en porciones: aguanta 3 meses."),
    c("caldo_albondigas_verduras", "Caldo de albóndigas con verduras", "res:105 huevo:12 arroz:18 calabacita:90 zanahoria:60 papa:70 jitomate:70 cebolla:20 frijol:20 tortilla:45",
      "Mezcla la carne con huevo, la mitad del arroz, ajo y hierbabuena y forma bolitas.|Hierve jitomate licuado con 3 tazas de caldo.|Agrega las albóndigas y el resto del arroz, 15 min.|Agrega las verduras en cubos, 10 min.",
      "El caldo debe hervir suave cuando entran las albóndigas: así no se rompen."),
    c("caldo_albondigas_pollo", "Caldo de albóndigas de pollo con espinaca y arroz", "pechuga:125 huevo:12 avena:12 espinaca:70 zanahoria:60 jitomate:60 cebolla:20 arroz:30 tortilla:45",
      "Mezcla la pechuga molida con huevo, avena molida, ajo y cilantro y forma bolitas.|Hierve jitomate licuado con 3 tazas de caldo.|Agrega albóndigas, arroz y zanahoria, 18 min.|Agrega la espinaca 2 min antes de apagar.",
      "Moja tus manos para formar las bolitas: no se pegan."),
    c("caldo_pescado_verduras", "Caldo de pescado con papa y zanahoria", "tilapia:170 papa:110 zanahoria:60 jitomate:90 guajillo:6 cebolla:25 limon:12 tortilla:60 aceite:3",
      "Sofríe cebolla y ajo; agrega jitomate licuado con 2 chiles guajillo remojados.|Agrega 3 tazas de agua, papa y zanahoria, 12 min.|Agrega el pescado en trozos, 6 min.|Sirve con cilantro y limón.", "El pescado va al último: 6 minutos y apaga."),
    c("caldo_pescado_nopales", "Caldo de pescado con nopales y calabacita", "tilapia:170 nopales:100 calabacita:100 jitomate:90 chile:6 cebolla:25 limon:12 arroz:30 tortilla:30 aceite:3",
      "Sofríe cebolla, ajo y jitomate picado.|Agrega 3 tazas de agua, chile, epazote y los nopales cocidos, 8 min.|Agrega calabacita y el pescado en trozos, 7 min.|Sirve con arroz y limón.", "Ligero y rinde: pocas calorías y mucha proteína."),
    c("pozole_rojo_pollo", "Pozole rojo de pollo", "pechuga:135 maiz_pozole:45 guajillo:9 lechuga:50 cebolla:25 limon:12 tostada:24 aguacate:20",
      "Cuece el maíz hasta que reviente (1½ h, o 40 min en olla exprés).|Cuece la pechuga 20 min y deshébrala.|Licúa 3 chiles guajillo y 1 ancho remojados con ajo; cuélalo y agrégalo con el pollo, 15 min.|Sirve con lechuga, cebolla, orégano y limón.",
      "Con pechuga y sin manteca queda ligero: la fuerza está en el chile y el orégano."),
    c("pozole_verde_pollo", "Pozole verde de pollo", "pechuga:135 maiz_pozole:45 tomate_verde:110 poblano:30 pepitas:12 lechuga:50 cebolla:25 limon:12 tostada:24",
      "Cuece el maíz hasta que reviente.|Cuece la pechuga 20 min y deshébrala.|Licúa tomate verde cocido, poblano, pepitas doradas, cilantro y epazote; fríelo 5 min y agrégalo.|Sirve con lechuga, cebolla y limón.",
      "Agrega la salsa verde al final para que no pierda el color."),
    c("pozole_verde_cerdo", "Pozole verde de cerdo", "cerdo:130 maiz_pozole:45 tomate_verde:110 poblano:30 pepitas:12 lechuga:50 cebolla:25 limon:12 tostada:24",
      "Cuece el cerdo con ajo y cebolla 50 min (25 en olla exprés).|Agrega el maíz cocido.|Licúa tomate verde cocido, poblano, pepitas doradas y cilantro; fríelo 5 min y agrégalo.|Sirve con lechuga, cebolla y limón.",
      "Refrigera el caldo y quita la grasa que se cuaja arriba."),
    c("pozole_blanco_cerdo", "Pozole blanco de cerdo", "cerdo:135 maiz_pozole:48 lechuga:60 cebolla:30 guajillo:3 limon:15 tostada:24 aguacate:25",
      "Cuece el cerdo con ajo, cebolla y sal 50 min (25 en olla exprés).|Agrega el maíz cocido y hierve 15 min.|Sirve con lechuga, cebolla, orégano, chile piquín, aguacate y limón.", "Que cada quien se sirva el picante: el caldo queda para todos."),
    c("mole_olla_cerdo", "Mole de olla rápido con cerdo y verduras", "cerdo:130 elote:70 calabacita:90 ejotes:60 chayote:80 guajillo:8 jitomate:50 cebolla:20 limon:8 tortilla:60",
      "Cuece el cerdo en trozos 40 min (20 en olla exprés).|Licúa 3 chiles (guajillo y pasilla) remojados con jitomate y ajo y agrégalo colado.|Agrega elote y ejotes 8 min, y calabacita y chayote 10 min.|Sirve con epazote y limón.",
      "Con cerdo sale a la mitad que con res y sabe igual de bien."),
    c("sopa_azteca_panela", "Sopa azteca con pollo, panela y aguacate", "pechuga:100 tortilla:75 jitomate:110 pasilla:8 panela:30 aguacate:25 crema:8 cebolla:20 aceite:4",
      "Corta las tortillas en tiras y hornéalas 10 min (o 6 en la freidora de aire).|Licúa jitomate asado con chile pasilla remojado, ajo y cebolla; fríelo y agrega 3 tazas de caldo.|Agrega el pollo deshebrado.|Sirve con tortilla, panela, aguacate y crema.",
      "La tortilla horneada queda igual de crujiente sin freírla."),
    c("sopa_frijol_tarasca", "Sopa tarasca de frijol con pollo", "frijol:45 pechuga:90 jitomate:70 pasilla:6 queso_fresco:20 tortilla:60 crema:8 cebolla:20 aceite:3",
      "Licúa los frijoles con su caldo y jitomate asado; fríe todo 8 min.|Agrega el pollo deshebrado.|Hornea la tortilla en tiras.|Sirve con tortilla, chile pasilla tostado, queso y crema.", "El frijol licuado hace la sopa cremosa: casi no necesita crema."),
    c("sopa_lentejas_chorizo", "Sopa de lentejas con chorizo y verduras", "lentejas:70 chorizo:25 zanahoria:50 papa:70 jitomate:70 cebolla:20 espinaca:40 panela:35 tortilla:30",
      "Fríe el chorizo y quita el exceso de grasa.|Sofríe cebolla, zanahoria y papa.|Agrega jitomate licuado, lentejas y 4 tazas de agua; cuece 30 min.|Agrega la espinaca al final y sirve con panela.", "No hay que remojar las lentejas: solo enjuágalas."),
    c("sopa_lentejas_platano", "Lentejas con plátano macho, pollo y jitomate", "lentejas:60 pechuga:85 platano_macho:60 jitomate:80 cebolla:25 zanahoria:40 tortilla:45 aceite:4",
      "Cuece las lentejas 25 min.|Sofríe cebolla, zanahoria y jitomate, y agrégalos.|Agrega el pollo deshebrado y el plátano macho en rodajas doradas, 8 min.|@T", "El plátano macho bien maduro da el contraste dulce: con media pieza basta."),
    c("sopa_garbanzo_pollo_espinaca", "Sopa de garbanzo con pollo y espinaca", "garbanzo:45 pechuga:100 espinaca:80 jitomate:80 zanahoria:50 cebolla:25 tortilla:45 aceite:4",
      "Sofríe cebolla, zanahoria y ajo.|Agrega jitomate licuado, 3 tazas de caldo y el garbanzo cocido, 10 min.|Agrega el pollo deshebrado y la espinaca, 3 min.", "Machaca unos garbanzos dentro de la olla: el caldo espesa solo."),
    c("sopa_habas_panela", "Sopa de habas con nopales, huevo y panela", "habas:60 nopales:100 huevo:50 panela:35 jitomate:70 cebolla:25 tortilla:45 aceite:4",
      "Cuece las habas 45 min hasta que se deshagan.|Sofríe jitomate, cebolla y ajo y agrégalos con cilantro y hierbabuena.|Agrega los nopales cocidos, 8 min.|Sirve con huevo cocido y panela.", "Un chorrito de aceite de oliva y chile pasilla tostado al servir."),
    c("sopa_verduras_bistec", "Sopa de verduras con bistec y pasta", "res_magra:110 pasta:32 zanahoria:60 calabacita:80 ejotes:50 jitomate:80 cebolla:20 tortilla:30 aceite:3",
      "Dora el bistec en cubitos.|Agrega cebolla, zanahoria y jitomate licuado, 5 min.|Agrega 3 tazas de caldo, la pasta, ejotes y calabacita, 10 min.|Sirve con limón.", "Una sola olla: la pasta espesa el caldo."),
    c("sopa_fideo_albondigas", "Sopa de fideo con albóndigas de pollo", "pechuga:125 huevo:10 avena:10 pasta:40 jitomate:110 cebolla:20 calabacita:80 tortilla:30 aceite:4",
      "Mezcla la pechuga molida con huevo, avena y ajo y forma bolitas chicas.|Dora el fideo.|Agrega jitomate licuado y 3 tazas de caldo.|Agrega albóndigas y calabacita, 12 min.", "Bolitas chicas: se cuecen al mismo tiempo que el fideo."),
    c("sopa_conchas_atun", "Sopa de conchas con atún y verduras", "pasta:45 atun:100 zanahoria:60 chicharo:35 jitomate:110 cebolla:20 limon:8 tortilla:30 aceite:4",
      "Dora la pasta en el aceite.|Agrega jitomate licuado con ajo y 3 tazas de agua.|Agrega zanahoria en cubitos y chícharos, 10 min.|Agrega el atún al final.", "Usa el agua de la lata en el caldo: trae sabor (y cuenta como sal)."),
]

# ── a la plancha con guarnicion ──────────────────────────────────────────────
ASADO = {
    "pechuga": ("Pechuga asada", "pechuga:145 aceite:4 limon:6",
                "Marina la pechuga abierta con limón, ajo, orégano y sal 15 min.|Ásala 4 min por lado en el sartén bien caliente y déjala reposar 3 min.",
                "Reposar 3 minutos antes de cortar: el jugo se queda en la carne y no en la tabla."),
    "bistec": ("Bistec asado", "res_magra:115 aceite:3 limon:5",
               "Sazona el bistec con sal, pimienta y ajo justo antes de asarlo.|Ásalo 2 min por lado a fuego muy alto.",
               "Sartén humeando y carne seca: 2 minutos por lado, no más."),
    "chuleta": ("Lomo de cerdo asado", "cerdo:140 aceite:4 limon:6",
                "Marina el lomo en bisteces con ajo, orégano, limón y sal 15 min.|Ásalo 3 min por lado y déjalo reposar 3 min.",
                "El lomo es tan magro como la pechuga y suele costar menos: solo no lo cuezas de más."),
    "pescado": ("Pescado a la plancha", "tilapia:170 aceite:5 limon:10",
                "Seca el filete y sazónalo con ajo, sal y pimienta.|Ásalo 3 min por lado y termina con limón.",
                "Seca el filete con una servilleta y no lo muevas: se despega solo cuando ya doró."),
}
GUARNICION = {
    "rajas": ("rajas, elote y frijoles", "poblano:60 elote:45 cebolla:20 frijol:28 tortilla:45", "Saltea las rajas con elote y cebolla 6 min.|@F"),
    "calabacitas": ("calabacitas a la mexicana y arroz", "calabacita:130 jitomate:50 cebolla:15 arroz:42 tortilla:30", "Cocina calabacita, jitomate y cebolla tapados 8 min.|@A"),
    "pure": ("puré de papa y ejotes", "papa:170 leche_light:30 ejotes:70 tortilla:30", "Cuece la papa 20 min y machácala con la leche y sal.|Cuece los ejotes 6 min."),
    "nopales": ("ensalada de nopales y frijoles", "nopales:120 jitomate:50 cebolla:15 frijol:32 tortilla:60", "Mezcla los nopales cocidos con jitomate, cebolla, cilantro y limón.|@F"),
    "espagueti": ("espagueti rojo y ensalada", "pasta:45 jitomate:70 lechuga:40 pepino:50", "Cuece el espagueti 9 min y mézclalo con jitomate licuado y ajo, ya frito.|Pica la ensalada."),
    "papas": ("papas al horno y ensalada", "papa:180 lechuga:50 jitomate:40 tortilla:30", "Hornea las papas en gajos 30 min a 200 °C (18 en la freidora de aire).|Pica la ensalada."),
    "vapor": ("verduras al vapor y arroz", "brocoli:70 zanahoria:50 calabacita:60 arroz:45 tortilla:30", "Cuece la verdura al vapor 6 min.|@A"),
    "charros": ("frijoles charros y nopales", "frijol:38 chorizo:8 jitomate:40 cebolla:15 nopales:90 tortilla:60", "Sofríe chorizo, cebolla y jitomate y agrega los frijoles con su caldo, 8 min.|Asa los nopales 4 min por lado."),
    "col": ("ensalada de col y arroz", "col:90 zanahoria:30 arroz:45 tortilla:30", "Rebana la col y ralla la zanahoria; alíñalas con limón, vinagre y sal.|@A"),
    "betabel": ("ensalada de betabel y naranja, y arroz", "betabel:80 naranja:70 lechuga:30 arroz:40 tortilla:30", "Cuece el betabel 35 min (12 en microondas) y mézclalo con gajos de naranja y lechuga.|@A"),
    "guacamole": ("elote asado y guacamole", "elote:95 aguacate:40 jitomate:30 cebolla:10 tortilla:60", "Asa el elote 10 min.|Machaca el aguacate con jitomate, cebolla y limón."),
    "lentejas": ("lentejas guisadas", "lentejas:42 jitomate:50 zanahoria:35 cebolla:15 tortilla:45", "Guisa las lentejas cocidas con jitomate, cebolla y zanahoria, 10 min."),
    "arroz_elote": ("arroz, elote y rajas", "arroz:45 elote:35 poblano:45 cebolla:15 tortilla:30", "Dora el arroz con cebolla, rajas y elote; agrega el doble de agua y tapa 20 min."),
    "chayote": ("chayotes al vapor y arroz", "chayote:150 queso_fresco:10 arroz:42 tortilla:30", "Cuece el chayote en gajos 12 min y ponle queso y orégano.|@A"),
    "ejotes": ("ejotes al jitomate y frijoles", "ejotes:100 jitomate:50 cebolla:15 frijol:30 tortilla:45", "Cuece los ejotes 6 min y saltéalos con jitomate y cebolla.|@F"),
    "coliflor": ("coliflor gratinada y arroz", "coliflor:120 queso_oaxaca:15 arroz:42 tortilla:30", "Cuece la coliflor 6 min y gratínala con el queso 5 min.|@A"),
    "rusa": ("ensalada rusa", "papa:130 zanahoria:45 chicharo:30 mayonesa:5 yogur_griego:25 tortilla:45", "Cuece papa y zanahoria en cubitos y mézclalas con chícharos, yogur griego y un poco de mayonesa."),
    "champinon": ("champiñones al ajo y arroz", "champinon:90 cebolla:20 arroz:45 tortilla:30", "Saltea los champiñones con cebolla y ajo 6 min.|@A"),
    "platano": ("arroz, frijoles y plátano macho", "arroz:32 frijol:25 platano_macho:45 tortilla:30", "Dora el plátano macho en rodajas con muy poco aceite.|@A|@F"),
}
ASADOS = {
    "pechuga": "rajas calabacitas pure nopales espagueti papas vapor col betabel guacamole lentejas arroz_elote chayote ejotes coliflor rusa champinon platano",
    "bistec": "rajas pure nopales papas charros espagueti col guacamole ejotes champinon arroz_elote",
    "chuleta": "rajas calabacitas pure nopales papas charros col lentejas espagueti ejotes platano arroz_elote betabel guacamole",
    "pescado": "calabacitas pure papas vapor col arroz_elote chayote ejotes rusa espagueti betabel nopales",
}


def _asados() -> list[Variante]:
    out = []
    for k, lista in ASADOS.items():
        carne, gramos, hacer, consejo = ASADO[k]
        for g in lista.split():
            dicho, g_gua, p_gua = GUARNICION[g]
            out.append(Variante(f"asado_{k}_{g}", f"{carne} con {dicho}", T, ing(gramos, g_gua), pasos(p_gua, hacer, "@P"),
                                ("olla",), consejo))
    return out


# ── empanizados (al horno o en freidora de aire) ─────────────────────────────
_EMP = "huevo:15 pan_molido:22 aceite:5"
_HORNO = "Hornéala 18 min a 200 °C o ponla 12 min en la freidora de aire, con el aceite rociado."
EMPANIZADO = {
    "pollo": ("Milanesa de pollo", "pechuga:130 " + _EMP, "Pasa la pechuga aplanada por huevo batido y pan molido con ajo y orégano.|" + _HORNO),
    "cerdo": ("Milanesa de cerdo", "cerdo:125 " + _EMP, "Pasa la milanesa por huevo batido y pan molido con ajo y pimienta.|" + _HORNO),
    "pescado": ("Pescado empanizado", "tilapia:155 limon:8 " + _EMP, "Seca el filete y pásalo por huevo batido y pan molido con ajo.|Hornéalo 14 min a 200 °C o ponlo 10 min en la freidora de aire."),
}
EMPANIZADOS = {
    "pollo": "pure espagueti papas calabacitas nopales charros rusa",
    "cerdo": "pure espagueti nopales papas arroz_elote charros rusa col",
    "pescado": "pure vapor calabacitas espagueti chayote papas",
}


def _empanizados() -> list[Variante]:
    out = []
    for k, lista in EMPANIZADOS.items():
        carne, gramos, hacer = EMPANIZADO[k]
        for g in lista.split():
            dicho, g_gua, p_gua = GUARNICION[g]
            out.append(Variante(f"empanizado_{k}_{g}", f"{carne} con {dicho}", T, ing(gramos, g_gua),
                                pasos(hacer, p_gua, "@E"), ("olla",),
                                "En horno o freidora de aire usa 1 cucharadita de aceite; frita absorbe varias veces más."))
    out += [
        c("milanesa_cerdo_salsa_verde", "Milanesa de cerdo en salsa verde con frijoles", "cerdo:125 huevo:15 pan_molido:20 tomate_verde:130 chile:7 cebolla:20 frijol:30 tortilla:45 aceite:5",
          "Empaniza la milanesa y hornéala 18 min a 200 °C (12 en la freidora de aire).|Hierve los tomates verdes y el chile y lícualos con ajo y cilantro; hierve la salsa 5 min.|Báñala justo al servir.|@F|@E", "La salsa va al servir: así la milanesa sigue crujiente."),
        c("milanesa_res_salsa_roja", "Milanesa de res en salsa roja con arroz", "res_magra:115 huevo:15 pan_molido:20 jitomate:95 guajillo:6 cebolla:20 arroz:42 tortilla:30 aceite:5",
          "Empaniza la milanesa y hornéala 15 min a 200 °C (10 en la freidora de aire).|Remoja 2 chiles guajillo y lícualos con jitomate asado y ajo; hierve la salsa 5 min.|Báñala justo al servir.|@A|@E", "Aplana la carne: rinde más y se cuece pareja."),
        c("milanesa_pollo_parmesana", "Milanesa de pollo con jitomate y queso gratinado", "pechuga:125 huevo:15 pan_molido:18 jitomate:120 queso_oaxaca:28 cebolla:15 pasta:42 aceite:4",
          "Empaniza la pechuga y hornéala 15 min a 200 °C.|Haz una salsa espesa de jitomate, ajo y orégano, 8 min.|Pon salsa y queso sobre la milanesa y gratina 4 min.|Sirve con espagueti.", "La \"parmesana\" de casa: con queso Oaxaca sale mejor y más barata."),
        c("nuggets_pollo_camote", "Trocitos de pollo empanizados con camote y ensalada", "pechuga:130 huevo:15 avena:22 camote:170 lechuga:50 jitomate:50 limon:8 aceite:5",
          "Pasa los cubos de pechuga por huevo y avena molida con paprika y ajo.|Corta el camote en bastones.|Hornea todo 20 min a 200 °C (14 en la freidora de aire), volteando a la mitad.|Sirve con ensalada.", "La avena molida empaniza igual que el pan y suma fibra."),
        c("nuggets_pescado_col", "Trocitos de pescado empanizados con ensalada de col", "tilapia:165 huevo:15 pan_molido:20 col:110 zanahoria:40 yogur_griego:25 limon:12 arroz:40 aceite:5",
          "Pasa el pescado en trozos por huevo y pan molido con ajo.|Hornéalo 12 min a 200 °C (9 en la freidora de aire).|Mezcla col, zanahoria, yogur griego, limón y sal.|@A", "La ensalada de col con yogur en lugar de crema: más proteína y menos grasa."),
        c("milanesa_soya", "Milanesas de soya y avena con ensalada y arroz", "soya:40 avena:20 huevo:50 claras:30 pan_molido:15 lechuga:60 jitomate:60 limon:8 arroz:35 aceite:6",
          "Hidrata la soya y exprímela muy bien.|Mézclala con huevo, claras, avena molida, ajo y cebolla y forma milanesas.|Pásalas por pan molido y hornéalas 18 min a 200 °C.|@A", "Deja reposar la mezcla 15 min: la avena la amarra y no se rompe."),
        c("cordon_bleu_casero", "Pechuga rellena de jamón y queso con puré", "pechuga:125 jamon:25 queso_oaxaca:20 huevo:12 pan_molido:15 papa:160 leche_light:30 brocoli:70 aceite:4",
          "Rellena la pechuga abierta con jamón y queso y ciérrala con palillos.|Pásala por huevo y pan molido.|Hornéala 25 min a 190 °C (16 en la freidora de aire).|Sirve con puré de papa y brócoli al vapor.", "Séllala con palillos y déjala reposar 5 min para que el queso no se salga."),
    ]
    return out


# ── al horno, rellenos y pasteles ────────────────────────────────────────────
HORNO = [
    c("pechuga_rellena_espinaca", "Pechuga rellena de espinaca y panela con arroz", "pechuga:135 espinaca:70 panela:35 cebolla:15 zanahoria:60 arroz:42 tortilla:30 aceite:5",
      "Saltea la espinaca con cebolla.|Rellena la pechuga abierta con espinaca y panela y ciérrala con palillos.|Dórala 3 min por lado y hornéala 15 min a 190 °C.|@A", "Exprime la espinaca antes de rellenar o el relleno se hace agua."),
    c("pechuga_rellena_rajas", "Pechuga rellena de rajas y queso con frijoles", "pechuga:135 poblano:60 queso_oaxaca:30 cebolla:15 jitomate:60 frijol:28 tortilla:45 aceite:5",
      "Asa, pela y corta el poblano en tiras.|Rellena la pechuga con rajas y queso y ciérrala con palillos.|Dórala 3 min por lado y hornéala 15 min a 190 °C.|Sirve con salsa de jitomate.|@F", "Corta en rodajas al servir: se ve de restaurante y rinde más."),
    c("pechuga_rellena_champinon", "Pechuga rellena de champiñones con puré", "pechuga:135 champinon:80 queso_oaxaca:25 cebolla:20 papa:160 leche_light:30 ejotes:60 aceite:5",
      "Saltea champiñones y cebolla hasta que se sequen.|Rellena la pechuga con champiñones y queso y ciérrala.|Dórala y hornéala 15 min a 190 °C.|Sirve con puré y ejotes al vapor.", "El champiñón debe quedar seco antes de rellenar."),
    c("pollo_horno_adobado_camote", "Pollo adobado al horno con camote y ejotes", "pollo:155 guajillo:9 camote:140 ejotes:80 cebolla:20 limon:6 tortilla:45 aceite:4",
      "Licúa 3 chiles guajillo remojados con ajo, vinagre, comino y orégano.|Unta el pollo sin piel y el camote en gajos.|Hornea 40 min a 200 °C (25 en la freidora de aire).|Los ejotes van los últimos 10 min.", "Una charola, un horneado: precalienta y no abras la puerta."),
    c("pollo_horno_ajo_verduras", "Pollo al horno con ajo, calabacita, zanahoria y papa", "pollo:155 papa:120 calabacita:100 zanahoria:70 cebolla:25 limon:8 tortilla:30 aceite:5",
      "Mezcla el pollo sin piel con ajo, limón, orégano y sal.|Pon la papa y la zanahoria en la charola 10 min antes.|Agrega el pollo y la calabacita y hornea 35 min a 200 °C.", "La papa y la zanahoria entran primero: tardan más que la calabacita."),
    c("pollo_airfryer_papas_col", "Pollo en freidora de aire con papas y ensalada de col", "pollo:155 papa:170 col:90 zanahoria:30 limon:8 yogur_griego:20 aceite:5",
      "Marina el pollo sin piel con paprika, ajo, limón y sal.|Ponlo en la freidora de aire 22 min a 190 °C, volteando a la mitad.|Las papas en gajos van 16 min.|Mezcla col, zanahoria, yogur y limón.", "No amontones la canasta: el aire tiene que pasar para que dore."),
    c("pollo_rostizado_casa_nopales", "Pollo rostizado con nopales, frijoles y salsa verde", "pollo_rostizado:130 nopales:120 tomate_verde:80 chile:6 cebolla:20 frijol:32 tortilla:60",
      "Asa los nopales 4 min por lado.|Hierve los tomates verdes y el chile y lícualos con cilantro.|Deshuesa el pollo y quítale la piel.|@F", "Un pollo rostizado sin piel es de las comidas rápidas con mejor proteína."),
    c("pollo_rostizado_espagueti", "Pollo rostizado con espagueti y ensalada", "pollo_rostizado:130 pasta:48 jitomate:80 lechuga:50 pepino:60 limon:8 cebolla:15 aceite:3",
      "Cuece el espagueti 9 min y mézclalo con jitomate licuado y ajo, ya frito.|Deshuesa el pollo y quítale la piel.|Pica la ensalada y alíñala con limón.", "Quita la piel: ahí está la mayor parte de la grasa y la sal."),
    c("pollo_rostizado_calabacitas", "Pollo rostizado con calabacitas y arroz", "pollo_rostizado:130 calabacita:140 elote:40 jitomate:60 cebolla:20 arroz:42 tortilla:30 aceite:4",
      "Cocina calabacita, elote, jitomate y cebolla tapados 8 min.|Deshuesa el pollo y quítale la piel.|@A", "Con los huesos haz caldo: 40 minutos y ya tienes la sopa de mañana."),
    c("pescado_horno_jitomate_papa", "Pescado al horno con papas y jitomate", "tilapia:170 papa:150 jitomate:90 cebolla:30 pimiento:40 limon:10 tortilla:30 aceite:6",
      "Rebana la papa delgada y hornéala 15 min a 200 °C con aceite y sal.|Pon encima cebolla, pimiento, jitomate y el pescado con ajo y limón.|Hornea 15 min más.", "La papa va primero sola: el pescado se cuece en 15 minutos."),
    c("pescado_empapelado_espinaca", "Pescado empapelado con espinaca, elote y arroz", "tilapia:170 espinaca:70 elote:45 jitomate:60 cebolla:20 chile:5 limon:8 arroz:42 aceite:5",
      "Pon en papel aluminio la espinaca, el elote, el pescado y el jitomate en rodajas.|Sazona con ajo, epazote, limón y sal y cierra bien.|Hornea 18 min a 200 °C (o 12 en el comal tapado).|@A", "Se cuece en su vapor: es de las formas con menos grasa."),
    c("pescado_costra_cacahuate", "Pescado con costra de cacahuate y chayotes", "tilapia:165 cacahuate:14 pan_molido:10 chayote:150 arroz:42 limon:10 tortilla:30 aceite:3",
      "Pica el cacahuate y mézclalo con pan molido, ajo y chile en polvo.|Presiona la mezcla sobre el pescado.|Hornea 14 min a 200 °C.|Cuece el chayote en gajos 12 min.|@A", "La costra protege el pescado: queda jugoso por dentro."),
    c("pastel_azteca", "Pastel azteca de pollo (budín de tortilla)", "pechuga:115 tortilla:75 tomate_verde:130 chile:7 poblano:50 elote:40 queso_oaxaca:28 crema:8 cebolla:20",
      "Hierve los tomates verdes y el chile y lícualos con ajo y cilantro.|En un refractario pon capas de tortilla, salsa, pollo deshebrado, rajas, elote y queso.|Hornea 20 min a 190 °C (o 8 min en el microondas).|Deja reposar 5 min antes de cortar.", "Con tortillas de ayer queda mejor: no se deshacen."),
    c("pastel_azteca_rojo_res", "Pastel azteca de carne en salsa roja", "res:100 tortilla:75 jitomate:110 guajillo:7 calabacita:80 elote:35 queso_oaxaca:25 cebolla:20",
      _PIC + "Remoja 2 chiles guajillo y lícualos con jitomate, ajo y cebolla.|Pon capas de tortilla, salsa, carne, calabacita y queso.|Hornea 20 min a 190 °C y deja reposar 5 min.", "Rinde para toda la semana si lo congelas en porciones."),
    c("pastel_papa_carne", "Pastel de papa con carne molida", "res:110 papa:190 zanahoria:40 chicharo:30 jitomate:60 cebolla:20 leche_light:40 queso_oaxaca:15",
      _PIC + "Agrega cebolla, zanahoria y jitomate, 8 min, y los chícharos.|Haz puré con la papa y la leche.|En un refractario pon carne, puré y queso y gratina 12 min a 200 °C.", "Haz el puré con leche descremada: queda cremoso sin mantequilla."),
    c("pastel_papa_atun", "Pastel de papa con atún y elote", "atun:105 papa:190 elote:40 jitomate:60 cebolla:20 leche_light:40 queso_oaxaca:20 aceite:4",
      "Sofríe cebolla, jitomate y elote y agrega el atún escurrido.|Haz puré con la papa y la leche.|Pon capas de puré y atún y termina con queso.|Gratina 12 min a 200 °C.", "Barato, rinde y se lleva bien en un recipiente."),
    c("pastel_carne", "Pastel de carne con puré y verduras", "res:115 huevo:20 avena:18 zanahoria:60 jitomate:50 cebolla:20 papa:150 leche_light:30 ejotes:50",
      "Mezcla la carne con huevo, avena, zanahoria rallada, cebolla y ajo.|Ponla en un molde y báñala con jitomate licuado.|Hornea 40 min a 190 °C.|Sirve con puré y ejotes.", "Deja reposar 10 min antes de rebanar para que no se desmorone."),
    c("pan_carne_pollo", "Pastel de pechuga con espinaca y arroz", "pechuga:135 huevo:20 avena:18 espinaca:60 zanahoria:40 jitomate:60 cebolla:20 arroz:42 aceite:4",
      "Mezcla la pechuga molida con huevo, avena, espinaca picada, zanahoria y ajo.|Hornea en un molde 35 min a 190 °C.|Haz salsa de jitomate y báñalo.|@A", "Rebanado frío sirve para la torta de la cena."),
    c("lasana_calabacita", "Lasaña de calabacita con carne", "res:115 calabacita:200 jitomate:110 cebolla:20 queso_oaxaca:35 requeson:30 pan_integral:30",
      _PIC + "Agrega jitomate licuado, ajo y orégano y cuece 10 min.|Rebana la calabacita a lo largo y ásala 1 min por lado.|Pon capas de calabacita, carne, requesón y queso y hornea 20 min a 190 °C.", "Asa la calabacita antes: si va cruda suelta agua."),
    c("lasana_pasta_pollo", "Lasaña casera de pollo y espinaca", "pechuga:115 pasta:50 espinaca:70 jitomate:110 requeson:35 queso_oaxaca:25 cebolla:20 aceite:3",
      "Haz salsa de jitomate con cebolla, ajo y orégano, 10 min.|Mezcla el pollo deshebrado con espinaca y requesón.|Pon capas de pasta cocida, pollo, salsa y queso.|Hornea 20 min a 190 °C.", "Congela las porciones sobrantes: aguantan 2 meses."),
    c("papas_rellenas_carne", "Papas rellenas de picadillo con ensalada", "papa:220 res:105 zanahoria:40 jitomate:60 cebolla:20 queso_oaxaca:15 lechuga:50 limon:6",
      "Hornea las papas enteras 50 min a 200 °C (o 8 min en el microondas).|" + _PIC + "Agrega cebolla, zanahoria y jitomate, 10 min.|Ahueca las papas, rellénalas, pon queso y gratina 5 min.", "Con cáscara: ahí está buena parte de la fibra."),
    c("papas_rellenas_pollo_brocoli", "Papas rellenas de pollo, brócoli y queso", "papa:220 pechuga:115 brocoli:90 queso_oaxaca:25 yogur_griego:30 cebolla:15 aceite:3",
      "Hornea las papas enteras 50 min a 200 °C (o 8 min en el microondas).|Saltea pollo deshebrado, brócoli y cebolla.|Mezcla con la pulpa de papa y el yogur, rellena y pon queso.|Gratina 5 min.", "El yogur griego hace de crema y suma proteína."),
    c("papas_rellenas_atun", "Papas rellenas de atún con elote", "papa:220 atun:90 elote:40 pimiento:40 cebolla:15 yogur_griego:35 queso_oaxaca:15 limon:6",
      "Cuece o hornea las papas enteras.|Mezcla el atún con elote, pimiento, cebolla, yogur y limón.|Rellena las papas, pon queso y gratina 5 min.", "Fría también funciona: buena para llevar."),
    c("calabacitas_rellenas_carne", "Calabacitas rellenas de carne con arroz", "calabacita:220 res:110 jitomate:70 cebolla:20 zanahoria:30 queso_oaxaca:20 arroz:42 tortilla:30",
      _PIC + "Agrega cebolla, zanahoria, jitomate y la pulpa de la calabacita, 8 min.|Rellena las calabacitas, pon queso y hornea 20 min a 190 °C.|@A", "Usa también la pulpa que quitas: no se tira nada."),
    c("calabacitas_rellenas_panela", "Calabacitas rellenas de elote, frijol y panela", "calabacita:220 elote:55 frijol:32 panela:65 jitomate:70 poblano:40 cebolla:20 tortilla:45 aceite:4",
      "Saltea cebolla, elote, rajas y jitomate con la pulpa de la calabacita, 8 min.|Agrega los frijoles cocidos.|Rellena, pon panela y hornea 20 min a 190 °C (o 10 en la freidora de aire).", "Cambia la panela por queso Oaxaca si lo quieres gratinado."),
    c("calabacitas_rellenas_atun", "Calabacitas rellenas de atún con arroz", "calabacita:220 atun:105 jitomate:70 elote:35 cebolla:20 queso_oaxaca:18 arroz:42 aceite:4",
      "Saltea cebolla, jitomate, elote y la pulpa de la calabacita.|Agrega el atún escurrido.|Rellena, pon queso y hornea 18 min a 190 °C.|@A", "Precuece las calabacitas 3 min en el microondas: el horno tarda menos."),
    c("chiles_rellenos_picadillo", "Chiles poblanos rellenos de picadillo (sin capear) con arroz", "poblano:180 res:105 papa:60 zanahoria:35 jitomate:110 cebolla:20 arroz:35 tortilla:30",
      "Asa y pela los chiles y quítales las semillas.|" + _PIC + "Agrega papa y zanahoria en cubitos y jitomate, 12 min.|Rellena los chiles y báñalos con caldillo de jitomate.|Hornea 10 min.|@A", "Sin capear te ahorras casi toda la grasa y se siente más el chile."),
    c("chiles_rellenos_atun", "Chiles rellenos de atún en salsa de jitomate", "poblano:150 atun:85 papa:80 jitomate:120 elote:30 cebolla:20 frijol:28 tortilla:45 aceite:4",
      "Asa y pela los chiles y quítales las semillas.|Sofríe cebolla, papa cocida y elote y agrega el atún.|Rellena los chiles y caliéntalos en la salsa de jitomate.|@F", "También se comen fríos, con limón y cebolla morada."),
    c("chiles_rellenos_frijol_queso", "Chiles rellenos de frijol con queso y arroz", "poblano:180 frijol:42 queso_oaxaca:45 huevo:50 jitomate:110 cebolla:20 arroz:35 tortilla:30 aceite:4",
      "Asa y pela los chiles.|Rellénalos con frijoles refritos y queso.|Caliéntalos en caldillo de jitomate 8 min.|Sirve con arroz y huevo cocido.", "Frijol y queso juntos dan la misma proteína que un bistec chico."),
    c("chiles_rellenos_pollo_elote", "Chiles rellenos de pollo con elote en crema ligera", "poblano:180 pechuga:120 elote:45 yogur_griego:50 crema:10 cebolla:20 arroz:38 aceite:4",
      "Asa y pela los chiles.|Saltea cebolla y elote y agrega el pollo deshebrado.|Rellena los chiles.|Báñalos con yogur griego y crema mezclados, sin hervir.|@A", "Mitad yogur griego y mitad crema: misma textura, más proteína."),
    c("pimientos_rellenos_carne_arroz", "Pimientos rellenos de carne con arroz", "pimiento:190 res:110 arroz:35 jitomate:80 zanahoria:35 cebolla:20 queso_oaxaca:18",
      _PIC + "Agrega cebolla, zanahoria y jitomate, 8 min, y mezcla con el arroz cocido.|Rellena los pimientos, pon queso y hornea 25 min a 190 °C (15 en la freidora de aire).", "Los pimientos verdes son los más baratos; los rojos, los más dulces."),
    c("croquetas_atun_horno", "Croquetas de atún al horno con ensalada y arroz", "atun:100 papa:120 huevo:40 pan_molido:18 lechuga:50 jitomate:50 limon:8 arroz:32 aceite:5",
      "Mezcla el atún con puré de papa, huevo, cebolla y perejil.|Forma croquetas y pásalas por pan molido.|Hornéalas 18 min a 200 °C (12 en la freidora de aire).|@A", "Refrigéralas 20 min antes de hornear: se mantienen enteras."),
    c("croquetas_pollo_brocoli", "Croquetas de pollo y brócoli con espagueti", "pechuga:120 brocoli:90 huevo:40 avena:20 pasta:40 jitomate:80 cebolla:15 aceite:5",
      "Mezcla el pollo cocido picado con brócoli picado, huevo, avena molida y ajo.|Forma croquetas y hornéalas 18 min a 200 °C.|Cuece el espagueti y mézclalo con salsa de jitomate.", "Buena forma de comer brócoli si no te gusta solo."),
    c("budin_elote_pollo", "Budín de elote y calabacita con pollo", "pechuga:110 elote:80 calabacita:110 huevo:50 claras:40 queso_oaxaca:22 poblano:40 cebolla:20 tortilla:30 aceite:3",
      "Licúa la mitad del elote con el huevo y las claras.|Mezcla con calabacita, rajas, el resto del elote y el pollo deshebrado.|Pon queso y hornea 30 min a 180 °C.|Sirve con ensalada o salsa.", "Se corta mejor tibio, y frío sirve de lunch."),
    c("hamburguesa_pollo_avena", "Hamburguesas de pollo y avena con ensalada de col", "pechuga:130 avena:22 huevo:25 bolillo:65 col:80 zanahoria:30 jitomate:50 yogur_griego:20 aceite:4",
      "Mezcla la pechuga molida con avena, huevo, ajo y cebolla y forma 2 medallones.|Ásalos 5 min por lado.|Sirve en bolillo con jitomate y ensalada de col con yogur.|@P", "Aplasta el centro del medallón con el pulgar: así no se infla."),
    c("hamburguesa_frijol", "Hamburguesas de frijol con panela y ensalada", "frijol:45 avena:20 huevo:50 panela:45 bolillo:65 lechuga:40 jitomate:60 cebolla:15 aceite:5",
      "Machaca los frijoles escurridos con avena, huevo, comino y ajo.|Forma medallones y dóralos 4 min por lado.|Sirve en bolillo con panela, lechuga y jitomate.|@P", "Escurre muy bien los frijoles: si van aguados no se forman."),
]

# ── pastas y fideo seco ──────────────────────────────────────────────────────
_AGUA = "Guarda media taza del agua de la pasta: con eso la salsa se pega y no necesitas más aceite."
PASTAS = [
    c("fideo_seco_pollo", "Fideo seco al chipotle con pollo y aguacate", "pasta:62 pechuga:120 jitomate:110 chipotle:7 aguacate:30 queso_fresco:12 crema:8 cebolla:20 aceite:4",
      "Dora el fideo moviendo hasta que quede color avellana.|Agrega jitomate licuado con chipotle, ajo y cebolla, y 1½ tazas de caldo.|Tapa a fuego bajo hasta que se seque, 10 min.|Agrega el pollo deshebrado y sirve con aguacate, queso y crema.",
      "Dora bien el fideo: es lo que le da sabor de fonda."),
    c("fideo_seco_huevo_panela", "Fideo seco en salsa pasilla con panela y huevo", "pasta:62 panela:50 huevo:100 jitomate:90 pasilla:8 aguacate:25 cebolla:20 aceite:4",
      "Dora el fideo.|Remoja 3 chiles pasilla y lícualos con jitomate asado, ajo y cebolla.|Agrega la salsa y 1½ tazas de caldo, tapa 10 min.|Sirve con panela, huevo cocido y aguacate.", "Déjalo reposar tapado 5 min: termina de absorber sin pegarse."),
    c("fideo_seco_atun", "Fideo seco con atún y chícharos", "pasta:62 atun:105 chicharo:35 jitomate:110 cebolla:20 limon:6 aceite:4",
      "Dora el fideo.|Agrega jitomate licuado con ajo y cebolla y 1½ tazas de agua.|Tapa 10 min y agrega chícharos y atún.|Sirve con limón.", "De despensa: sale con lo que ya tienes en la alacena."),
    c("espagueti_rojo_pollo", "Espagueti rojo con pollo y calabacita", "pasta:62 pechuga:120 jitomate:120 calabacita:90 cebolla:20 queso_oaxaca:12 aceite:5",
      "Cuece la pasta 9 min.|Dora el pollo en tiras 5 min y agrega calabacita y cebolla.|Agrega jitomate licuado con ajo y orégano, 8 min.|Mezcla con la pasta y termina con queso.", _AGUA),
    c("espagueti_chipotle_pollo", "Espagueti en crema de chipotle con pollo", "pasta:62 pechuga:120 jitomate:70 chipotle:8 crema:15 yogur_griego:40 champinon:60 cebolla:20 aceite:4",
      "Cuece la pasta 9 min.|Dora el pollo y los champiñones 6 min.|Licúa jitomate, chipotle, crema y yogur.|Agrega la salsa a fuego bajo 2 min y mezcla con la pasta.", "Mitad yogur griego: queda cremosa con más proteína y menos grasa."),
    c("espagueti_carne_champinon", "Tallarines con carne molida y champiñones", "pasta:60 res:110 champinon:80 jitomate:110 zanahoria:35 cebolla:20",
      _PIC + "Agrega cebolla, zanahoria rallada y champiñones, 5 min.|Agrega jitomate licuado con ajo y orégano, 12 min.|Mezcla con la pasta cocida.", "La zanahoria rallada endulza la salsa y le quita lo ácido al jitomate."),
    c("espagueti_albondigas", "Espagueti con albóndigas de res", "pasta:58 res:105 huevo:12 pan_molido:8 jitomate:130 cebolla:20 zanahoria:30 aceite:2",
      "Mezcla la carne con huevo, pan molido, ajo y perejil y forma bolitas chicas.|Dóralas y quita la grasa que suelten.|Agrega jitomate licuado con cebolla y zanahoria, 18 min.|Sirve sobre la pasta.", _AGUA),
    c("espagueti_atun_jitomate", "Espagueti con atún, jitomate y espinaca", "pasta:62 atun:110 jitomate:120 espinaca:60 cebolla:20 limon:5 aceite:6",
      "Cuece la pasta 9 min.|Sofríe ajo, cebolla y jitomate picado 6 min.|Agrega el atún y la espinaca, 2 min.|Mezcla con la pasta.", _AGUA),
    c("espagueti_sardina", "Espagueti con sardina en tomate", "pasta:62 sardina:115 jitomate:90 cebolla:25 chile:5 espinaca:50 limon:6 aceite:3",
      "Cuece la pasta 9 min.|Sofríe cebolla, ajo, chile y jitomate picado.|Agrega la sardina con su salsa y la espinaca, 4 min.|Mezcla con la pasta y termina con limón.", "Una lata de sardina rinde para dos: el pescado con más omega 3 por peso gastado."),
    c("espagueti_salchicha", "Espagueti con salchicha, jitomate y chícharos", "pasta:62 salchicha:90 jitomate:120 chicharo:40 cebolla:20 panela:30 aceite:3",
      "Cuece la pasta 9 min.|Dora la salchicha en rodajas con la cebolla.|Agrega jitomate licuado con ajo, 8 min, y los chícharos.|Mezcla con la pasta y sirve con panela.", "No le pongas sal a la salsa: la salchicha ya trae."),
    c("codito_blanco_jamon", "Codito blanco con jamón, elote y poblano", "pasta:62 jamon:80 elote:45 poblano:50 yogur_griego:70 crema:10 queso_oaxaca:12 cebolla:15",
      "Cuece el codito 9 min y escúrrelo.|Saltea cebolla, rajas y elote 4 min.|Mezcla con jamón, yogur griego y crema sin que hierva.|Termina con queso.", "El de las fiestas, con yogur griego en lugar de media lata de crema."),
    c("coditos_atun_frios", "Coditos fríos con atún, zanahoria y chícharos", "pasta:60 atun:110 zanahoria:50 chicharo:40 yogur_griego:45 mayonesa:7 limon:6 lechuga:30",
      "Cuece el codito 9 min y enfríalo.|Cuece la zanahoria en cubitos 5 min.|Mezcla con atún, chícharos, yogur, mayonesa y limón.|Sirve sobre lechuga.", "Bueno para llevar: aguanta 2 días en el refri."),
    c("coditos_pollo_brocoli_queso", "Coditos con pollo, brócoli y queso", "pasta:60 pechuga:120 brocoli:100 queso_oaxaca:25 leche_light:80 cebolla:15 aceite:3",
      "Cuece el codito y agrega el brócoli los últimos 3 min.|Dora el pollo en cubos.|Calienta la leche con el queso hasta que se derrita.|Mezcla todo.", "Brócoli en la misma olla de la pasta: un traste menos."),
    c("pasta_pollo_calabacita_limon", "Pasta con pollo, calabacita y limón", "pasta:62 pechuga:120 calabacita:120 limon:12 cebolla:20 queso_fresco:20 aceite:7",
      "Cuece la pasta 9 min.|Dora el pollo en cubos y agrega ajo y calabacita en rodajas, 5 min.|Mezcla con la pasta, limón y un poco de su agua.|Termina con queso.", "Ralla un poco de cáscara de limón: levanta el sabor sin sal."),
    c("pasta_requeson_espinaca", "Pasta con requesón, espinaca y pollo", "pasta:62 requeson:50 espinaca:90 pechuga:90 cebolla:20 jitomate:60 aceite:5",
      "Cuece la pasta 9 min.|Saltea cebolla, ajo, jitomate y espinaca 4 min y agrega el pollo.|Mezcla el requesón con un poco de agua de la pasta.|Junta todo.", _AGUA),
    c("pasta_camaron_chipotle", "Pasta con camarón al chipotle", "pasta:62 camaron:120 jitomate:90 chipotle:6 yogur_griego:35 cebolla:20 aceite:5",
      "Cuece la pasta 9 min.|Saltea el camarón 2 min y sácalo.|Fríe jitomate licuado con chipotle y ajo 6 min y agrega el yogur fuera del fuego.|Mezcla con pasta y camarón.", "Para un día especial: con camarón pacotilla sale mucho más barato."),
    c("pasta_verduras_panela", "Pasta con verduras asadas y panela", "pasta:65 panela:80 calabacita:90 pimiento:50 champinon:60 jitomate:80 cebolla:20 aceite:6",
      "Cuece la pasta 9 min.|Hornea las verduras en cubos 18 min a 210 °C (o saltéalas a fuego alto).|Mezcla con la pasta y ajo.|Termina con panela en cubos.", "La verdura asada concentra su sabor: no hace falta crema."),
    c("pasta_lentejas_bolonesa", "Espagueti a la boloñesa de lentejas", "pasta:55 lentejas:55 jitomate:130 zanahoria:50 cebolla:25 queso_fresco:35 aceite:5",
      "Cuece las lentejas 25 min y escúrrelas.|Sofríe cebolla, zanahoria y ajo 5 min.|Agrega jitomate licuado y las lentejas, 12 min.|Sirve sobre la pasta con queso.", "Trigo con leguminosa: juntos completan la proteína."),
    c("pasta_soya_bolonesa", "Espagueti a la boloñesa de soya", "pasta:60 soya:40 jitomate:130 zanahoria:45 cebolla:25 queso_fresco:20 aceite:6",
      "Hidrata la soya y exprímela.|Dórala con cebolla y zanahoria rallada 5 min.|Agrega jitomate licuado, ajo y orégano, 12 min.|Sirve sobre la pasta con queso.", "Nadie nota la diferencia con carne si la soya se dora bien."),
    c("sopa_seca_municion_pollo", "Sopa seca de munición con pollo y verduras", "pasta:60 pechuga:120 zanahoria:45 chicharo:35 jitomate:100 cebolla:20 aceite:5",
      "Dora la pasta en el aceite.|Agrega jitomate licuado con ajo y cebolla y 1½ tazas de caldo.|Agrega zanahoria y chícharos, tapa 12 min.|Agrega el pollo deshebrado.", "Fuego bajo y tapado: la pasta se cuece con el vapor."),
    c("espagueti_verde_cerdo", "Espagueti verde (poblano) con lomo de cerdo", "pasta:60 cerdo:125 poblano:80 leche_light:70 yogur_griego:35 cebolla:15 elote:30 aceite:4",
      "Asa y pela el poblano y lícualo con leche, yogur y ajo.|Cuece la pasta 9 min.|Asa el lomo en tiras 6 min.|Calienta la salsa sin que hierva y mezcla con pasta y elote; pon encima la carne.", "La salsa no debe hervir después del yogur o se corta."),
    c("espagueti_ajo_bistec", "Espagueti al ajo con tiras de bistec y brócoli", "pasta:60 res_magra:115 brocoli:100 guajillo:3 aceite:8 limon:5",
      "Cuece la pasta y agrega el brócoli los últimos 3 min.|Dora ajo en láminas y chile guajillo en aritos a fuego bajo.|Asa el bistec en tiras 3 min.|Mezcla todo con un poco del agua de la pasta.", _AGUA),
]

# ── arroces y tazones ────────────────────────────────────────────────────────
ARROCES = [
    c("arroz_rojo_pollo_chicharo", "Arroz rojo con pollo, chícharos y zanahoria", "arroz:65 pollo:140 jitomate:70 zanahoria:50 chicharo:40 cebolla:20 aceite:4",
      "Dora el pollo sin piel y resérvalo.|Dora el arroz 3 min y agrega jitomate licuado con ajo y cebolla.|Agrega el doble de caldo, las verduras y el pollo.|Tapa a fuego bajo 22 min.", "Lava el arroz hasta que el agua salga clara: queda suelto."),
    c("arroz_verde_pollo", "Arroz verde (poblano) con pollo y elote", "arroz:65 pechuga:125 poblano:70 elote:45 cebolla:20 aceite:5",
      "Licúa poblano, cilantro, ajo y cebolla con el caldo.|Dora el arroz 3 min y agrega el licuado y el elote.|Tapa a fuego bajo 20 min.|Agrega el pollo deshebrado y deja reposar 5 min.", "Con el cilantro crudo en el licuado el arroz queda bien verde."),
    c("arroz_tumbada_pescado", "Arroz a la tumbada con pescado (caldoso)", "arroz:60 tilapia:165 jitomate:110 pimiento:40 cebolla:25 guajillo:4 limon:8 aceite:5",
      "Sofríe cebolla, ajo y pimiento.|Agrega jitomate licuado con 1 chile guajillo y el arroz, 3 min.|Agrega 4 tazas de caldo y epazote; cuece 18 min.|Agrega el pescado en trozos los últimos 6 min.", "Es veracruzano y va caldoso: sírvelo en plato hondo."),
    c("arroz_atun_jalapeno", "Arroz con atún, elote y rajas de jalapeño", "arroz:62 atun:110 elote:45 zanahoria:40 chile:8 cebolla:20 aceite:5",
      "Dora el arroz con cebolla.|Agrega zanahoria, elote y el doble de agua; tapa 18 min.|Agrega atún y rajas de chile y deja reposar 5 min.", "El atún se agrega con el fuego apagado para que no se seque."),
    c("arroz_frito_res", "Arroz frito casero con bistec y verduras", "arroz:62 res_magra:100 huevo:50 zanahoria:45 brocoli:60 chicharo:25 cebolla:20 aceite:7",
      "Usa arroz cocido del día anterior.|Dora el bistec en tiras a fuego alto y sácalo.|Saltea las verduras 4 min y haz a un lado el huevo revuelto.|Agrega arroz y carne, 3 min.", "Con arroz frío de ayer: el recién hecho se bate."),
    c("arroz_frito_jamon_huevo", "Arroz frito con jamón, huevo y verduras", "arroz:62 jamon:75 huevo:100 claras:30 zanahoria:45 chicharo:35 cebolla:20 aceite:6",
      "Usa arroz cocido del día anterior.|Saltea cebolla, zanahoria y chícharos 4 min.|Agrega el jamón picado y el huevo revuelto.|Agrega el arroz y saltea 3 min.", "No agregues sal: el jamón ya trae suficiente."),
    c("arroz_frito_cerdo_pina", "Arroz frito con cerdo y piña", "arroz:62 cerdo:125 pina:70 pimiento:50 huevo:50 cebolla:20 aceite:6",
      "Dora el cerdo en cubitos 7 min.|Agrega pimiento, cebolla y piña, 4 min.|Agrega el huevo revuelto y el arroz frío, 3 min.", "Dora la piña antes: suelta su azúcar y perfuma el arroz."),
    c("moros_pollo", "Moros con cristianos y pollo asado", "arroz:42 frijol:38 pechuga:125 cebolla:20 pimiento:35 platano_macho:40 aceite:5",
      "Sofríe cebolla, pimiento y ajo.|Agrega el arroz, los frijoles cocidos y el doble de su caldo; tapa 20 min.|Asa la pechuga 4 min por lado.|Sirve con plátano macho dorado.|@P", "Cuece el arroz en el caldo del frijol: ahí está el color y el sabor."),
    c("moros_cerdo", "Moros con cristianos y lomo de cerdo", "arroz:42 frijol:38 cerdo:130 cebolla:25 pimiento:35 naranja:50 aceite:5",
      "Sofríe cebolla, pimiento y ajo.|Agrega arroz, frijoles y el doble de su caldo; tapa 20 min.|Marina el lomo con naranja, ajo y comino y ásalo 3 min por lado.|@P", "La naranja con comino es el mojo de diario: sin aceite extra."),
    c("moros_huevo_platano", "Arroz con frijoles, huevo estrellado y plátano", "arroz:45 frijol:42 huevo:100 claras:60 platano_macho:55 queso_fresco:20 aceite:4",
      "Calienta los frijoles con su caldo.|Dora el plátano macho en rodajas.|Estrella los huevos con las claras.|@A", "De los platos completos más baratos que existen."),
    c("arroz_lentejas_huevo", "Arroz con lentejas y huevo, estilo casero", "arroz:42 lentejas:48 huevo:100 claras:40 zanahoria:50 cebolla:35 aceite:5",
      "Cuece las lentejas 20 min.|Dora la cebolla en rodajas hasta que quede oscura.|Agrega arroz, zanahoria, lentejas y agua; tapa 18 min.|Sirve con huevo.", "La cebolla bien dorada encima hace el plato."),
    c("arroz_poblano_res", "Arroz con carne molida, rajas y elote", "arroz:55 res:118 poblano:70 elote:45 jitomate:50 cebolla:20",
      _PIC + "Agrega cebolla, rajas, elote y el arroz, 3 min.|Agrega jitomate licuado y el doble de agua.|Tapa a fuego bajo 20 min.", "Todo en una olla: la carne le da sabor al arroz."),
    c("arroz_morisqueta", "Morisqueta de cerdo en salsa roja", "arroz:55 frijol:22 cerdo:130 jitomate:110 guajillo:5 cebolla:20 queso_fresco:15 aceite:3",
      "Cuece el arroz blanco con sal.|Cuece el cerdo en trozos y dóralo.|Agrega jitomate licuado con 1 chile guajillo, ajo y cebolla, 12 min.|Sirve sobre el arroz con frijoles y queso.", "Es de Michoacán: arroz blanco sin sal casi, porque la salsa ya trae."),
    c("bowl_bistec_nopales", "Tazón de arroz, frijol, bistec y nopales", "arroz:42 frijol:28 res_magra:115 nopales:100 jitomate:50 aguacate:25 limon:8 aceite:4",
      "Asa los nopales en tiras 6 min.|Asa el bistec en tiras 3 min.|Arma el tazón con arroz, frijoles, nopales, jitomate y aguacate.|@A|@F", "Arma los recipientes separados: arroz abajo, verdura fresca arriba."),
    c("bowl_cerdo_adobado_pina", "Tazón de cerdo al pastor con arroz y piña", "arroz:50 cerdo:130 guajillo:8 pina:70 cebolla:25 col:60 frijol:20 limon:8 aceite:4",
      "Marina el cerdo en tiras con guajillo licuado, vinagre y ajo 30 min.|Dóralo a fuego alto 7 min con la piña.|Sirve sobre el arroz con col, frijoles y limón.|@A", "Fuego alto y en tandas: así se dora como en el trompo."),
    c("bowl_atun_aguacate_arroz", "Tazón de atún, pepino, zanahoria y aguacate", "arroz:60 atun:115 pepino:80 zanahoria:50 aguacate:35 limon:12 aceite:2",
      "Cuece el arroz y déjalo entibiar.|Mezcla el atún con limón y chile.|Arma el tazón con pepino, zanahoria rallada y aguacate.|@A", "Sin cocinar casi nada: bueno para días de calor."),
    c("bowl_pescado_col", "Tazón de pescado con arroz, col y frijol", "arroz:45 tilapia:165 col:80 zanahoria:30 frijol:22 yogur_griego:25 limon:12 chipotle:4 aceite:4",
      "Sazona el pescado con ajo, comino y limón y ásalo 3 min por lado.|Mezcla yogur, chipotle y limón.|Arma el tazón con arroz, frijoles, col, pescado y la salsa.|@A", "Es el taco de pescado en plato, sin el capeado."),
    c("bowl_soya_verduras", "Tazón de soya con arroz, elote y aguacate", "arroz:48 soya:42 elote:45 jitomate:60 aguacate:35 lechuga:40 limon:10 guajillo:4 aceite:4",
      "Hidrata la soya, exprímela y dórala con guajillo licuado y ajo.|Arma el tazón con arroz, elote, jitomate, lechuga y aguacate.|Termina con limón.|@A", "Sazona la soya como si fuera carne de tacos: comino, ajo y chile."),
    c("arroz_verduras_panela", "Arroz con verduras y panela asada", "arroz:55 panela:98 calabacita:80 zanahoria:50 elote:40 jitomate:60 cebolla:20 aceite:4",
      "Dora el arroz con cebolla y agrega jitomate licuado.|Agrega las verduras y el doble de agua, tapa 20 min.|Asa la panela en rebanadas 1 min por lado.|Sirve junto.", "Panela asada: se dora por fuera y no se derrite."),
    c("arroz_salchicha_huevo", "Arroz con salchicha, pimiento y huevo", "arroz:60 salchicha:80 huevo:100 claras:30 pimiento:50 cebolla:20 jitomate:50 aceite:3",
      "Dora la salchicha con la cebolla.|Agrega pimiento, jitomate licuado y el arroz, 3 min.|Agrega el doble de agua y tapa 20 min.|Sirve con huevo.", "Barato y rápido; con una vez por semana es suficiente."),
]

# ── enchiladas, tacos, tostadas y antojitos de comida ────────────────────────
_ENCH = "Pasa las tortillas por el comal, no por aceite.|"
ANTOJITOS = [
    c("enchiladas_verdes_queso", "Enchiladas verdes de queso con frijoles", "tortilla:105 tomate_verde:140 chile:8 queso_oaxaca:60 frijol:32 cebolla:20 lechuga:30 yogur_griego:25 aceite:3",
      "Hierve los tomates verdes y el chile y lícualos con ajo y cilantro.|" + _ENCH + "Rellena de queso, enrolla y baña con la salsa.|Termina con yogur, cebolla y lechuga.|@F|@M", "Calentar la tortilla en comal en vez de freírla quita buena parte de la grasa del plato."),
    c("enchiladas_verdes_cerdo", "Enchiladas verdes de cerdo", "tortilla:90 tomate_verde:140 chile:8 cerdo:115 queso_fresco:15 crema:8 cebolla:20 frijol:18 aceite:3",
      "Cuece el cerdo y deshébralo.|Hierve los tomates verdes y el chile y lícualos con ajo y cilantro.|" + _ENCH + "Rellena, enrolla y baña con la salsa.|Termina con queso, crema y cebolla.|@M", "El caldo del cerdo sirve para aligerar la salsa."),
    c("enchiladas_rojas_queso_papa", "Enchiladas rojas de papa con queso", "tortilla:90 papa:100 queso_fresco:45 jitomate:90 guajillo:8 huevo:50 frijol:28 lechuga:30 cebolla:15 aceite:4",
      "Remoja 3 chiles guajillo y lícualos con jitomate asado y ajo; fríe la salsa.|" + _ENCH + "Rellena de papa machacada con queso, enrolla y baña.|Sirve con huevo cocido, lechuga y frijoles.|@M", "Estilo mineras: papa, zanahoria y chile guajillo."),
    c("enchiladas_mineras_pollo", "Enchiladas mineras de pollo con papa y zanahoria", "tortilla:90 pechuga:105 papa:80 zanahoria:50 guajillo:9 jitomate:40 queso_fresco:20 lechuga:30 aceite:5",
      "Remoja 4 chiles guajillo y lícualos con ajo, orégano y un poco de jitomate.|Cuece papa y zanahoria en cubos y dóralas en la salsa.|" + _ENCH + "Rellena de pollo, enrolla y pon encima la verdura y el queso.|@M", "La papa y la zanahoria salteadas en el mismo adobo son el secreto."),
    c("enchiladas_suizas", "Enchiladas suizas de pollo ligeras", "tortilla:90 pechuga:105 tomate_verde:120 chile:7 leche_light:50 yogur_griego:40 queso_oaxaca:22 cebolla:20 aceite:3",
      "Licúa tomate verde cocido, chile, ajo, leche y yogur; calienta sin hervir.|" + _ENCH + "Rellena de pollo, enrolla y baña con la salsa.|Pon queso y gratina 5 min.|@M", "Yogur y leche en lugar de crema: siguen siendo cremosas."),
    c("enchiladas_atun_rojas", "Enchiladas rojas de atún", "tortilla:90 atun:105 jitomate:100 guajillo:7 queso_fresco:15 cebolla:25 lechuga:30 frijol:18 aceite:4",
      "Remoja 2 chiles guajillo y lícualos con jitomate asado y ajo; fríe la salsa.|Sofríe cebolla y atún.|" + _ENCH + "Rellena, enrolla y baña.|Termina con queso y lechuga.|@M", "El relleno de atún sale en 5 minutos."),
    c("enchiladas_verdes_nopales_panela", "Enchiladas verdes de nopales con panela", "tortilla:90 nopales:110 panela:60 tomate_verde:140 chile:8 frijol:30 cebolla:20 crema:8 aceite:3",
      "Saltea los nopales cocidos con cebolla.|Hierve los tomates verdes y el chile y lícualos con cilantro.|" + _ENCH + "Rellena de nopales y panela, enrolla y baña.|@F|@M", "Sin carne: la proteína la ponen la panela y los frijoles."),
    c("entomatadas_pollo_comida", "Entomatadas de pollo con frijoles", "tortilla:90 pechuga:100 jitomate:140 chile:5 queso_fresco:18 crema:6 cebolla:20 frijol:25 aceite:3",
      "Licúa jitomate cocido con chile, ajo y cebolla y fríe la salsa.|" + _ENCH + "Rellena de pollo, dobla y baña.|Termina con queso, crema y cebolla.|@F|@M", "Con jitomate muy maduro no hace falta azúcar en la salsa."),
    c("entomatadas_carne", "Entomatadas de carne molida con frijoles", "tortilla:90 res:95 jitomate:140 chile:5 zanahoria:30 queso_fresco:15 cebolla:20 frijol:22",
      _PIC + "Agrega cebolla y zanahoria rallada.|Licúa jitomate cocido con chile y ajo y fríe la salsa.|" + _ENCH + "Rellena, dobla y baña.|@F|@M", "Una cucharada de picadillo por tortilla es suficiente."),
    c("enfrijoladas_pollo_chipotle", "Enfrijoladas de pollo al chipotle", "tortilla:90 frijol:48 pechuga:90 chipotle:5 queso_fresco:18 crema:6 cebolla:20 aguacate:20 aceite:3",
      "Licúa los frijoles con su caldo y 1 chipotle; caliéntalos con cebolla.|" + _ENCH + "Rellena de pollo, dobla y baña con el frijol.|Termina con queso, crema y aguacate.|@M", "El frijol licuado con hojas de aguacate tostadas sabe a Oaxaca."),
    c("enfrijoladas_res", "Enfrijoladas de carne deshebrada", "tortilla:90 frijol:48 res_magra:90 queso_fresco:15 cebolla:25 jitomate:40 aceite:3",
      "Cuece la carne y deshébrala.|Licúa los frijoles con su caldo y ajo.|" + _ENCH + "Rellena, dobla y baña con el frijol.|Termina con queso, cebolla y salsa.|@M", "Buena manera de usar la carne que sobró del caldo."),
    c("enfrijoladas_huevo_nopales", "Enfrijoladas de huevo con nopales", "tortilla:90 frijol:48 huevo:100 claras:50 nopales:90 queso_fresco:15 cebolla:20 aceite:4",
      "Licúa los frijoles con su caldo y caliéntalos.|Haz los huevos revueltos con los nopales cocidos.|" + _ENCH + "Rellena, dobla y baña.|Termina con queso y cebolla.|@M", "Plato completo por muy poco dinero."),
    c("enmoladas_queso_pollo", "Enmoladas de pollo con queso y plátano macho", "tortilla:90 mole:26 pechuga:105 queso_fresco:15 platano_macho:45 cebolla:20 jitomate:30",
      "Disuelve el mole en 1 taza de caldo con jitomate licuado, 10 min.|Dora el plátano macho en rodajas.|" + _ENCH + "Rellena de pollo, dobla y baña.|Termina con queso y cebolla.|@M", "Mole ligero de caldo: que cubra la tortilla, no que la ahogue."),
    c("enmoladas_cerdo", "Enmoladas de cerdo con frijoles", "tortilla:90 mole:26 cerdo:110 queso_fresco:12 cebolla:20 frijol:22 jitomate:30",
      "Cuece el cerdo y deshébralo.|Disuelve el mole en 1 taza de su caldo con jitomate licuado.|" + _ENCH + "Rellena, dobla y baña.|@F|@M", "Usa el caldo del cerdo sin grasa para el mole."),
    c("tacos_papa_rajas_panela", "Tacos de papa con rajas, panela y frijoles", "tortilla:105 papa:110 poblano:80 panela:80 cebolla:25 frijol:30 aceite:5",
      "Cuece la papa en cubos y dórala con cebolla.|Agrega las rajas y la panela en cubos, 3 min.|Sirve en tacos con frijoles y salsa.|@F|@M", "Taco de canasta de los buenos, pero recién hecho y sin grasa."),
    c("tacos_canasta_horno", "Tacos sudados de frijol, papa y carne", "tortilla:105 frijol:28 papa:70 res:95 jitomate:50 guajillo:4 cebolla:30",
      "Haz un picadillo con la carne, papa y jitomate con guajillo.|Rellena la mitad de las tortillas con frijol y la otra con picadillo.|Acomódalos en un recipiente con cebolla y tápalos con un trapo 15 min.|Sirve con salsa verde.|@M", "Los de canasta en casa, con menos grasa porque no se bañan en aceite."),
    c("tacos_dorados_pollo_horno", "Tacos dorados de pollo al horno con ensalada", "tortilla:105 pechuga:115 lechuga:60 jitomate:70 queso_fresco:18 yogur_griego:25 cebolla:15 frijol:18 aceite:6",
      "Rellena las tortillas calientes con pollo y enróllalas.|Barnízalas con poco aceite y hornéalas 15 min a 210 °C (10 en la freidora de aire).|Sirve con lechuga, salsa, yogur y queso.|@M", "Calienta la tortilla antes de enrollar para que no se rompa."),
    c("tacos_dorados_atun_papa", "Tacos dorados de atún con papa y ensalada", "tortilla:90 atun:100 papa:90 lechuga:60 jitomate:60 limon:8 cebolla:15 queso_fresco:12 aceite:6",
      "Mezcla el atún con papa machacada, cebolla y chile.|Rellena las tortillas calientes y enróllalas.|Hornéalas 15 min a 210 °C (10 en la freidora de aire).|Sirve con ensalada y salsa.|@M", "La papa une el relleno y lo hace rendir."),
    c("tacos_dorados_frijol_panela", "Tacos dorados de frijol con panela y ensalada de nopales", "tortilla:105 frijol:42 panela:65 nopales:110 jitomate:60 cebolla:15 limon:8 aceite:6",
      "Rellena las tortillas calientes con frijoles refritos y panela y enróllalas.|Hornéalas 15 min a 210 °C (10 en la freidora de aire).|Sirve con ensalada de nopales y salsa.|@M", "Barnizados con 1 cucharadita de aceite quedan igual de dorados."),
    c("tacos_cerdo_pastor", "Tacos al pastor caseros de cerdo", "tortilla:105 cerdo:130 guajillo:9 pina:70 cebolla:30 limon:10 jitomate:30 aceite:4",
      "Licúa 3 chiles guajillo remojados con achiote, vinagre, ajo y jugo de piña.|Marina el cerdo en láminas 1 h (o toda la noche).|Dóralo a fuego alto en tandas con la piña, 7 min.|Sirve con cebolla, cilantro y limón.|@P", "Lomo o pierna en láminas delgadas: se dora en minutos."),
    c("tacos_suadero_casero", "Tacos de bistec con papas, cebolla y salsa verde", "tortilla:105 res_magra:115 papa:80 cebolla:35 tomate_verde:70 chile:6 limon:8 aceite:5",
      "Dora la papa cocida en cubitos.|Asa el bistec picado con cebolla a fuego alto 4 min.|Hierve los tomates verdes y el chile y lícualos con cilantro.|Sirve en tacos con limón.|@P", "Pica la carne chiquita: se dora más y rinde."),
    c("tacos_carnitas_ligeras", "Tacos de carnitas ligeras de lomo con guacamole", "tortilla:105 cerdo:135 naranja:50 aguacate:35 cebolla:25 limon:10 chile:5 aceite:2",
      "Cuece el cerdo con naranja, ajo, laurel, sal y agua que lo cubra hasta que se seque, 1 h.|Deja que se dore en su propia grasa, 8 min.|Machaca el aguacate con cebolla, chile y limón.|Sirve en tacos.|@M", "Sin manteca: el agua se evapora y la carne se dora en lo poco que suelta."),
    c("tacos_pescado_empanizado", "Tacos de pescado empanizado al horno con col", "tortilla:90 tilapia:160 pan_molido:18 huevo:12 col:90 yogur_griego:30 limon:12 chipotle:4 aceite:4",
      "Empaniza el pescado en tiras y hornéalo 12 min a 210 °C (9 en la freidora de aire).|Mezcla yogur, chipotle y limón.|Sirve en tacos con col rebanada y la salsa.|@E", "Estilo Ensenada sin freír: la salsa de yogur suma proteína."),
    c("tacos_higado_encebollado", "Tacos de hígado encebollado con nopales", "tortilla:105 higado:130 cebolla:80 nopales:90 chile:6 limon:8 aceite:5",
      "Remoja el hígado 20 min en leche, escúrrelo y córtalo en tiras.|Dora la cebolla en rodajas 8 min.|Agrega el hígado y el chile, 4 min.|Sirve en tacos con nopales asados.", "Limón encima: ayuda a absorber el hierro. Una vez por semana basta."),
    c("tostadas_picadillo", "Tostadas de picadillo con frijoles", "tostada:36 res:105 papa:70 zanahoria:35 jitomate:60 frijol:25 lechuga:40 queso_fresco:15 cebolla:15",
      _PIC + "Agrega cebolla, papa y zanahoria en cubitos y jitomate licuado, 12 min.|Unta las tostadas de frijol.|Termina con picadillo, lechuga y queso.|@M", "Arma al momento para que la tostada no se ablande."),
    c("tostadas_cochinita", "Tostadas de cochinita con frijoles y cebolla morada", "tostada:36 cerdo:130 naranja:60 cebolla:45 frijol:28 limon:10 lechuga:30 aceite:2",
      "Cuece el cerdo con achiote, naranja y ajo 40 min en olla exprés y deshébralo.|Desflema la cebolla en limón con sal.|Unta las tostadas de frijol y pon la carne.|@M", "Con la cochinita ya hecha es una comida de 5 minutos."),
    c("tostadas_pollo_panela_aguacate", "Tostadas de pollo con frijol, aguacate y panela", "tostada:36 pechuga:115 frijol:28 aguacate:30 panela:25 lechuga:40 jitomate:50 cebolla:10",
      "Deshebra el pollo cocido.|Unta las tostadas de frijol.|Pon pollo, lechuga, jitomate, panela y aguacate.|Sirve con salsa.|@M", "El aguacate en lugar de crema: grasa de la buena."),
    c("tostadas_ceviche_soya", "Tostadas de ceviche de soya", "tostada:36 soya:45 jitomate:80 pepino:70 cebolla:25 chile:6 limon:30 aguacate:40",
      "Hidrata la soya en agua caliente con limón y sal, 15 min, y exprímela.|Mézclala con jitomate, pepino, cebolla, chile, cilantro y más limón.|Refrigérala 20 min.|Sirve en tostadas con aguacate.", "Se parece mucho al de pescado y cuesta bastante menos."),
    c("tostadas_atun_zanahoria", "Tostadas de atún con zanahoria, elote y aguacate", "tostada:36 atun:115 zanahoria:50 elote:35 yogur_griego:30 limon:10 aguacate:30 lechuga:30",
      "Ralla la zanahoria.|Mezcla atún, zanahoria, elote, yogur y limón.|Sirve en tostadas con lechuga y aguacate.|@M", "Yogur griego en lugar de mayonesa."),
    c("sopes_pollo", "Sopes de pollo con frijoles", "masa:140 frijol:28 pechuga:110 lechuga:40 queso_fresco:18 tomate_verde:60 chile:5 cebolla:15 aceite:3",
      "Haz los sopes de masa y cuécelos en el comal; pellizca la orilla.|Unta frijoles y pon pollo deshebrado.|Termina con salsa verde, lechuga, cebolla y queso.|@M", "En el comal, sin freír: crujientes de la orilla y suaves en medio."),
    c("sopes_chorizo_papa", "Sopes de chorizo con papa y panela", "masa:140 frijol:35 chorizo:30 papa:70 panela:45 lechuga:40 cebolla:15 jitomate:40",
      "Haz los sopes de masa y cuécelos en el comal.|Fríe el chorizo, quita el exceso de grasa y dora ahí la papa.|Unta frijoles y pon la papa con chorizo.|Termina con lechuga, panela y salsa.|@M", "Un chorizo chico alcanza para 2 porciones."),
    c("sopes_bistec", "Sopes de bistec con nopales y frijoles", "masa:140 frijol:28 res_magra:100 nopales:80 queso_fresco:15 cebolla:15 jitomate:50 chile:4 aceite:3",
      "Haz los sopes de masa y cuécelos en el comal.|Asa el bistec picado y los nopales.|Unta frijoles y arma con carne, nopales, salsa y queso.|@M", "La masa de harina de maíz se hace en 2 minutos con agua tibia y sal."),
    c("huarache_bistec", "Huarache de bistec con nopal y salsa verde", "masa:140 frijol:30 res_magra:105 nopales:90 queso_fresco:15 tomate_verde:70 chile:6 cebolla:15 aceite:3",
      "Rellena la masa de frijol, forma el huarache y cuécelo en el comal 5 min por lado.|Asa el bistec y el nopal.|Hierve los tomates verdes y el chile y lícualos con cilantro.|Arma con salsa, carne, nopal y queso.|@M", "Estilo Jamaica pero sin manteca."),
    c("huarache_pollo", "Huarache de pollo con salsa roja", "masa:140 frijol:30 pechuga:110 lechuga:40 queso_fresco:18 jitomate:70 guajillo:5 cebolla:15 aceite:3",
      "Rellena la masa de frijol, forma el huarache y cuécelo en el comal 5 min por lado.|Licúa jitomate asado con guajillo y ajo.|Arma con pollo deshebrado, salsa, lechuga, cebolla y queso.|@M", "Haz varios y guárdalos cocidos: se recalientan en el comal."),
    c("gorditas_picadillo", "Gorditas de picadillo con frijoles", "masa:140 res:100 papa:60 zanahoria:30 jitomate:60 frijol:22 lechuga:30 cebolla:15",
      _PIC + "Agrega cebolla, papa, zanahoria y jitomate, 12 min.|Haz gorditas de masa y cuécelas en el comal 5 min por lado.|Ábrelas y rellénalas con frijol, picadillo y lechuga.|@M", "Al comal se inflan solas si la masa está húmeda."),
    c("gorditas_tinga", "Gorditas de tinga de pollo", "masa:140 pechuga:110 jitomate:80 chipotle:6 cebolla:45 frijol:22 queso_fresco:12 aceite:3",
      "Haz la tinga: cebolla fileteada, jitomate licuado con chipotle y el pollo, 10 min.|Haz gorditas de masa y cuécelas en el comal.|Rellénalas con frijol, tinga y queso.|@M", "La masa sobrante se guarda 2 días envuelta en el refri."),
    c("gorditas_cerdo_verde", "Gorditas de cerdo en salsa verde", "masa:140 cerdo:120 tomate_verde:110 chile:7 cebolla:15 frijol:22 queso_fresco:10",
      "Cuece el cerdo y deshébralo.|Cuécelo 10 min en salsa verde licuada.|Haz gorditas de masa y cuécelas en el comal.|Rellénalas con frijol y carne.|@M", "Deja la salsa espesa para que la gordita no se ablande."),
    c("tlacoyos_pollo", "Tlacoyos de frijol con pollo y nopales", "masa:135 frijol:38 pechuga:95 nopales:90 queso_fresco:15 tomate_verde:60 chile:5 cebolla:15",
      "Rellena la masa de frijol, forma óvalos y cuécelos en el comal 5 min por lado.|Asa los nopales en tiras.|Pon encima pollo deshebrado, nopales, salsa verde y queso.|@M", "De los antojitos más completos de la ciudad: maíz, frijol y nopal, sin freír."),
    c("tlayuda_cerdo", "Tlayuda casera con cerdo asado y frijoles", "tortilla:90 frijol:38 cerdo:120 queso_oaxaca:28 col:60 aguacate:25 jitomate:50 guajillo:4 aceite:3",
      "Tuesta las tortillas en el comal hasta que queden firmes.|Marina el cerdo con guajillo licuado y ajo y ásalo 4 min por lado.|Unta frijol y pon queso, col, jitomate, aguacate y la carne.|@P", "Tostada en comal en lugar de asiento de puerco."),
    c("tortas_ahogadas", "Torta ahogada casera de cerdo", "bolillo:65 cerdo:125 frijol:25 jitomate:140 chile:4 cebolla:35 limon:10",
      "Cuece el cerdo con ajo, dóralo en su jugo y rebánalo.|Licúa jitomate cocido con ajo, orégano y clavo y hiérvelo 8 min.|Unta el bolillo de frijol, rellénalo y báñalo con la salsa.|Sirve con cebolla desflemada en limón.|@M", "El picante aparte, para que cada quien ponga el suyo."),
    c("torta_milanesa_pollo", "Torta de milanesa de pollo con frijoles", "bolillo:65 pechuga:115 huevo:12 pan_molido:15 frijol:22 aguacate:25 jitomate:50 lechuga:25 aceite:4",
      "Empaniza la pechuga y hornéala 15 min a 200 °C (10 en la freidora de aire).|Unta el bolillo de frijol y aguacate.|Arma con la milanesa, jitomate, lechuga y chiles.|@E", "Quita el migajón y tuesta el pan: menos harina y más crujiente."),
    c("torta_cochinita_frijol", "Torta de cochinita con cebolla morada", "bolillo:65 cerdo:130 naranja:60 cebolla:45 frijol:28 limon:10 aceite:2",
      "Cuece el cerdo con achiote, naranja y ajo 40 min en olla exprés y deshébralo.|Desflema la cebolla en limón con sal.|Unta el bolillo de frijol y rellénalo.|@M", "Calienta el pan en el comal con un poco del jugo de la carne."),
    c("burritos_res_papa", "Burritos de res con papa y frijoles", "tortilla_harina:78 res:100 papa:70 frijol:28 jitomate:50 cebolla:20 chile:5",
      _PIC + "Agrega cebolla, chile, papa cocida y jitomate, 8 min.|Calienta las tortillas de harina, úntalas de frijol y rellénalas.|Enróllalas y dóralas en el comal.|@M", "Se congelan bien envueltos: 2 minutos de microondas y listo."),
    c("burritos_pollo_chipotle", "Burritos de pollo al chipotle con arroz", "tortilla_harina:78 pechuga:120 arroz:22 frijol:22 jitomate:60 chipotle:6 cebolla:20 aceite:3",
      "Sofríe cebolla, agrega jitomate licuado con chipotle y el pollo deshebrado, 8 min.|Rellena las tortillas con arroz, frijol y pollo.|Enróllalas y dóralas en el comal.|@M", "El arroz absorbe la salsa y el burrito no gotea."),
    c("burritos_cerdo_colorado", "Burritos de cerdo en chile colorado", "tortilla_harina:78 cerdo:125 guajillo:9 jitomate:40 frijol:28 cebolla:20 aceite:3",
      "Cuece el cerdo en trocitos 40 min.|Remoja 4 chiles guajillo y lícualos con jitomate, ajo y comino; fríe la salsa.|Agrega la carne, 10 min.|Rellena las tortillas con frijol y carne.|@M", "Deja el guiso espeso: es el relleno norteño de siempre."),
    c("quesadillas_masa_tinga", "Quesadillas de masa de tinga y queso", "masa:140 pechuga:95 queso_oaxaca:35 jitomate:70 chipotle:5 cebolla:35 lechuga:30 aceite:3",
      "Haz la tinga: cebolla fileteada, jitomate licuado con chipotle y pollo, 10 min.|Forma las quesadillas de masa con queso y tinga.|Cuécelas en el comal 4 min por lado.|Sirve con lechuga y salsa.|@M", "En comal y con queso, para que nadie discuta."),
    c("quesadillas_masa_champinon", "Quesadillas de masa de champiñones y queso con frijoles", "masa:140 champinon:110 queso_oaxaca:55 cebolla:20 frijol:32 chile:4 aceite:3",
      "Saltea champiñones, cebolla y epazote hasta que se sequen.|Forma las quesadillas de masa con queso y champiñones.|Cuécelas en el comal 4 min por lado.|@F|@M", "Con huitlacoche o flor de calabaza en temporada quedan de lujo."),
    c("chalupas_pollo", "Chalupas de pollo con salsa verde y roja", "tortilla:90 pechuga:115 tomate_verde:70 jitomate:60 chile:8 cebolla:30 queso_fresco:18 frijol:20 aceite:5",
      "Haz las dos salsas: verde con tomate y chile, y roja con jitomate y chile.|Dora las tortillas en el comal con unas gotas de aceite.|Báñalas con las salsas y pon pollo deshebrado, cebolla y queso.|@F|@M", "Las poblanas llevan manteca; con gotas de aceite en el comal basta."),
    c("pambazo_ligero_pollo", "Pambazo casero de pollo con papa", "bolillo:65 pechuga:100 papa:80 guajillo:7 lechuga:35 queso_fresco:15 yogur_griego:20 aceite:4",
      "Licúa 3 chiles guajillo remojados con ajo.|Mezcla el pollo con papa cocida y doradita.|Pasa el pan por la salsa y dóralo en el comal.|Rellena y termina con lechuga, yogur y queso.|@M", "El de papa con chorizo se queda para la feria: este trae más proteína y menos grasa."),
]

# ── frijoles, lentejas, garbanzo y habas ─────────────────────────────────────
LEGUMINOSAS = [
    c("frijoles_charros_res", "Frijoles charros con carne y nopales", "frijol:60 res_magra:80 chorizo:12 nopales:80 jitomate:60 cebolla:20 chile:5 tortilla:45",
      "Fríe el chorizo y quita el exceso de grasa.|Dora la carne en trocitos con cebolla y chile.|Agrega jitomate y los frijoles con su caldo, 10 min.|Agrega los nopales cocidos y cilantro.", "Una cucharada de chorizo da el sabor: no hace falta tocino ni chicharrón."),
    c("frijoles_salchicha", "Frijoles puercos ligeros con salchicha y panela", "frijol:62 salchicha:60 panela:35 jitomate:60 cebolla:20 chile:5 tortilla:45 aceite:3",
      "Dora la salchicha en rodajas con cebolla y chile.|Agrega jitomate picado, 4 min.|Agrega los frijoles machacados con su caldo y deja espesar.|Termina con panela en cubos.", "Con sus 15 g de fibra por cada 100 g en seco, el frijol llena más que la carne."),
    c("frijoles_atun", "Frijoles con atún, jitomate y cebolla", "frijol:55 atun:90 jitomate:80 cebolla:30 chile:6 limon:8 aguacate:20 tortilla:45 aceite:3",
      "Sofríe cebolla, chile y jitomate 5 min.|Agrega los frijoles enteros con poco caldo.|Agrega el atún, 2 min.|Termina con limón y aguacate.", "Dos de despensa que juntos hacen comida completa."),
    c("frijoles_nopales_huevo", "Frijoles con nopales, huevo y queso", "frijol:60 nopales:110 huevo:100 queso_fresco:20 jitomate:60 cebolla:20 chile:5 tortilla:45 aceite:3",
      "Sofríe jitomate, cebolla y chile.|Agrega los frijoles con su caldo y los nopales cocidos, 8 min.|Rompe los huevos en el caldo y tapa 4 min.|Termina con queso.", "Caldosos y con epazote: caen más ligeros."),
    c("frijol_puerco_verdura", "Frijol con cerdo, calabacita y arroz", "frijol:50 cerdo:105 calabacita:90 jitomate:50 cebolla:25 arroz:28 limon:8 tortilla:30",
      "Cuece los frijoles con el cerdo en trozos, ajo y epazote (40 min en olla exprés).|Agrega la calabacita, 8 min.|Sirve con arroz, jitomate, cebolla, cilantro y limón.", "La carne se cuece en el frijol y todo el sabor se queda en la olla."),
    c("frijoles_pollo_chipotle", "Frijoles guisados con pollo y chipotle", "frijol:55 pechuga:95 jitomate:70 chipotle:6 cebolla:25 elote:40 tortilla:45 aceite:3",
      "Sofríe cebolla, agrega jitomate licuado con chipotle, 6 min.|Agrega frijoles, elote y pollo deshebrado, 8 min.|@T", "Sirve en plato hondo: es guisado y sopa a la vez."),
    c("lentejas_cerdo_verduras", "Lentejas con cerdo y verduras", "lentejas:62 cerdo:85 zanahoria:50 papa:60 jitomate:70 cebolla:20 tortilla:45 aceite:3",
      "Dora el cerdo en cubos.|Agrega cebolla, zanahoria y jitomate licuado, 5 min.|Agrega lentejas y 4 tazas de agua; cuece 30 min.|Agrega la papa los últimos 12 min.", "Cuece la carne junto con las lentejas: el caldo sale solo."),
    c("lentejas_pollo_nopales", "Lentejas con pollo y nopales", "lentejas:62 pechuga:85 nopales:90 jitomate:70 cebolla:20 zanahoria:40 tortilla:45 aceite:4",
      "Sofríe cebolla, zanahoria y jitomate.|Agrega lentejas y 4 tazas de agua; cuece 25 min.|Agrega los nopales cocidos y el pollo, 8 min.|Termina con cilantro.", "Un chorrito de limón al servir: absorbes mejor el hierro de la lenteja."),
    c("lentejas_panela_espinaca", "Lentejas guisadas con espinaca y panela", "lentejas:72 espinaca:80 panela:55 jitomate:80 cebolla:25 zanahoria:40 tortilla:45 aceite:4",
      "Sofríe cebolla, zanahoria y ajo.|Agrega jitomate licuado, lentejas y 4 tazas de agua; cuece 28 min.|Agrega la espinaca al final.|Sirve con panela en cubos.", "Sin carne y con más de 25 g de proteína."),
    c("lentejas_chorizo_arroz", "Lentejas con chorizo, huevo y arroz", "lentejas:58 chorizo:22 huevo:100 arroz:28 jitomate:70 zanahoria:40 cebolla:20",
      "Fríe el chorizo y quita el exceso de grasa.|Sofríe ahí cebolla, zanahoria y jitomate.|Agrega lentejas y 4 tazas de agua; cuece 28 min.|Sirve con arroz y huevo cocido.", "Enjuaga las lentejas y listo: no se remojan."),
    c("lentejas_atun", "Lentejas con atún, jitomate y limón", "lentejas:58 atun:90 jitomate:80 cebolla:25 zanahoria:45 limon:10 tortilla:45 aceite:5",
      "Cuece las lentejas 22 min, que queden enteras, y escúrrelas.|Sofríe cebolla, zanahoria y jitomate 5 min.|Mezcla con las lentejas y el atún.|Termina con limón y cilantro.", "Caliente es guisado y fría es ensalada."),
    c("lentejas_salsa_verde_cerdo", "Lentejas en salsa verde con cerdo", "lentejas:58 cerdo:95 tomate_verde:120 chile:7 cebolla:20 nopales:70 tortilla:45 aceite:3",
      "Cuece las lentejas 22 min.|Dora el cerdo en cubos 8 min.|Agrega salsa verde licuada y nopales cocidos, 8 min.|Agrega las lentejas y cocina 5 min más.", "La salsa verde cambia por completo a las lentejas de siempre."),
    c("garbanzo_pollo_chipotle", "Garbanzos con pollo al chipotle", "garbanzo:50 pechuga:105 jitomate:100 chipotle:6 cebolla:25 espinaca:50 tortilla:45 aceite:4",
      "Dora el pollo en cubos.|Agrega cebolla y jitomate licuado con chipotle, 6 min.|Agrega el garbanzo cocido y la espinaca, 8 min.", "Remoja el garbanzo desde la noche: se cuece en la mitad del tiempo."),
    c("garbanzo_cerdo_col", "Potaje de garbanzo con cerdo y col", "garbanzo:50 cerdo:100 col:100 zanahoria:50 papa:60 jitomate:50 cebolla:20 tortilla:30 aceite:3",
      "Cuece el garbanzo remojado con el cerdo en olla exprés 40 min.|Sofríe cebolla y jitomate y agrégalos.|Agrega papa, zanahoria y col, 15 min.", "Aplasta unos garbanzos para espesar el caldo sin harina."),
    c("garbanzo_soya", "Garbanzos con soya en salsa roja", "garbanzo:45 soya:28 jitomate:100 guajillo:6 cebolla:25 calabacita:90 tortilla:45 aceite:5",
      "Hidrata la soya, exprímela y dórala con cebolla.|Agrega jitomate licuado con 2 chiles guajillo remojados, 6 min.|Agrega garbanzo cocido y calabacita, 8 min.", "Todo vegetal y con proteína completa."),
    c("garbanzo_sardina", "Garbanzos con sardina, jitomate y pimiento", "garbanzo:48 sardina:110 jitomate:80 pimiento:50 cebolla:25 limon:8 tortilla:45",
      "Sofríe cebolla, pimiento y jitomate 6 min.|Agrega el garbanzo cocido, 5 min.|Agrega la sardina con su salsa y calienta sin romperla.|Termina con limón y perejil.", "Calcio y omega 3 de lata, por menos de lo que cuesta un taco."),
    c("habas_pollo", "Habas guisadas con pollo y nopales", "habas:58 pechuga:85 nopales:80 jitomate:70 cebolla:20 tortilla:45 aceite:4",
      "Cuece las habas 45 min hasta que estén suaves.|Sofríe jitomate, cebolla y ajo y agrégalos.|Agrega nopales cocidos y pollo deshebrado, 8 min.|Termina con cilantro y hierbabuena.", "La hierbabuena les quita lo pesado."),
    c("habas_queso_huevo", "Habas en caldillo con huevo y queso", "habas:62 huevo:100 queso_fresco:20 jitomate:80 pasilla:3 cebolla:20 tortilla:45 aceite:4",
      "Cuece las habas 45 min.|Sofríe jitomate licuado con ajo y cebolla y agrégalo.|Rompe los huevos en el caldillo y tapa 4 min.|Termina con queso y chile pasilla tostado.", "Las habas son la leguminosa con más proteína después de la soya."),
    c("soya_chipotle_papa", "Soya al chipotle con papas y arroz", "soya:45 papa:90 jitomate:105 chipotle:7 cebolla:25 arroz:32 tortilla:30 aceite:5",
      "Hidrata la soya con sal y ajo y exprímela.|Dórala con la papa en cubitos 6 min.|Agrega jitomate licuado con chipotle y tapa 12 min.|@A", "Con chipotle y papa es el guiso de soya que más gusta."),
    c("soya_calabacita_elote", "Soya con calabacitas y elote", "soya:45 calabacita:130 elote:50 jitomate:80 cebolla:25 chile:5 tortilla:60 aceite:5",
      "Hidrata la soya y exprímela.|Dórala con cebolla 4 min.|Agrega jitomate, elote y calabacita, tapa 8 min.|Termina con epazote.", "Pocas calorías y mucha proteína: rinde un plato grande."),
    c("soya_mole", "Soya en mole con arroz", "soya:45 mole:26 jitomate:30 arroz:42 ejotes:60 tortilla:30 aceite:2",
      "Hidrata la soya, exprímela y dórala.|Disuelve el mole en 1 taza de agua con jitomate licuado, 8 min.|Agrega la soya y ejotes cocidos, 6 min.|@A", "La soya absorbe el mole mejor que el pollo."),
    c("albondigas_lentejas", "Albóndigas de lenteja y avena en chipotle", "lentejas:62 avena:20 huevo:50 claras:30 jitomate:120 chipotle:6 cebolla:25 queso_fresco:20 arroz:30 aceite:5",
      "Cuece las lentejas, escúrrelas y machácalas.|Mézclalas con avena, huevo, claras, ajo y cebolla y forma bolitas.|Dóralas 6 min.|Agrega jitomate licuado con chipotle, 6 min, y sirve con queso.|@A", "Refrigera la mezcla 20 min: las bolitas no se rompen en la salsa."),
]

# ── ensaladas de plato completo ──────────────────────────────────────────────
ENSALADAS = [
    c("ensalada_pollo_apio_manzana", "Ensalada de pollo con manzana, jícama y nuez", "pechuga:140 manzana:80 jicama:90 yogur_griego:50 mayonesa:6 nuez:8 lechuga:50 limon:8 pan_integral:60",
      "Cuece la pechuga 20 min y pícala.|Pica manzana y jícama y báñalas con limón.|Mezcla con yogur, mayonesa y nuez.|Sirve sobre lechuga con pan tostado.", "Con yogur griego en lugar de casi toda la mayonesa."),
    c("ensalada_rusa_pollo", "Ensalada de pollo con papa, zanahoria y chícharos", "pechuga:135 papa:150 zanahoria:60 chicharo:40 yogur_griego:45 mayonesa:7 limon:6 tostada:24",
      "Cuece la pechuga y deshébrala.|Cuece papa y zanahoria en cubitos 10 min.|Mezcla con chícharos, yogur, mayonesa, limón y sal.|Sirve con tostadas.", "La de las fiestas en versión de diario: aguanta 2 días en el refri."),
    c("ensalada_atun_papa_ejote", "Ensalada de atún con papa, ejote y huevo", "atun:100 papa:150 ejotes:90 huevo:50 jitomate:60 cebolla:15 limon:12 aceite:7",
      "Cuece papa y ejotes 10 min y los huevos 10 min.|Mezcla con atún, jitomate y cebolla.|Aliña con limón, aceite, mostaza y sal.", "Con papa fría: su almidón alimenta mejor a tu intestino."),
    c("ensalada_nopales_pollo_panela", "Ensalada de nopales con pollo, panela y frijoles", "nopales:160 pechuga:115 panela:35 frijol:32 jitomate:80 cebolla:20 aguacate:25 limon:10 tostada:24",
      "Cuece los nopales en cubitos 8 min y enjuágalos.|Mezcla con jitomate, cebolla, cilantro y limón.|Agrega pollo, frijoles enteros y panela.|Sirve con tostadas y aguacate.", "Un puñado de cilantro y orégano reemplaza la mitad de la sal."),
    c("ensalada_col_pollo_cacahuate", "Ensalada crujiente de col con pollo y cacahuate", "col:140 zanahoria:60 pechuga:140 cacahuate:14 limon:15 pepino:70 arroz:42 aceite:4",
      "Rebana la col muy delgada y ralla la zanahoria.|Agrega pepino y pollo deshebrado.|Aliña con limón, aceite, ajo y chile.|Pon el cacahuate picado encima.|@A", "La col aguanta aliñada hasta el día siguiente sin hacerse agua."),
    c("salpicon_pollo", "Salpicón de pollo con tostadas", "pechuga:145 lechuga:80 jitomate:80 cebolla:25 aguacate:35 limon:15 papa:80 tostada:30 aceite:3",
      "Cuece la pechuga y deshébrala.|Mézclala con papa cocida en cubos, jitomate, cebolla y lechuga.|Aliña con limón, vinagre, aceite y orégano.|Sirve con aguacate y tostadas.", "El vinagre con orégano es el aliño de siempre: sin azúcar ni aderezos."),
    c("salpicon_atun", "Salpicón de atún con nopales y tostadas", "atun:100 nopales:110 jitomate:80 cebolla:25 aguacate:35 limon:12 tostada:36 aceite:2",
      "Cuece los nopales en tiras y enjuágalos.|Mézclalos con atún, jitomate, cebolla y cilantro.|Aliña con limón y orégano.|Sirve con aguacate y tostadas.", "Listo en 15 minutos y sin prender mucho la estufa."),
    c("ensalada_lentejas_panela", "Ensalada de lentejas con panela, pepino y huevo", "lentejas:62 panela:45 huevo:50 pepino:90 jitomate:80 cebolla:20 limon:12 aceite:6",
      "Cuece las lentejas 20 min, que queden enteras, y enfríalas.|Mezcla con pepino, jitomate, cebolla y panela.|Aliña con limón, aceite y orégano.|Sirve con huevo cocido.", "Escúrrelas bien calientes y aliña de inmediato: toman más sabor."),
    c("ensalada_frijol_elote_pollo", "Ensalada de frijol, elote y pollo", "frijol:42 elote:60 pechuga:115 jitomate:80 pimiento:40 cebolla:20 aguacate:30 limon:15 aceite:3",
      "Escurre los frijoles cocidos.|Mézclalos con elote, pollo, jitomate, pimiento y cebolla.|Aliña con limón, comino y aceite.|Termina con aguacate.", "Fría, para llevar y sin recalentar."),
    c("ensalada_pasta_pollo_verduras", "Ensalada de pasta con pollo y verduras", "pasta:58 pechuga:125 brocoli:80 zanahoria:50 jitomate:60 panela:25 limon:12 aceite:7",
      "Cuece la pasta con el brócoli los últimos 3 min y enfría.|Mezcla con pollo, zanahoria, jitomate y panela.|Aliña con limón, aceite, ajo y orégano.", "Enjuaga la pasta con agua fría: así no se pega."),
    c("ceviche_pescado_jicama", "Ceviche de pescado con pepino y jícama", "tilapia:170 limon:60 pepino:90 jicama:80 jitomate:80 cebolla:25 aguacate:35 tostada:36",
      "Pica el pescado muy fresco y cúbrelo de limón 2 h en el refri (o cuécelo 2 min en agua hirviendo).|Escúrrelo y mézclalo con pepino, jícama, jitomate, cebolla, chile y cilantro.|Sirve con aguacate y tostadas.", "El limón no mata bacterias como el calor: si dudas del pescado, dale 2 minutos de hervor.", ""),
]

VARIANTES: list[Variante] = [*_guisos(), *OLLA, *TORTITAS, *SARTEN, *CALDOS, *_asados(), *_empanizados(), *HORNO, *PASTAS,
                             *ARROCES, *ANTOJITOS, *LEGUMINOSAS, *ENSALADAS]
