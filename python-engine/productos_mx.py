"""Productos REALES para la lista del super: que se compra, en que tienda y a cuanto.

Cada alimento del menu (alimentos_mx.py) tiene sus presentaciones de verdad:
"Frijol Negro Chedraui 900 g", "Huevo blanco Aurrera 30 pzas", "Pechuga sin
hueso (charola, por kg)"... La lista redondea a paquetes enteros, elige la
opcion mas barata de las tiendas que usas y dice que te sobra (lo de despensa
rinde para otras semanas; lo fresco no).

De donde salen los precios:
  - Mercado, Walmart / Bodega Aurrera, Neto y tortillerias: lo que Profeco vio
    en tiendas de la CDMX del 17 al 23 de diciembre de 2026 (Quien es Quien en
    los Precios; mediana de las tiendas de cada cadena).
  - Lo de mercado que Profeco no revisa: ESTIMADO = mayoreo de la Central de
    Abasto (SNIIM, 28-dic-2026) x 1.9, que es lo que de verdad sube en el puesto
    (mediana de 36 productos que aparecen en las dos fuentes).
  - Chedraui: catalogo publico de chedraui.com.mx. Walmart y Sam's: paginas de
    walmart.com.mx, bodegaaurrera.com.mx y sams.com.mx (lo que dice "listado" o
    "nov-2026").
  - Tiendas 3B: no publica precios en linea; los que hay son del folleto
    (agosto 2026). El resto aparece como "precio en tienda" para que sepas que
    marca buscar.
Los precios cambian por ciudad y por semana: son para planear.

`g` es el contenido del paquete TAL COMO SE COMPRA y `rinde` la parte que se
come (sin hueso, cascara o liquido): las recetas cuentan lo que se come.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

TIENDAS: dict[str, str] = {
    "mercado": "Mercado o tianguis",
    "tortilleria": "Tortillería",
    "3b": "Tiendas 3B o Neto",
    "walmart": "Walmart o Bodega Aurrera",
    "chedraui": "Chedraui",
    "sams": "Sam's Club",
}
ORDEN_TIENDAS = list(TIENDAS)

CH = "chedraui.com.mx, 2-nov-2026"
WM = "walmart.com.mx, 2-nov-2026"
SM = "sams.com.mx, 2-nov-2026"
CH_DIC = "chedraui.com.mx, 28-dic-2026"
WM_LISTA = "walmart.com.mx y bodegaaurrera.com.mx (listado), dic-2026"
PRO = "Profeco: mediana en tiendas de la CDMX, 17 al 23-dic-2026"
PRO_MER = "Profeco: mercados públicos de la CDMX, 17 al 23-dic-2026"
PRO_NETO = "Profeco: Neto en la CDMX, 17 al 23-dic-2026"
B3 = "folleto de Tiendas 3B, ago-2026"
B3_SIN = "3B no publica precios en línea"
MER = "estimado: Central de Abasto CDMX (SNIIM, 28-dic-2026) × 1.9"
TOR = "Profeco: mediana de 59 tortillerías de la CDMX, 17 al 23-dic-2026"
MARGEN_MERCADO = 1.9


@dataclass(frozen=True)
class Producto:
    tienda: str
    nombre: str
    g: float                 # contenido como se compra (g o ml); a granel, 1000 (el precio es por kg)
    precio: float | None     # MXN del paquete (a granel: por kg); None = sin precio en linea
    granel: bool = False     # se pide lo que necesitas, en pasos de `paso` g
    paso: float = 250.0
    rinde: float = 1.0       # parte que se come
    fuente: str = ""


def _pq(tienda: str, nombre: str, g: float, precio: float | None, rinde: float = 1.0,
        fuente: str | None = None) -> Producto:
    """Un paquete (bolsa, lata, caja, pieza...)."""
    fuentes = {"chedraui": CH, "walmart": PRO, "sams": SM, "3b": B3 if precio else B3_SIN, "mercado": PRO_MER}
    return Producto(tienda, nombre, g, precio, False, 0.0, rinde, fuente or fuentes.get(tienda, ""))


def _kg(tienda: str, nombre: str, precio_kg: float, paso: float = 250, rinde: float = 1.0,
        fuente: str | None = None) -> Producto:
    """A granel o por kilo (carniceria del super, frutas y verduras)."""
    fuentes = {"chedraui": CH, "walmart": PRO, "sams": SM, "3b": B3, "mercado": PRO_MER}
    return Producto(tienda, nombre, 1000, precio_kg, True, paso, rinde, fuente or fuentes.get(tienda, ""))


def _mer(nombre: str, mayoreo_kg: float, paso: float = 250, rinde: float = 1.0) -> Producto:
    """Mercado, cuando Profeco no lo revisa: mayoreo de la Central de Abasto + el margen del puesto."""
    return Producto("mercado", nombre, 1000, round(mayoreo_kg * MARGEN_MERCADO, 1), True, paso, rinde, MER)


def _pza_mer(nombre: str, g_pieza: float, mayoreo_pieza: float, rinde: float = 1.0) -> Producto:
    """Lo mismo, por pieza (nopal, pina)."""
    return Producto("mercado", nombre, g_pieza, round(mayoreo_pieza * MARGEN_MERCADO, 1), False, 0.0, rinde, MER)


PRODUCTOS: dict[str, list[Producto]] = {
    # ── leguminosas ──
    "frijol": [
        _pq("sams", "Frijol negro Member's Mark 3 kg", 3000, 74.67),
        _pq("chedraui", "Frijol negro Chedraui 2.2 kg", 2200, 46.5),
        _pq("walmart", "Frijol negro Querétaro Aurrera 900 g", 900, 22.5),
        _pq("walmart", "Frijol negro Great Value 900 g", 900, 24.0),
        _kg("mercado", "Frijol negro (a granel)", 25.0, 250),
        _pq("chedraui", "Frijol negro Chedraui 900 g", 900, 23.0),
        _pq("3b", "Frijol negro Santini 900 g", 900, None),
    ],
    "lentejas": [
        _pq("walmart", "Lentejas Schettino 500 g", 500, 15.5),
        _pq("walmart", "Lentejas La Merced 500 g", 500, 17.0),
        _kg("mercado", "Lentejas (a granel)", 40.0, 250),
    ],
    "garbanzo": [
        _pq("walmart", "Garbanzo Great Value 500 g", 500, 20.0, fuente=WM),
        _pq("walmart", "Garbanzo Verde Valle 500 g", 500, 39.0),
        _mer("Garbanzo (a granel)", 31.5, 250),
        _pq("chedraui", "Garbanzo Schettino 500 g", 500, 21.0),
    ],
    "habas": [
        _kg("mercado", "Haba seca (a granel)", 80.0, 250),
        _pq("walmart", "Haba Great Value 500 g", 500, 65.0, fuente=WM),
        _pq("walmart", "Haba La Merced 500 g", 500, 69.0),
        _pq("chedraui", "Haba Verde Valle 500 g", 500, 79.0),
    ],
    "soya": [
        _mer("Soya texturizada (a granel, en la semillería)", 28.0, 100),
        _pq("chedraui", "Soya texturizada Ufasoy 330 g", 330, 19.9),
    ],
    "tofu": [_pq("chedraui", "Tofu firme Mori-Nu 307 g", 307, 60.0)],
    # ── origen animal ──
    "huevo": [
        _kg("mercado", "Huevo blanco a granel (por kg, ≈ 16 piezas)", 38.0, 500, 0.81),
        _pq("walmart", "Huevo blanco San Juan 30 pzas", 1500, 76.0),
        _pq("walmart", "Huevo blanco El Calvario 30 pzas", 1500, 78.0),
        _pq("walmart", "Huevo blanco El Calvario 18 pzas", 900, 45.0),
        _pq("walmart", "Huevo blanco Aurrera 12 pzas", 600, 30.5),
        _pq("chedraui", "Huevo blanco El Calvario 30 pzas", 1500, 65.0),
        _pq("chedraui", "Huevo blanco Bachoco 18 pzas", 900, 41.0),
        _pq("sams", "Huevo blanco San Juan 90 pzas", 4500, 194.37),
        _pq("3b", "Huevo blanco Docenera Cresta Roja 12 pzas", 600, None),
    ],
    "claras": [        # para 2 o 3 claras se apartan de huevos frescos: el envase abierto dura 3 dias (USDA)
        _kg("mercado", "Huevo, para apartar las claras (≈ 16 por kg)", 38.0, 62.5, 0.53),
        _kg("walmart", "Huevo, para apartar las claras (≈ 16 por kg)", 40.5, 62.5, 0.53),
        _pq("walmart", "Claras de huevo San Juan 1 kg", 1000, 47.0, fuente="walmart.com.mx (listado), nov-2026"),
        _pq("sams", "Claras de huevo San Juan 6 × 500 g", 3000, 140.15),
    ],
    "pollo": [
        _kg("walmart", "Pierna con muslo de pollo, corte americano (por kg)", 34.0, 400, 0.7),
        _kg("mercado", "Pierna o muslo de pollo (por kg)", 60.0, 100, 0.7),
        _kg("chedraui", "Pierna y muslo de pollo Crío (por kg)", 32.0, 400, 0.7),
        _pq("sams", "Pierna de pollo (paquete ~2 kg)", 2000, 155.27, 0.7),
        _kg("chedraui", "Pierna y muslo sin piel (por kg)", 112.0, 250, 0.8),
    ],
    "pechuga": [
        _kg("walmart", "Pechuga de pollo con hueso, corte americano (por kg)", 92.0, 400, 0.78),
        _kg("mercado", "Pechuga de pollo con hueso (por kg)", 125.0, 100, 0.78),
        _kg("walmart", "Pechuga de pollo sin hueso (por kg)", 172.0, 250),
        _kg("chedraui", "Pechuga de pollo sin hueso congelada (por kg)", 120.0, 500),
        _pq("sams", "Pechuga de pollo sin hueso (paquete ~2.1 kg)", 2100, 348.62),
        _pq("sams", "Pechuga de pollo Just Bare sin hueso 1.5 kg", 1500, 244.49),
    ],
    "pollo_rostizado": [
        _pq("walmart", "Pollo rostizado (1 pieza, ≈ 650 g de carne)", 1100, 138.0, 0.6),
        _pq("chedraui", "Pollo rostizado (1 pieza, ≈ 650 g de carne)", 1100, 99.9, 0.6),
        _pq("sams", "Pollo rostizado Member's Mark (1 pieza, ≈ 780 g de carne)", 1300, 120.7, 0.6),
    ],
    "res": [
        _kg("walmart", "Pulpa de res molida (por kg)", 112.0, 250),
        _kg("mercado", "Pulpa de res molida (por kg)", 150.0, 100),
        _kg("chedraui", "Carne molida de res (por kg)", 136.0, 250),
        _pq("chedraui", "Carne molida SuKarne 80/20 400 g", 400, 76.0),
        _pq("sams", "Carne molida de res 90/10 (paquete ~1.75 kg)", 1750, 325.30),
    ],
    "res_magra": [
        _kg("chedraui", "Bistec de res del 7 (por kg)", 159.0, 250),
        _kg("walmart", "Milanesa o bistec de pulpa blanca de res (por kg)", 226.0, 250),
        _kg("walmart", "Bistec de res corte delgado (por kg)", 255.0, 250),
        _kg("mercado", "Bistec de res (por kg)", 258.0, 100),
        _pq("sams", "Bistec de res Member's Mark (paquete ~1.15 kg)", 1150, 396.31),
    ],
    "cerdo": [
        _kg("walmart", "Pierna de cerdo sin hueso (por kg)", 79.0, 250),
        _kg("walmart", "Lomo de cerdo sin hueso (por kg)", 99.0, 250),
        _kg("walmart", "Chuleta de cerdo (por kg)", 99.0, 250, 0.85),
        _kg("mercado", "Pierna de cerdo sin hueso (por kg)", 120.0, 100),
        _kg("chedraui", "Pulpa de cerdo (por kg)", 108.0, 250),
        _pq("sams", "Carne molida de cerdo (paquete ~1.75 kg)", 1750, 182.08),
    ],
    "atun": [
        _pq("walmart", "Atún en agua Great Value 140 g", 140, 20.3, 0.71),
        _pq("walmart", "Atún en agua Tuny 140 g", 140, 22.0, 0.71),
        _pq("chedraui", "Atún en agua Ancla Jumbo 295 g", 295, 28.0, 0.7),
        _pq("sams", "Atún en agua Tuny 8 latas de 140 g", 1120, 148.34, 0.71),
        _pq("chedraui", "Atún en agua Tuny 130 g", 130, 23.0, 0.71),
        _pq("sams", "Atún en agua Dolores 8 latas de 140 g", 1120, 158.56, 0.71),
        _pq("3b", "Atún en agua Tunrico 140 g", 140, None, 0.71),
    ],
    "sardina": [
        _pq("walmart", "Sardina en tomate Aurrera 425 g", 425, 20.0),
        _pq("walmart", "Sardina en tomate Guaymex 425 g", 425, 48.0),
        _pq("chedraui", "Sardinas Guaymex en tomate 425 g", 425, 48.0),
        _pq("sams", "Sardinas Guaymex en tomate 6 latas de 425 g", 2550, 251.65),
        _pq("3b", "Sardinas en tomate Nautilus", 425, None),
    ],
    "tilapia": [
        _kg("walmart", "Filete de tilapia (por kg)", 98.0, 250),
        _kg("chedraui", "Filete de tilapia (por kg)", 103.0, 250),
        _pq("chedraui", "Filete de tilapia Neptuno 500 g", 500, 107.0),
    ],
    "camaron": [
        _kg("chedraui", "Camarón coctel (pulpa, por kg)", 199.0, 250),
        _kg("chedraui", "Camarón pacotilla Selecto (por kg)", 339.15, 250),
    ],
    "jamon": [
        _pq("3b", "Jamón de pierna Sparta 200 g", 200, 30.0),
        _kg("mercado", "Jamón de pavo (a granel)", 145.0, 100),
        _kg("walmart", "Jamón de pavo Chimex (salchichonería, por kg)", 156.0, 100),
        _pq("chedraui", "Jamón de pavo Sabori Virginia 400 g", 400, 62.5),
        _pq("chedraui", "Jamón de pavo FUD Virginia 450 g", 450, 75.0),
        _pq("sams", "Pechuga de pavo FUD Virginia 1 kg", 1000, 252.68),
    ],
    "leche": [
        _pq("walmart", "Leche Great Value entera 1 L", 1000, 21.0),
        _pq("walmart", "Leche Lala entera 1 L", 1000, 30.0),
        _pq("sams", "Leche entera Member's Mark 3.78 L", 3780, 89.0),
        _pq("chedraui", "Leche Lala entera UHT 1 L", 1000, 30.0),
        _pq("sams", "Leche entera Member's Mark 12 × 1 L", 12000, 298.71),
        _pq("3b", "Leche entera UHT Vaca Blanca 1 L", 1000, None),
    ],
    "leche_light": [
        _pq("walmart", "Leche Great Value descremada light 1 L", 1000, 24.0, fuente=WM),
        _pq("walmart", "Leche Santa Clara light 1 L", 1000, 33.0),
        _pq("chedraui", "Leche Santa Clara light 1 L", 1000, 33.0),
    ],
    "yogur": [
        _pq("walmart", "Yoghurt Yoplait natural 1 kg", 1000, 49.0),
        _pq("walmart", "Yoghurt Alpura natural sin azúcar 900 g", 900, 49.0),
        _pq("chedraui", "Yoghurt Yoplait batido natural 1 kg", 1000, 47.0),
        _pq("sams", "Yogurt Yoplait batido natural + fresa 2 × 1 kg", 2000, 102.3),
        _pq("3b", "Yogurt Vaca Blanca 1 kg", 1000, None),
    ],
    "yogur_griego": [
        _pq("walmart", "Yogurt griego Yoplait natural bajo en grasa 1 kg", 1000, 97.5),
        _pq("walmart", "Yogurt griego Oikos natural sin azúcar 900 g", 900, 104.0),
        _pq("walmart", "Yogurt griego Yoplait natural (vaso de 145 g)", 145, 16.5),
        _pq("sams", "Yogurt griego Yoplait natural 2 × 1 kg", 2000, 168.8),
        _pq("chedraui", "Yogurt griego Danone natural sin azúcar 900 g", 900, 83.5),
        _pq("chedraui", "Yogurt griego Lala natural sin azúcar 900 g", 900, 87.5),
        _pq("sams", "Yogurt griego Oikos Selecto natural 2 × 900 g", 1800, 186.18),
    ],
    "queso_fresco": [
        _kg("mercado", "Queso fresco o canasto (a granel, por kg)", 165.0, 100),
        _pq("chedraui", "Queso fresco Zwan 360 g", 360, 60.5),
        _kg("chedraui", "Queso fresco rallado El Ciervo (por kg)", 142.0, 250),
    ],
    "panela": [
        _kg("mercado", "Queso panela (a granel, por kg)", 165.0, 100),
        _pq("walmart", "Queso panela Lala 400 g", 400, 76.5),
        _pq("walmart", "Queso panela FUD 400 g", 400, 77.5),
        _pq("chedraui", "Queso panela Lala 400 g", 400, 60.8),
        _pq("chedraui", "Queso panela Lala 1 kg", 1000, 192.0),
        _pq("3b", "Queso panela Vaca Blanca", 400, None),
    ],
    "queso_oaxaca": [
        _kg("mercado", "Queso Oaxaca o quesillo (a granel, por kg)", 150.0, 100),
        _pq("3b", "Queso Oaxaca Vaca Blanca 400 g", 400, 69.0),
        _pq("walmart", "Queso Oaxaca La Villita 400 g", 400, 77.0),
        _pq("sams", "Queso Oaxaca Canbe 1 kg", 1000, 131.96),
        _pq("chedraui", "Queso Oaxaca La Villita 400 g", 400, 75.0),
    ],
    "requeson": [
        _pq("walmart", "Requesón Bionda 500 g", 500, 94.0, fuente=WM_LISTA),
        _pq("chedraui", "Requesón Santa Inés 400 g", 400, 75.5),
        _pq("chedraui", "Requesón Bionda 500 g", 500, 91.0),
    ],
    "cottage": [
        _pq("walmart", "Queso cottage Lala 350 g", 350, 57.0, fuente=WM_LISTA),
        _pq("chedraui", "Queso cottage Lala 350 g", 350, 55.2),
        _pq("chedraui", "Queso cottage Santa Clara 500 g", 500, 77.5),
    ],
    "salchicha": [
        _kg("mercado", "Salchicha de pavo (a granel, por kg)", 60.0, 250),
        _pq("walmart", "Salchicha de pavo Kir 500 g", 500, 35.5),
        _pq("walmart", "Salchicha de pavo FUD 500 g", 500, 50.0),
        _pq("chedraui", "Salchicha de pavo Zwan 500 g", 500, 36.8),
        _pq("3b", "Salchicha de pavo San Francisco", 500, None),
    ],
    "chorizo": [
        _kg("walmart", "Longaniza (salchichonería, por kg)", 105.0, 100),
        _kg("mercado", "Longaniza (por kg)", 120.0, 100),
        _kg("chedraui", "Longaniza de cerdo (por kg)", 104.0, 100, fuente=CH_DIC),
        _pq("chedraui", "Chorizo Chata Ranchero 215 g", 215, 28.0, fuente=CH_DIC),
    ],
    "crema": [
        _pq("walmart", "Crema Lala 196 g", 196, 23.0),
        _pq("walmart", "Crema Alpura 426 ml", 426, 37.0),
        _pq("3b", "Crema Alpura 426 ml (en Neto)", 426, 34.5, fuente=PRO_NETO),
        _pq("chedraui", "Media crema Alpura 250 ml", 250, 16.0),
        _pq("chedraui", "Media crema Selecto 250 ml", 250, 17.0),
    ],
    "proteina_polvo": [],          # sin dato confiable: se usa el estimado de alimentos_mx
    # ── cereales y tuberculos ──
    "tortilla": [
        _kg("tortilleria", "Tortillas de maíz (por kg)", 22.0, 250, fuente=TOR),
        _kg("walmart", "Tortilla de maíz de la tortillería de Walmart / Aurrera (por kg)", 13.5, 250),
        _kg("chedraui", "Tortilla de maíz de la tortillería de Chedraui (por kg)", 13.4, 500),
    ],
    "masa": [
        _pq("walmart", "Harina de maíz Maseca 1 kg (≈ 2.2 kg de masa)", 2200, 22.0),
        _pq("3b", "Harina de maíz Minsa 1 kg (en Neto, ≈ 2.2 kg de masa)", 2200, 19.0, fuente=PRO_NETO),
        _pq("chedraui", "Harina de maíz Maseca 1 kg (≈ 2.2 kg de masa)", 2200, 22.0, fuente=CH_DIC),
    ],
    "tortilla_harina": [
        _pq("3b", "Tortillas de harina Tiara 552 g", 552, 24.0),
        _pq("walmart", "Tortillas de harina Tía Rosa 15 pzas (382 g)", 382, 24.0),
        _pq("chedraui", "Tortillas de harina Tía Rosa 30 pzas (765 g)", 765, 55.0),
        _kg("chedraui", "Tortilla de harina de la tortillería (por kg)", 29.0, 500),
    ],
    "arroz": [
        _pq("walmart", "Arroz Aurrera extra 900 g", 900, 15.0),
        _pq("walmart", "Arroz Great Value súper extra 900 g", 900, 20.0),
        _kg("mercado", "Arroz grande entero (a granel)", 20.0, 250),
        _pq("sams", "Arroz Member's Mark grano largo 3 kg", 3000, 54.22),
        _pq("chedraui", "Arroz Schettino extra 900 g", 900, 23.0),
        _pq("3b", "Arroz súper extra Camposanto", 900, None),
    ],
    "arroz_integral": [
        _pq("walmart", "Arroz integral SOS 1 kg", 1000, 33.0),
        _pq("walmart", "Arroz integral La Merced 750 g", 750, 27.0),
        _pq("chedraui", "Arroz integral La Merced 750 g", 750, 26.5),
    ],
    "avena": [
        _pq("walmart", "Avena Granvita 400 g", 400, 16.0),
        _pq("chedraui", "Avena en hojuela Chedraui 1 kg", 1000, 25.0),
        _pq("3b", "Avena natural Quick Total", 400, None),
    ],
    "pasta": [
        _pq("walmart", "Pasta para sopa Aurrera 200 g (fideo, codo…)", 200, 6.5),
        _pq("walmart", "Pasta Italpasta 200 g", 200, 8.0),
        _pq("walmart", "Spaghetti Barilla 200 g", 200, 11.0),
        _pq("3b", "Spaghetti La Moderna 200 g (en Neto)", 200, 10.0, fuente=PRO_NETO),
        _pq("chedraui", "Pasta para sopa La Moderna 220 g (fideo, codo…)", 220, 12.5),
        _pq("sams", "Fideo Member's Mark 3 kg", 3000, 51.15),
    ],
    "pasta_integral": [
        _pq("chedraui", "Spaghetti La Moderna integral 200 g", 200, 12.0),
        _pq("chedraui", "Espagueti integral Nutrioli 200 g", 200, 15.0),
    ],
    "papa": [
        _kg("mercado", "Papa blanca (a granel)", 40.0, 150, 0.85),
        _kg("walmart", "Papa blanca en malla (por kg)", 38.5, 1000, 0.85),
        _kg("chedraui", "Papa blanca (por kg)", 48.9, 500, 0.85),
    ],
    "camote": [
        _mer("Camote (a granel)", 16.0, 200, 0.8),
        _kg("chedraui", "Camote amarillo (por kg)", 44.5, 500, 0.8),
    ],
    "elote": [
        _pq("mercado", "Elote (pieza, ≈ 150 g de granos)", 270, 10.0, 0.56),
        _pq("walmart", "Elote (pieza, ≈ 150 g de granos)", 270, 14.3, 0.56),
        _pq("walmart", "Granos de elote Herdez 400 g (lata)", 400, 17.5, 0.62),
        _pq("chedraui", "Elote (pieza, ≈ 150 g de granos)", 270, 12.5, 0.56),
    ],
    "pan_integral": [
        _pq("walmart", "Pan Bimbo integral 620 g", 620, 59.0),
        _pq("walmart", "Pan Bimbo integral 350 g", 350, 38.0),
        _pq("chedraui", "Pan de caja integral Selecto 680 g", 680, 48.0),
        _pq("3b", "Pan integral Molino Blanco", 600, None),
    ],
    "bolillo": [
        _pq("walmart", "Bolillo (pieza)", 65, 2.0),
        _pq("mercado", "Bolillo de la panadería (pieza)", 65, 3.0, fuente="Profeco: panaderías de la CDMX, 17 al 23-dic-2026"),
        _pq("chedraui", "Bolillo (pieza)", 65, 2.6),
    ],
    "tostada": [
        _pq("walmart", "Tostadas Milpa Real 324 g", 324, 43.0),
        _pq("walmart", "Tostadas horneadas Sanissimo 240 g", 240, 45.0),
        _pq("chedraui", "Tostadas horneadas Del Barrio 500 g", 500, 49.0),
        _pq("3b", "Tostadas de maíz horneadas Trita", 300, None),
    ],
    "galletas_saladas": [
        _pq("walmart", "Galletas Saladitas Gamesa 504 g", 504, 70.0),
        _pq("walmart", "Galletas Saladitas Gamesa 186 g", 186, 29.0),
        _pq("chedraui", "Galletas Saladitas Gamesa 20 paquetitos (≈ 340 g)", 340, 41.0),
        _pq("3b", "Galletas cracker Milena", 200, None),
    ],
    "galletas_maria": [
        _pq("walmart", "Galletas Marías Gamesa 144 g", 144, 18.0),
        _pq("walmart", "Galletas Marías Gamesa 720 g", 720, 77.5),
        _pq("chedraui", "Galletas Marías Chedraui 850 g", 850, 55.0),
    ],
    "palomitas": [
        _pq("walmart", "Maíz palomero Schettino 500 g", 500, 15.0),
        _pq("sams", "Maíz palomero Schettino 5 × 500 g", 2500, 57.29),
    ],
    "granola": [
        _pq("walmart", "Granola Granvita 400 g", 400, 53.0, fuente=WM_LISTA),
        _pq("chedraui", "Granola Tita Nene tradicional 425 g", 425, 36.5),
        _pq("3b", "Granola Quick Avena Total", 400, None),
    ],
    "cereal": [
        _pq("walmart", "Corn Flakes Kellogg's 385 g", 385, 58.0),
        _pq("chedraui", "Corn Flakes Nestlé bolsa 630 g", 630, 57.0),
        _pq("3b", "Cereal corn flakes EarthFlakes", 500, None),
    ],
    "pan_molido": [
        _pq("walmart", "Pan molido Great Value 210 g", 210, 19.0, fuente=WM_LISTA),
        _pq("chedraui", "Pan molido Bimbo 400 g", 400, 46.0),
        _kg("chedraui", "Pan molido de la panadería (por kg)", 54.9, 250),
    ],
    "amaranto": [
        _kg("mercado", "Amaranto (a granel)", 70.0, 50),
        _pq("walmart", "Amaranto Don Luis 250 g", 250, 29.0),
        _pq("chedraui", "Amaranto Olype 400 g", 400, 71.0),
    ],
    # ── verduras y frutas ──
    "jitomate": [
        _kg("walmart", "Jitomate saladet (por kg)", 69.0, 100, 0.95),
        _kg("mercado", "Jitomate saladet (a granel)", 80.0, 100, 0.95),
        _kg("chedraui", "Tomate saladet (por kg)", 39.9, 250, 0.95),
    ],
    "cebolla": [
        _kg("mercado", "Cebolla blanca (a granel)", 25.0, 150, 0.9),
        _kg("walmart", "Cebolla blanca en malla (por kg)", 42.0, 1000, 0.9),
        _kg("chedraui", "Cebolla blanca (por kg)", 61.9, 250, 0.9),
    ],
    "zanahoria": [
        _kg("walmart", "Zanahoria (por kg)", 14.0, 100, 0.89),
        _kg("mercado", "Zanahoria (a granel)", 17.5, 100, 0.89),
        _kg("chedraui", "Zanahoria (por kg)", 14.9, 250, 0.89),
    ],
    "calabacita": [
        _kg("mercado", "Calabacita italiana (a granel)", 25.0, 100, 0.95),
        _kg("walmart", "Calabacita italiana (por kg)", 44.0, 100, 0.95),
        _kg("chedraui", "Calabaza italiana (por kg)", 39.8, 250, 0.95),
    ],
    "chayote": [
        _kg("mercado", "Chayote sin espinas (a granel)", 20.0, 250, 0.85),
        _kg("walmart", "Chayote sin espinas (por kg)", 45.0, 250, 0.85),
        _kg("chedraui", "Chayote sin espinas (por kg)", 19.9, 300, 0.85),
    ],
    "nopales": [
        _pza_mer("Nopal limpio (pieza)", 85, 2.0, 0.95),
        _kg("walmart", "Nopal limpio (por kg)", 59.0, 250, 0.95),
        _kg("chedraui", "Nopal (por kg)", 43.9, 250, 0.95),
    ],
    "espinaca": [
        _pq("mercado", "Espinaca (manojo, ≈ 350 g)", 350, 12.5, 0.72),
        _pq("walmart", "Espinaca (manojo, ≈ 350 g)", 350, 14.9, 0.72),
        _pq("chedraui", "Espinaca La Huerta 500 g", 500, 44.5),
    ],
    "chile": [
        _kg("walmart", "Chile jalapeño o cuaresmeño (por kg)", 10.0, 100, 0.9),
        _kg("mercado", "Chile jalapeño o serrano (a granel)", 37.0, 100, 0.9),
        _kg("chedraui", "Chile jalapeño (por kg)", 20.0, 100, 0.9),
    ],
    "poblano": [
        _kg("mercado", "Chile poblano (a granel)", 50.0, 100, 0.8),
        _kg("walmart", "Chile poblano (por kg)", 91.0, 100, 0.8),
        _kg("chedraui", "Chile poblano (por kg)", 61.0, 250, 0.8),
    ],
    "pimiento": [
        _kg("mercado", "Pimiento morrón verde (a granel)", 70.0, 150, 0.82),
        _kg("walmart", "Pimiento morrón verde (por kg)", 93.0, 150, 0.82),
        _kg("chedraui", "Pimiento verde (por kg)", 75.0, 250, 0.82),
    ],
    "tomate_verde": [
        _kg("mercado", "Tomate verde (a granel)", 30.0, 100, 0.9),
        _kg("walmart", "Tomate verde sin cáscara (por kg)", 75.0, 100, 0.95),
        _kg("chedraui", "Tomate verde (por kg)", 46.0, 250, 0.9),
    ],
    "brocoli": [
        _kg("mercado", "Brócoli (a granel)", 32.5, 350, 0.61),
        _kg("walmart", "Brócoli (por kg)", 65.0, 350, 0.61),
        _kg("chedraui", "Brócoli (por kg)", 39.9, 500, 0.61),
    ],
    "ejotes": [
        _kg("mercado", "Ejote (a granel)", 50.0, 100, 0.88),
        _kg("walmart", "Ejote (por kg)", 69.0, 100, 0.88),
        _kg("chedraui", "Ejote (por kg)", 49.9, 250, 0.88),
    ],
    "champinon": [
        _kg("mercado", "Champiñón (a granel)", 100.0, 100, 0.97),
        _kg("walmart", "Champiñón (por kg)", 114.0, 100, 0.97),
        _pq("chedraui", "Champiñón Monteblanco 225 g", 225, 34.9, 0.97),
    ],
    "verduras_mixtas": [
        _pq("walmart", "Guarnición de verduras Great Value congelada 500 g", 500, 35.0, fuente=WM_LISTA),
        _pq("walmart", "Mezcla campesina Great Value congelada 500 g", 500, 35.0, fuente=WM_LISTA),
        _pq("chedraui", "Guarnición de verduras Selecto congelada 500 g", 500, 35.0),
    ],
    "col": [
        _kg("walmart", "Col blanca o repollo (por kg)", 34.0, 500, 0.85),
        _kg("chedraui", "Col blanca (por kg)", 19.9, 500, 0.85, fuente=CH_DIC),
        _pza_mer("Col blanca (pieza mediana, ≈ 1.3 kg)", 1300, 25.0, 0.85),
    ],
    "acelga": [
        _pq("mercado", "Acelga (manojo, ≈ 350 g)", 350, 15.0, 0.8),
        _pq("walmart", "Acelga (manojo, ≈ 350 g)", 350, 16.9, 0.8),
        _pq("chedraui", "Acelgas (rollo, ≈ 350 g)", 350, 9.9, 0.8, fuente=CH_DIC),
    ],
    "chicharo": [
        _pq("walmart", "Chícharos Herdez 215 g (lata)", 215, 10.5, 0.6),
        _kg("mercado", "Chícharo en vaina (a granel)", 60.0, 150, 0.4),
        _pq("chedraui", "Chícharos La Costeña 420 g (lata)", 420, 19.0, 0.6, fuente=CH_DIC),
        _pq("chedraui", "Chícharos Selecto congelados 500 g", 500, 40.0, fuente=CH_DIC),
    ],
    "betabel": [
        _kg("mercado", "Betabel (a granel)", 37.5, 150, 0.75),
        _kg("walmart", "Betabel (por kg)", 39.9, 150, 0.75),
        _kg("chedraui", "Betabel (por kg)", 26.5, 250, 0.75, fuente=CH_DIC),
    ],
    "platano_macho": [
        _kg("mercado", "Plátano macho (a granel)", 30.0, 250, 0.65),
        _kg("walmart", "Plátano macho (por kg)", 42.9, 250, 0.65),
        _kg("chedraui", "Plátano macho (por kg)", 25.5, 350, 0.65, fuente=CH_DIC),
    ],
    "coliflor": [
        _pq("mercado", "Coliflor (pieza)", 700, 40.0, 0.6),
        _pq("walmart", "Coliflor (pieza)", 700, 63.0, 0.6),
        _pq("chedraui", "Coliflor (pieza)", 700, 48.9, 0.6),
    ],
    "lechuga": [
        _pq("walmart", "Lechuga romana (pieza)", 450, 24.0, 0.85),
        _pq("mercado", "Lechuga romana (pieza)", 450, 25.0, 0.85),
        _pq("chedraui", "Lechuga romana (pieza)", 450, 23.9, 0.85),
    ],
    "pepino": [
        _kg("walmart", "Pepino (por kg)", 25.0, 250, 0.9),
        _kg("mercado", "Pepino (a granel)", 28.0, 250, 0.9),
    ],
    "aguacate": [
        _kg("walmart", "Aguacate Hass (por kg)", 54.0, 200, 0.74),
        _kg("mercado", "Aguacate Hass (a granel)", 60.0, 200, 0.74),
        _kg("chedraui", "Aguacate Hass (por kg)", 41.9, 200, 0.74),
    ],
    "limon": [
        _kg("mercado", "Limón con semilla (a granel)", 30.0, 100, 0.7),
        _kg("walmart", "Limón con semilla en malla (por kg)", 32.0, 500, 0.7),
        _kg("chedraui", "Limón sin semilla (por kg)", 29.9, 250, 0.7),
    ],
    "platano": [
        _kg("walmart", "Plátano Tabasco o Chiapas (por kg)", 21.0, 150, 0.64),
        _kg("mercado", "Plátano Tabasco o Chiapas (a granel)", 25.0, 150, 0.64),
        _kg("chedraui", "Plátano Chiapas (por kg)", 18.0, 500, 0.64),
    ],
    "manzana": [
        _kg("walmart", "Manzana Red Delicious (por kg)", 40.0, 150, 0.9),
        _kg("mercado", "Manzana roja (a granel)", 50.0, 150, 0.9),
        _kg("chedraui", "Manzana Fuji (por kg)", 59.9, 500, 0.9),
    ],
    "naranja": [
        _kg("mercado", "Naranja Valencia (a granel)", 20.0, 150, 0.73),
        _kg("walmart", "Naranja (por kg)", 30.0, 150, 0.73),
        _pq("chedraui", "Naranja en arpilla 5 kg", 5000, 198.9, 0.73),
    ],
    "mandarina": [
        _kg("mercado", "Mandarina (a granel)", 40.0, 100, 0.74),
        _kg("walmart", "Mandarina (por kg)", 55.0, 100, 0.74),
    ],
    "toronja": [
        _kg("walmart", "Toronja (por kg)", 29.0, 250, 0.5),
        _kg("mercado", "Toronja (a granel)", 33.0, 250, 0.5),
        _kg("chedraui", "Toronja (por kg)", 24.9, 500, 0.5),
    ],
    "papaya": [
        _kg("mercado", "Papaya maradol (a granel)", 32.5, 1000, 0.67),
        _kg("walmart", "Papaya maradol (por kg)", 44.0, 1000, 0.67),
        _kg("chedraui", "Papaya maradol (por kg)", 39.9, 1000, 0.67),
    ],
    "melon": [
        _kg("walmart", "Melón chino (por kg)", 34.0, 1500, 0.51),
        _mer("Melón chino (a granel)", 18.42, 1500, 0.51),
        _kg("chedraui", "Melón chino (por kg)", 29.9, 1500, 0.51),
    ],
    "sandia": [
        _kg("walmart", "Sandía (por kg)", 22.0, 1000, 0.52),
        _kg("mercado", "Sandía (por rebanada o pieza, por kg)", 24.0, 500, 0.52),
        _kg("chedraui", "Sandía sin semilla (por kg)", 23.9, 1000, 0.52),
    ],
    "pina": [
        _kg("walmart", "Piña miel (por kg)", 26.0, 1600, 0.51),
        _pza_mer("Piña mediana (pieza, ≈ 1.6 kg)", 1600, 25.0, 0.51),
        _kg("chedraui", "Piña gota miel (por kg)", 29.9, 1600, 0.51),
    ],
    "mango": [
        _kg("walmart", "Mango paraíso o manila (por kg)", 79.0, 500, 0.69),
        _kg("mercado", "Mango ataulfo (a granel)", 100.0, 500, 0.69),
    ],
    "guayaba": [
        _kg("mercado", "Guayaba (a granel)", 40.0, 100, 0.9),
        _kg("walmart", "Guayaba (por kg)", 56.0, 100, 0.9),
    ],
    "fresa": [
        _kg("mercado", "Fresa (a granel)", 100.0, 250, 0.94),
        _pq("walmart", "Fresa domo 454 g", 454, 88.0, 0.94),
        _pq("chedraui", "Fresa domo 454 g", 454, 83.9, 0.94),
    ],
    "jicama": [
        _kg("mercado", "Jícama (a granel)", 30.0, 300, 0.9),
        _kg("walmart", "Jícama (por kg)", 35.5, 300, 0.9),
        _kg("chedraui", "Jícama (por kg)", 35.9, 500, 0.9),
    ],
    "pera": [
        _kg("walmart", "Pera d'Anjou (por kg)", 48.0, 150, 0.9),
        _kg("mercado", "Pera d'Anjou (a granel)", 65.0, 150, 0.9),
        _kg("chedraui", "Pera mantequilla (por kg)", 52.0, 500, 0.9),
    ],
    "uva": [
        _kg("mercado", "Uva globo (a granel)", 90.0, 200, 0.96),
        _kg("chedraui", "Uva roja sin semilla (por kg)", 89.0, 500, 0.96),
    ],
    # ── grasas, semillas y sazon ──
    "aceite": [
        _pq("walmart", "Aceite vegetal Aurrera 800 ml", 800, 30.0),
        _pq("walmart", "Aceite vegetal 1-2-3 1 L", 1000, 43.0),
        _pq("3b", "Aceite vegetal 1-2-3 1 L (en Neto)", 1000, 39.5, fuente=PRO_NETO),
        _pq("chedraui", "Aceite vegetal Ave 850 ml", 850, 32.0),
        _pq("3b", "Aceite de canola Radora", 900, None),
    ],
    "mayonesa": [
        _pq("walmart", "Mayonesa Hellmann's 190 g", 190, 26.0),
        _pq("walmart", "Mayonesa McCormick 420 g", 420, 50.0),
        _pq("chedraui", "Mayonesa Selecto con limón 750 g", 750, 50.0, fuente=CH_DIC),
        _pq("chedraui", "Mayonesa Hellmann's 190 g", 190, 25.0, fuente=CH_DIC),
    ],
    "aceite_oliva": [
        _pq("walmart", "Aceite de oliva extra virgen Carbonell 500 ml", 500, 125.0),
        _pq("chedraui", "Aceite de oliva Carbonell 750 ml", 750, 161.5),
        _pq("chedraui", "Aceite de oliva Carbonell 500 ml", 500, 117.0),
    ],
    "cacahuate": [
        _kg("mercado", "Cacahuate con cáscara (a granel)", 110.0, 100, 0.7),
        _pq("chedraui", "Cacahuate tostado Chedraui 454 g", 454, 57.5),
        _pq("3b", "Cacahuate salado Konichiwa", 200, None),
    ],
    "crema_cacahuate": [
        _pq("walmart", "Crema de cacahuate Aladino 425 g", 425, 70.0),
        _pq("chedraui", "Crema de cacahuate Selecto 454 g", 454, 69.0),
        _pq("chedraui", "Crema de cacahuate Aladino 1.1 kg", 1100, 159.0),
        _pq("3b", "Crema de cacahuate Dulsa", 400, None),
    ],
    "nuez": [
        _kg("mercado", "Nuez en mitades (a granel)", 320.0, 50),
        _pq("chedraui", "Nuez de Castilla con cáscara, malla 500 g", 500, 115.0, 0.45),
        _kg("chedraui", "Nuez en mitades (por kg)", 520.0, 100),
    ],
    "almendra": [
        _kg("mercado", "Almendra (a granel)", 300.0, 50),
        _pq("walmart", "Almendras Don Zabor 100 g", 100, 50.0),
        _pq("chedraui", "Almendras naturales First Street 907 g", 907, 344.0),
    ],
    "chia": [
        _kg("mercado", "Chía (a granel)", 150.0, 50),
        _pq("walmart", "Chía Wands 220 g", 220, 48.0),
        _pq("chedraui", "Chía De la Reyna 100 g", 100, 19.9),
        _pq("sams", "Chía orgánica Member's Mark 1.5 kg", 1500, 224.03),
    ],
    "pepitas": [
        _pq("walmart", "Pepita de calabaza Okko 200 g", 200, 77.0, fuente=WM),
        _pq("chedraui", "Pepita de calabaza Okko 200 g", 200, 75.0),
    ],
    "mole": [
        _pq("walmart", "Mole rojo en pasta La Costeña 235 g", 235, 38.0),
        _kg("mercado", "Mole rojo en pasta (a granel)", 180.0, 50),
        _pq("walmart", "Mole rojo en pasta Doña María 235 g", 235, 48.0),
        _pq("chedraui", "Mole en pasta Xiqueño 500 g", 500, 81.0),
    ],
    "higado": [
        _pq("walmart", "Hígado de res rebanado SuKarne 500 g", 500, 39.0),
    ],
    "maiz_pozole": [
        _mer("Maíz pozolero sin cabeza (a granel)", 19.0, 250),
        _pq("walmart", "Maíz pozolero Ovarb 1 kg", 1000, 48.0),
    ],
    "guajillo": [
        _kg("mercado", "Chile guajillo (a granel, ≈ 10 chiles en 50 g)", 240.0, 50),
        _kg("mercado", "Chile ancho (a granel, ≈ 4 chiles en 50 g)", 280.0, 50),
    ],
    "pasilla": [_mer("Chile pasilla (a granel, ≈ 6 chiles en 50 g)", 165.0, 50)],
    "chipotle": [
        _pq("walmart", "Chipotles adobados San Marcos 215 g (lata)", 215, 29.0),
        _pq("mercado", "Chipotles adobados La Costeña 220 g (lata)", 220, 30.0),
    ],
}

# Semanas que dura lo que te sobra. La lista nunca compra un paquete de mas, asi que lo que sobra ya esta
# ABIERTO: cuenta lo que aguanta abierto en la alacena o en el refri (un litro de leche, una semana) o, lo de
# AL_CONGELADOR, congelado en porciones. Lo que dura una semana o menos se cuenta como merma; lo demas rinde
# para las que siguen. Refri y congelador: tiempos de FoodSafety.gov (USDA).
DURA_SEMANAS: dict[str, float] = {
    **{a: 26 for a in ("frijol", "lentejas", "garbanzo", "habas", "soya", "arroz", "arroz_integral", "avena", "pasta",
                       "pasta_integral", "aceite", "aceite_oliva", "chia", "palomitas", "proteina_polvo",
                       "maiz_pozole", "guajillo", "pasilla")},
    **{a: 12 for a in ("pollo", "pechuga", "res", "res_magra", "cerdo", "higado", "tilapia", "camaron", "verduras_mixtas",
                       "amaranto", "crema_cacahuate", "almendra", "pan_molido", "mole", "masa", "chicharo")},
    **{a: 8 for a in ("cacahuate", "nuez", "pepitas", "galletas_maria", "chipotle", "pan_integral",
                      "galletas_saladas", "mayonesa", "sardina")},
    **{a: 6 for a in ("granola", "cereal", "tostada", "salchicha")},
    **{a: 4 for a in ("huevo", "chorizo", "tortilla_harina")},
    **{a: 3 for a in ("papa", "cebolla", "camote", "manzana", "col", "betabel")},
    **{a: 2 for a in ("leche", "leche_light", "yogur", "yogur_griego", "panela", "queso_oaxaca", "zanahoria", "limon",
                      "naranja", "jicama", "toronja", "crema")},
    **{a: 1.5 for a in ("queso_fresco", "cottage", "jamon", "chayote")},
}
# lo demas (verdura y fruta fresca, tortilla, bolillo, requeson, pollo rostizado, atun o claras abiertos): 1 semana o menos

# Lo que solo aguanta eso CONGELADO: el pollo y la molida crudos duran 1 o 2 dias en el refri, el pescado hasta 3, los
# bisteces hasta 5; una lata abierta, 3 o 4 (FoodSafety.gov y FSIS). La lista lo dice, y la semana siguiente lo cuenta
# como "en el congelador".
AL_CONGELADOR = frozenset(("pollo", "pechuga", "res", "res_magra", "cerdo", "higado", "tilapia", "camaron", "chorizo",
                           "salchicha", "pan_integral", "sardina", "chicharo", "chipotle", "maiz_pozole"))
# Lo que no se congela: el envase de claras ya abierto (FSIS) y lo que se corta o se hace agua.
NO_SE_CONGELA = frozenset(("claras", "lechuga", "pepino", "jicama", "sandia", "papa", "crema", "cottage", "requeson"))


def congela(aid: str) -> bool | None:
    """True: lo que sobra va al congelador. False: no se congela. None: se puede, pero no hace falta decirlo."""
    return True if aid in AL_CONGELADOR else False if aid in NO_SE_CONGELA else None


def dura(aid: str) -> float:
    return DURA_SEMANAS.get(aid, 1.0)


def con_precio(aid: str, tiendas: set[str] | None = None) -> list[Producto]:
    return [p for p in PRODUCTOS.get(aid, []) if p.precio and (tiendas is None or p.tienda in tiendas)]


def precio_kg(p: Producto) -> float:
    """$ por kg de lo que se come."""
    return p.precio / (p.g / 1000) / p.rinde


def referencia(aid: str, tiendas: set[str] | None = None) -> Producto | None:
    """El producto con el precio mas bajo por kg de lo que se come (para planear el menu), en las
    tiendas que usas; si ninguna lo tiene con precio, en cualquiera."""
    ps = con_precio(aid, tiendas) or con_precio(aid)
    return min(ps, key=precio_kg) if ps else None


def compra(p: Producto, g_comer: float, g_semana: float, aid: str) -> dict:
    """Cuanto comprar de `p` para comer `g_comer` g: paquetes enteros (o kilos en pasos de
    `paso`), lo que pagas, lo que te sobra y lo que de eso rinde para las semanas que siguen."""
    g_bruto = g_comer / p.rinde
    if p.granel:
        g_compra = max(p.paso, math.ceil(g_bruto / p.paso - 0.02) * p.paso)
        n, pagas = 0, p.precio * g_compra / 1000
    else:
        n = max(1, math.ceil(g_bruto / p.g - 0.02))
        g_compra, pagas = n * p.g, n * p.precio
    sobra = max(0.0, g_compra * p.rinde - g_comer)            # en gramos de lo que se come
    usable = min(sobra, g_semana * max(0.0, dura(aid) - 1))   # lo que alcanzas a comer antes de que se eche a perder
    valor = usable / 1000 * precio_kg(p)
    return {"producto": p, "n": n, "g_compra": g_compra, "pagas": pagas, "sobra": sobra, "merma": sobra - usable,
            "queda": valor, "efectivo": pagas - valor + 0.02 * pagas}


def elegir(aid: str, g_comer: float, g_semana: float | None = None,
           tiendas: set[str] | None = None) -> list[dict]:
    """Opciones de compra de mas conveniente a menos (una por producto con precio)."""
    g_semana = g_comer if g_semana is None else g_semana
    ops = [compra(p, g_comer, g_semana, aid) for p in con_precio(aid, tiendas)]
    return sorted(ops, key=lambda o: (o["efectivo"], o["pagas"]))


def ficha(aid: str) -> list[dict]:
    """Los productos del alimento para la app (que rehace la lista si cambias comidas o tiendas)."""
    return [{"t": p.tienda, "n": p.nombre, "g": p.g, "p": p.precio, "gr": p.granel, "paso": p.paso, "r": p.rinde}
            for p in PRODUCTOS.get(aid, [])]
