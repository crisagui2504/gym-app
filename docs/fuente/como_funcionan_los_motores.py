"""Genera docs/Como_funcionan_los_motores.pdf: los motores explicados sin codigo.

Uso, en Windows (usa las fuentes Segoe UI):
    py -m pip install reportlab
    py docs/fuente/como_funcionan_los_motores.py

Si cambia una regla del motor, actualiza el texto aqui y vuelve a generarlo. No
escribas datos personales (peso, sueno...): el repo es publico.
"""
import pathlib
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = sys.argv[1] if len(sys.argv) > 1 else str(
    pathlib.Path(__file__).resolve().parents[1] / "Como_funcionan_los_motores.pdf")
FECHA = "diciembre de 2026"
F = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("UI", F + r"\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("UI-B", F + r"\segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("UI-I", F + r"\segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("UI-SB", F + r"\seguisb.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("UI", normal="UI", bold="UI-B", italic="UI-I", boldItalic="UI-B")

TINTA = colors.HexColor("#1d2433")
SUAVE = colors.HexColor("#5b6475")
ACENTO = colors.HexColor("#0f766e")
ACENTO_CLARO = colors.HexColor("#e6f4f2")
LINEA = colors.HexColor("#d5dbe3")
FONDO_TABLA = colors.HexColor("#f4f6f9")
AVISO = colors.HexColor("#fff7e6")
AVISO_BORDE = colors.HexColor("#e8b04b")

st = {
    "titulo": ParagraphStyle("titulo", fontName="UI-B", fontSize=20, leading=25, textColor=TINTA, spaceAfter=6),
    "sub": ParagraphStyle("sub", fontName="UI", fontSize=10.5, leading=15, textColor=SUAVE, spaceAfter=6),
    "h1": ParagraphStyle("h1", fontName="UI-B", fontSize=16, leading=21, textColor=ACENTO, spaceBefore=14, spaceAfter=6, keepWithNext=1),
    "h2": ParagraphStyle("h2", fontName="UI-SB", fontSize=12, leading=16, textColor=TINTA, spaceBefore=10, spaceAfter=4, keepWithNext=1),
    "p": ParagraphStyle("p", fontName="UI", fontSize=10, leading=14, textColor=TINTA, spaceAfter=5, alignment=TA_LEFT),
    "junto": ParagraphStyle("junto", fontName="UI", fontSize=10, leading=14, textColor=TINTA, spaceAfter=5, keepWithNext=1),
    "pequeno": ParagraphStyle("pequeno", fontName="UI", fontSize=8.5, leading=12, textColor=SUAVE, spaceAfter=4),
    "celda": ParagraphStyle("celda", fontName="UI", fontSize=8.8, leading=12, textColor=TINTA),
    "celda_b": ParagraphStyle("celda_b", fontName="UI-B", fontSize=8.8, leading=12, textColor=TINTA),
    "cab": ParagraphStyle("cab", fontName="UI-B", fontSize=8.8, leading=12, textColor=colors.white),
    "caja": ParagraphStyle("caja", fontName="UI", fontSize=9.5, leading=13.5, textColor=TINTA),
}


def P(t, s="p"):
    return Paragraph(t, st[s])


def lista(items, s="p"):
    return ListFlowable([ListItem(P(i, s), leftIndent=12, value="•") for i in items],
                        bulletType="bullet", start="•", leftIndent=12, bulletFontName="UI",
                        bulletFontSize=9, bulletColor=ACENTO, spaceAfter=4)


def tabla(filas, anchos, cab=True):
    datos = []
    for i, fila in enumerate(filas):
        estilo = "cab" if (cab and i == 0) else "celda"
        datos.append([c if not isinstance(c, str) else P(c, estilo) for c in fila])
    t = Table(datos, colWidths=anchos, repeatRows=1 if cab else 0)
    sty = [("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
           ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINEA)]
    if cab:
        sty += [("BACKGROUND", (0, 0), (-1, 0), ACENTO)]
        for r in range(1, len(filas)):
            if r % 2 == 0:
                sty.append(("BACKGROUND", (0, r), (-1, r), FONDO_TABLA))
    t.setStyle(TableStyle(sty))
    return t


def caja(texto, fondo=ACENTO_CLARO, borde=ACENTO):
    t = Table([[P(texto, "caja")]], colWidths=[17.4 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fondo),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, borde),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


def flecha(d, x1, y1, x2, y2, color=SUAVE):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.2))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    l = 6
    p1 = (x2 - l * math.cos(a - 0.4), y2 - l * math.sin(a - 0.4))
    p2 = (x2 - l * math.cos(a + 0.4), y2 - l * math.sin(a + 0.4))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=color, strokeColor=color))


def bloque(d, x, y, w, h, titulo, linea2="", color=ACENTO):
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=colors.white, strokeColor=color, strokeWidth=1.3))
    d.add(String(x + w / 2, y + h - 15, titulo, fontName="UI-B", fontSize=9, fillColor=TINTA, textAnchor="middle"))
    for i, t in enumerate(linea2.split("\n") if linea2 else []):
        d.add(String(x + w / 2, y + h - 28 - 11 * i, t, fontName="UI", fontSize=7.6,
                     fillColor=SUAVE, textAnchor="middle"))


def diagrama():
    d = Drawing(17.4 * cm, 7.4 * cm)
    W = 17.4 * cm
    bw, bh = 108, 62
    # fila de arriba
    bloque(d, 0, 140, bw, bh, "Tú, en la app", "series: peso, reps, RPE\nencuesta, reloj\npeso y proteína (Nutri)")
    bloque(d, 150, 140, bw, bh, "Base de datos", "MySQL en InfinityFree\n(GymTracker y Nutri)")
    bloque(d, 300, 140, bw + 20, bh, "El motor, en la nube", "corre solo cada hora\nla semana, el domingo\nen la noche")
    flecha(d, bw, 171, 150, 171)
    flecha(d, 150 + bw, 171, 300, 171)
    # fila de abajo: lo que produce
    xs = [0, 118, 236, 354]
    nombres = [("Semana del ciclo", "S1-S5, descargas,\nreingreso"), ("Plan y pesos", "ejercicios, series,\nreps y kg exactos"),
               ("Meta de nutrición", "kcal por día,\nproteína, check-in"), ("Menú y súper", "7 días baratos\ny lista por tienda")]
    for x, (t, s) in zip(xs, nombres):
        bloque(d, x, 20, 108, 58, t, s, color=colors.HexColor("#3b82f6"))
    flecha(d, 300 + (bw + 20) / 2, 140, 300 + (bw + 20) / 2, 100)
    d.add(Line(54, 100, 408, 100, strokeColor=SUAVE, strokeWidth=1.2))
    for x in xs:
        flecha(d, x + 54, 100, x + 54, 78)
    # vuelta a la app
    d.add(String(W / 2 - 40, 4, "Todo esto vuelve a tu teléfono.", fontName="UI-I", fontSize=8, fillColor=SUAVE,
                 textAnchor="middle"))
    return d


def pie(canvas, doc):
    canvas.saveState()
    canvas.setFont("UI", 8)
    canvas.setFillColor(SUAVE)
    canvas.drawString(2 * cm, 1.2 * cm, f"GymTracker · Cómo funcionan los motores · {FECHA}")
    canvas.drawRightString(letter[0] - 2 * cm, 1.2 * cm, f"{doc.page}")
    canvas.setStrokeColor(LINEA)
    canvas.line(2 * cm, 1.55 * cm, letter[0] - 2 * cm, 1.55 * cm)
    canvas.restoreState()


H = []
H += [P("Cómo funcionan los motores de GymTracker", "titulo"),
      P(f"Qué decide cada parte, con qué datos y por qué. Sin código. Actualizado en {FECHA}.", "sub")]

H += [P("En una página", "h1"),
      P("GymTracker no es una rutina fija: es un conjunto de <b>motores</b> que cada semana leen lo que "
        "registraste y deciden tu siguiente semana. Ninguno adivina: todos trabajan con tus datos "
        "(series, RPE, encuesta, peso, proteína y tu reloj) y con reglas tomadas de estudios de entrenamiento y nutrición."),
      diagrama(), Spacer(1, 6)]

H += [tabla([
    ["Motor", "Qué decide", "Cuándo corre"],
    ["<b>1. Semana del ciclo</b><br/><font size=7.5 color='#5b6475'>planificar.py</font>",
     "En qué semana del mesociclo estás (S1 a S5), si toca descarga y si vienes de una pausa.", "Cada domingo en la noche"],
    ["<b>2. Plan</b><br/><font size=7.5 color='#5b6475'>generador.py, enfoques.py</font>",
     "Qué ejercicios hay cada día, en qué bloque, cuántas series y reps.", "Cada semana"],
    ["<b>3. Fuerza (el entrenador)</b><br/><font size=7.5 color='#5b6475'>entrenador.py</font>",
     "El peso exacto de cada serie, a partir de tu fuerza estimada.", "Cada semana"],
    ["<b>4. Volumen</b><br/><font size=7.5 color='#5b6475'>volumen.py, feedback.py</font>",
     "Cuántas series recibe cada músculo: recorte y relleno por tiempo, y la encuesta.", "Cada semana"],
    ["<b>5. Nutrición</b><br/><font size=7.5 color='#5b6475'>nutricion.py</font>",
     "Calorías de cada día, proteína, check-in semanal y \"¿grasa o músculo?\".", "Cada semana y en el check-in"],
    ["<b>6. Menú</b><br/><font size=7.5 color='#5b6475'>menu.py</font>",
     "Menú de 7 días que cumple tus calorías y proteína al menor costo, y la lista del súper.", "Cada semana"],
    ["<b>7. Reloj</b><br/><font size=7.5 color='#5b6475'>reloj.py</font>",
     "Qué noches cuentan como malas, cuánto duran de verdad tus sesiones y si te mueves menos.", "Cada semana y en el check-in"],
    ["<b>8. Tu semana y tu sesión de hoy</b><br/><font size=7.5 color='#5b6475'>app: semana-plan.ts, sesion-hoy.ts</font>",
     "Cómo reacomodar la semana si mueves un día, y cómo ajustar la sesión si tienes prisa o llegas sin energía.",
     "Al momento, en tu teléfono"],
], [4.6 * cm, 9.3 * cm, 3.5 * cm])]

RPE_CAJA = caja(
    "<b>Dos palabras que se usan en todo el documento.</b> <b>RPE</b> es qué tan dura fue una serie del 1 al 10 "
    "(10 = no salía ni una más). <b>RIR</b> son las reps que te quedaron en reserva: RPE 8 = RIR 2 "
    "(te sobraban 2). El motor usa tu RPE para saber cuánta fuerza tienes de verdad.")

# ── 1. Semana del ciclo ──────────────────────────────────────────────────────
H += [P("1. El ciclo de 5 semanas (mesociclo)", "h1"),
      RPE_CAJA, Spacer(1, 8),
      P("Tu entrenamiento va en ciclos de 5 semanas. Cada semana tiene un trabajo distinto: primero "
        "construyes una base, luego subes la exigencia, llegas a un pico y descansas para que el cuerpo "
        "convierta el esfuerzo en músculo y fuerza."),
      tabla([
          ["Semana", "Qué toca", "Esfuerzo"],
          ["<b>S1 · Base</b>", "Establecer tus pesos. Nada al fallo.", "Top Set a RPE 8; lo demás RIR 2-3"],
          ["<b>S2 · Rotación</b>", "El Bloque B cambia de ángulo o ejercicio (estímulo nuevo). Supera el Top Set.",
           "Top Set a RPE 8.5"],
          ["<b>S3 · Superar S1</b>", "Técnicas de intensidad en B y C: AMRAP, rest-pause o drop set. En peso libre "
           "solo fallo técnico (RPE 9), nunca fallo muscular.", "Top Set a RPE 8.5"],
          ["<b>S4 · Pico</b>", "Intentas superar tu mejor peso del mes, solo si llegaste con el rango completo y RPE 8 o menos.",
           "Top Set a RPE 9"],
          ["<b>S5 · Descarga</b>", "Mismo peso, 1 serie por ejercicio, sin Bloque C ni fallo. Recuperas.",
           "RIR 3-4"],
      ], [3.2 * cm, 9.6 * cm, 4.6 * cm]),
      P("Reglas que mueven el ciclo", "h2"),
      lista([
          "<b>Avanza con semanas entrenadas, no con el calendario.</b> Una semana cuenta si hiciste al menos la mitad "
          "de las sesiones del plan (mínimo 2). Con tu PPL de 6 días: 3 sesiones. Si no, repites la semana: "
          "la progresión se gana entrenando. La descarga avanza siempre.",
          "<b>Pausa de más de 10 días:</b> la semana en que regresas es una S1 nueva y empieza el <b>reingreso</b> de 2 "
          "semanas. Haces <b>todas tus series</b>; lo que se cuida es la carga (−10 % la primera semana, −5 % la "
          "segunda) y nada va al fallo. Tras 1-3 semanas sin entrenar casi no se pierde fuerza ni músculo "
          "(Bosquet 2013); lo que se readapta es el tejido conectivo.",
          "<b>Descargas anticipadas</b> (en S2-S4): RPE promedio de 9 o más dos semanas seguidas; la mitad o más "
          "de tus ejercicios rindiendo 4 % por debajo de su tendencia a la vez (fatiga acumulada); o 3 días "
          "malos de energía, sueño o pulso en la semana (por la encuesta o por tu reloj).",
          "<b>Entre ciclos</b> cambia la selección de ejercicios (variación con intención) y el rango del Top Set "
          "ondula: ciclo base, ciclo pesado (−2 reps) y ciclo ligero (+2 reps), para que no te estanques.",
      ])]

# ── 2. Plan ──────────────────────────────────────────────────────────────────
H += [P("2. El motor de plan: qué haces cada día", "h1"),
      P("Parte de tres decisiones tuyas: el <b>enfoque</b> (tu objetivo), el <b>split</b> (cómo repartes la semana) "
        "y tus <b>prioridades</b> (músculos que quieres desarrollar más)."),
      P("Los enfoques", "h2"),
      tabla([
          ["Enfoque", "Para qué", "Entrenamiento", "Nutrición"],
          ["<b>Recomposición</b> (el tuyo)", "Bajar grasa sin perder músculo, y ganar si se puede.",
           "Top Set 6-8, B 8-12, C 12-15 (rest-pause en S3-S4)", "Déficit 200-400 kcal, proteína 1.8-2.2 g/kg"],
          ["Definición", "Bajar grasa más rápido conservando músculo.", "Menos aislamiento, drop sets, más cardio",
           "Déficit 400-600 kcal, proteína 2.3-2.5 g/kg"],
          ["Volumen", "Ganar músculo en superávit.", "Más ejercicios en B y C", "Superávit 200-400 kcal"],
          ["Powerbuilding", "Fuerza e hipertrofia.", "Top Set 3-5 reps", "Mantenimiento"],
          ["Fuerza", "Fuerza máxima.", "Top Set 1-3 reps, poco volumen", "Mantenimiento"],
      ], [3.3 * cm, 4.3 * cm, 5.2 * cm, 4.6 * cm]),
      P("Los tres bloques de cada sesión", "h2"),
      tabla([
          ["Bloque", "Qué es", "Series × reps", "Descanso"],
          ["<b>A · Fuerza</b>", "Un compuesto pesado: <b>Top Set</b> (la serie más pesada) y <b>Back-off</b> "
           "(más ligero, más reps). El músculo prioritario va primero.", "1 × 6-8 y 2 × 8-12", "3 min y 2 min"],
          ["<b>B · Volumen</b>", "Compuesto secundario para acumular trabajo.", "3 × 8-12", "2 min"],
          ["<b>C · Aislamiento</b>", "Ejercicios de un solo músculo (laterales, curl, pantorrilla...).", "2 × 12-15", "90 s"],
      ], [3 * cm, 8.6 * cm, 3.2 * cm, 2.6 * cm]),
      P("Cómo elige los ejercicios", "h2"),
      lista([
          "En el Bloque A los básicos son <b>estables</b> (rotan solo entre ciclos) para que puedas comparar tu fuerza semana a semana.",
          "En B y C elige el ejercicio que <b>más estímulo nuevo</b> da ese día: el que trabaja un músculo menos cargado. "
          "Por eso no salen dominadas y jalón el mismo día (los dos son dorsal).",
          "No repite un aislamiento en la semana y limita los ejercicios con carga en la espalda baja por sesión.",
          "Respeta el equipo que tu gym no tiene, tus \"Usar siempre\" (mismo patrón de movimiento) y cambia un "
          "ejercicio que te dolió en 2 sesiones de 3 semanas.",
      ]),
      P("Tu split: Push / Piernas / Pull (6 días)", "h2"),
      tabla([
          ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"],
          ["Push A<br/>hombro y pecho", "Legs A<br/>sentadilla, hip thrust", "Pull A<br/>remo y jalón", "Descanso",
           "Push B<br/>pecho inclinado", "Legs B<br/>rumano y prensa", "Pull B<br/>remo y dominadas"],
      ], [2.48 * cm] * 7),
      P("Cada músculo se entrena 2 veces por semana. Con 6 días cada sesión es más corta y llegas más fresco a "
        "cada grupo; el día libre es descanso real (el motor siempre deja al menos uno).", "pequeno")]

# ── 3. Fuerza ────────────────────────────────────────────────────────────────
H += [P("3. El motor de fuerza: el entrenador", "h1"),
      P("Es lo que hace un entrenador personal con tu libreta. En vez de \"sube 2.5 kg si completaste\", "
        "estima tu fuerza real en cada ejercicio y calcula el peso exacto."),
      P("Paso 1. Tu 1RM estimado con cada serie", "h2"),
      P("El <b>1RM</b> es el peso máximo que podrías levantar una vez. No necesitas probarlo: con el peso, las reps "
        "y el RPE de cada serie se estima. Ejemplo: 60 kg × 8 a RPE 8 son 10 reps hasta el fallo, o sea el 78 % de "
        "tu máximo, así que tu 1RM ronda los 77 kg (tabla RTS de Tuchscherer). El Top Set, el Back-off y las "
        "series normales del mismo ejercicio alimentan una sola estimación."),
      lista([
          "<b>Corrige tu RPE:</b> la gente suele dejarse ~1 rep más de las que cree; el motor asume 0.5 (conservador).",
          "<b>Suaviza:</b> cada sesión nueva pesa la mitad. Un mal día no hunde el plan y uno bueno no lo dispara.",
          "<b>Desentrenamiento:</b> si un ejercicio lleva más de 4 semanas sin hacerse, descuenta 1 % por semana. "
          "Si entrenaste el mismo movimiento con otra variante, casi nada.",
          "<b>Con lastre</b> (fondos, dominadas) cuenta tu cuerpo más el disco, que es lo que de verdad levantas.",
          "<b>Si tu RPE no informa</b> (siempre el mismo número), no lo usa y vuelve a la doble progresión clásica, con aviso.",
      ]),
      P("Paso 2. El peso para tu siguiente sesión", "h2"),
      P("Calcula el peso con el que llegarías al <b>tope del rango</b> al RPE objetivo de la semana. Con límites "
        "de seguridad por sesión:"),
      tabla([
          ["Situación", "Subida máxima", "Bajada máxima"],
          ["Normal", "+10 %", "−15 %"],
          ["La última vez te sobraron 5+ reps", "+15 %", ""],
          ["La serie fue a 3 reps o menos del fallo (dato fiable)", "+30 %", ""],
          ["No llegaste ni a la mitad del mínimo (peso muy mal puesto)", "", "−30 %"],
      ], [10 * cm, 3.7 * cm, 3.7 * cm]),
      Spacer(1, 4),
      lista([
          "<b>Nunca contradice la doble progresión:</b> si cerraste el rango, sube al menos un escalón; si no "
          "llegaste al mínimo, no sube.",
          "<b>Pesos reales:</b> mancuernas de la lista de tu gym (registradas como la suma de las dos), barra en "
          "múltiplos de 2.5 hacia abajo y nunca menos que la barra vacía. En la dominada asistida trabaja con tu "
          "carga real (peso corporal − ayuda) y te devuelve la ayuda.",
          "<b>Serie de calibración:</b> si no conoce tu fuerza en un ejercicio, la última serie pide todas las reps que "
          "puedas dejando 1-2. Una serie así informa más que diez fáciles.",
          "<b>Sin historial:</b> estima desde el mismo ejercicio en otro tipo de serie, o desde uno parecido del "
          "mismo patrón, con un margen conservador (×0.85).",
      ]),
      P("Paso 3. Vigila tu rendimiento", "h2"),
      lista([
          "<b>Fatiga:</b> si la mitad o más de tus ejercicios rinden 4 % por debajo de su tendencia a la vez, "
          "adelanta la descarga. Un mal día afecta a uno o dos; la fatiga, a todos.",
          "<b>Estancamiento:</b> 3 semanas sin que suba tu 1RM estimado en un ejercicio.",
          "<b>Por qué no subió:</b> si cerraste el rango con RPE alto, la nota te dice que la carga sube cuando lo "
          "cierres con RPE 8 (o 9 en el Top Set).",
      ]),
      caja("La autorregulación por RPE da más fuerza que la carga fija (Zhang et al. 2021, metaanálisis; "
           "Larsen et al. 2021). Por eso importa que anotes el RPE real de cada serie.")]

# ── 4. Volumen ───────────────────────────────────────────────────────────────
H += [P("4. El motor de volumen: cuántas series por músculo", "h1"),
      P("El volumen semanal (series efectivas por músculo) es lo que más mueve la hipertrofia. El motor cuenta "
        "las series de cada músculo y las compara con cuatro marcas (los \"landmarks\" de Renaissance Periodization):"),
      lista([
          "<b>MEV</b>: lo mínimo que produce ganancias.",
          "<b>MAV</b>: el rango donde más se gana.",
          "<b>MRV</b>: lo máximo de lo que te puedes recuperar.",
      ]),
      tabla([
          ["Grupo", "MEV", "MAV", "MRV", "Grupo", "MEV", "MAV", "MRV"],
          ["Pecho", "8", "12-20", "22", "Bíceps", "8", "14-20", "26"],
          ["Dorsal", "8", "12-20", "25", "Tríceps", "6", "10-14", "18"],
          ["Espalda alta", "6", "10-18", "25", "Cuádriceps", "8", "12-18", "20"],
          ["Hombro frontal", "0", "6-8", "12", "Isquios", "6", "10-16", "20"],
          ["Hombro lateral", "8", "16-22", "26", "Glúteo", "0", "4-12", "16"],
          ["Hombro posterior", "6", "16-22", "26", "Pantorrilla", "8", "12-16", "20"],
          ["", "", "", "", "Abdomen", "0", "16-20", "25"],
      ], [3.2 * cm, 1.2 * cm, 1.8 * cm, 1.2 * cm, 3.2 * cm, 1.2 * cm, 1.8 * cm, 1.2 * cm]),
      Spacer(1, 6),
      P("Cada ejercicio cuenta para varios grupos: el músculo principal cuenta la serie completa y los "
        "secundarios una fracción (un press de banca también suma algo de tríceps)."),
      P("Cuánto vale una serie más", "h2"),
      tabla([
          ["Dónde está ese músculo esta semana", "Valor de una serie más"],
          ["Debajo del MEV", "3 (lo más valioso)"],
          ["Entre el MEV y el inicio del MAV", "2"],
          ["Dentro del MAV", "1"],
          ["Entre el MAV alto y el MRV", "0.3 (casi no suma)"],
          ["Por encima del MRV", "−1 (fatiga sin estímulo)"],
      ], [11 * cm, 6.4 * cm]),
      P("Si el músculo es tu prioridad, el valor se duplica. Con estos valores se decide el tiempo:", "pequeno"),
      lista([
          "<b>Tiempo estimado de una sesión:</b> cada serie son ~45 s de trabajo más su descanso, más 10 min de "
          "calentamiento y 1 min por cada cambio de ejercicio.",
          "<b>Recorte:</b> si la sesión pasa de tu duración o del tope de ejercicios (9 para 80 min), quita primero el "
          "aislamiento que menos vale por minuto. La superserie de brazos se respeta. Y quita un aislamiento que "
          "solo suma a músculos ya pasados de su MRV, aunque sobre tiempo.",
          "<b>Relleno:</b> si sobra tiempo, suma series de aislamiento: primero a lo que no llega a su MEV y luego a tus "
          "prioridades. Nunca pasa del MAV alto; como mucho +3 series por sesión, +2 por ejercicio y 4 en total. No "
          "rellena en la descarga ni en la primera semana de vuelta.",
          "<b>Tu ritmo real:</b> con 3 o más entrenos de Fuerza en tu reloj, el motor deja de usar el tiempo estimado y "
          "usa el tuyo. Si tardas más, la sesión trae menos series; si tardas menos, caben más.",
          "<b>Rest-Pause y Drop Set:</b> esa última serie cuenta como 1.5.",
          "<b>Aprende de ti:</b> al cerrar cada ciclo mira tu encuesta de cada músculo. Si te recuperas de sobra, prueba 2 "
          "series más; si no, 2 menos (hasta 4). Si una subida no te sirvió, la deshace y espera 2 ciclos.",
      ]),
      P("La encuesta de cada sesión", "h2"),
      P("Al empezar la app te pregunta por las agujetas de la vez anterior, y al terminar por el bombeo y la carga, "
        "por músculo. Con eso ajusta tus series, como la app RP Hypertrophy:"),
      tabla([
          ["Lo que contestas", "Ajuste"],
          ["Aún te duele (agujetas 3) o la carga fue demasiada", "−1 serie a ese músculo"],
          ["Te recuperas de sobra (agujetas 1) sin carga ni bombeo extremos", "+1 serie"],
          ["Lo demás", "Sin cambio"],
      ], [11 * cm, 6.4 * cm]), Spacer(1, 4),
      P("El ajuste se acumula dentro del ciclo (de −2 a +3 series por músculo), así el volumen sube semana a semana "
        "de MEV hacia MRV y se reinicia con cada ciclo nuevo. Dolor en una articulación: la primera vez, aviso y "
        "sin series extra; dos sesiones en 3 semanas, el ejercicio se cambia por otro del mismo patrón.", "pequeno")]

# ── 5. Nutrición ─────────────────────────────────────────────────────────────
H += [P("5. El motor de nutrición", "h1"),
      P("Calcula tus metas sin pedirte que peses la comida, y las corrige con lo que dice tu báscula."),
      P("Proteína y calorías", "h2"),
      lista([
          "<b>Proteína:</b> el rango de tu enfoque por tu peso. En recomposición, 1.8-2.2 g por kg: con 70 kg, unos "
          "126-154 g al día. Cerca de 1.6 g/kg la ganancia de músculo casi deja de crecer (Morton 2018); en déficit "
          "conviene un poco más (ISSN).",
          "<b>Calorías de partida:</b> el punto medio de los macros de tu enfoque por tu peso. En recomposición: "
          "2 g de proteína, 4 g de carbohidratos y 1 g de grasa por kg ≈ 33 kcal por kg.",
          "<b>Reparto por día:</b> los días de pesas comes más que el de descanso (gasto de la actividad según su "
          "MET). El promedio de la semana es exactamente tu meta y ningún día se mueve más de ±20 %.",
      ]),
      P("El check-in semanal (adaptativo, como MacroFactor)", "h2"),
      lista([
          "Traza una recta con tus pesajes de los últimos 21 días: es tu <b>tendencia</b> en % de tu peso por semana.",
          "La compara con el objetivo de tu enfoque. En recomposición, entre −0.5 % y 0 % por semana.",
          "Si te sales, sugiere un ajuste chico: ±100 a 300 kcal al día (1 kg de tejido ≈ 7,700 kcal). Tú lo aplicas "
          "con \"Aplicar\" en Nutri, y espera 14 días a que se vea en la báscula antes de volver a mover.",
          "<b>Báscula quieta y cintura bajando = recomposición:</b> no toca nada, vas bien.",
          "<b>Báscula quieta porque te mueves menos:</b> si tus pasos cayeron 15 % o más, te pide recuperarlos antes "
          "de quitarte comida. 3-4 mil pasos valen lo mismo que el ajuste más chico.",
          "<b>Tu gasto real:</b> con 5 días bien anotados de cada 14, cruza lo que comes con lo que cambia tu peso. Si la "
          "báscula no se mueve porque comes 300 kcal o más fuera de tu meta, te pide cumplirla en vez de cambiarla.",
      ]),
      P("¿Grasa o músculo?", "h2"),
      P("Cruza tu peso y tu cintura con tu fuerza de las últimas 3 semanas y tu proteína de las últimas 2:", "junto"),
      tabla([
          ["Lo que pasa", "Lo que significa"],
          ["Bajas de peso y tu fuerza se mantiene", "Es grasa. Vas bien."],
          ["Bajas de peso y tu fuerza cae un poco (~3 %)", "Atención."],
          ["Bajas de peso y tu fuerza cae ~8 %", "Puede ser músculo: te dice qué hacer (kcal, proteína)."],
          ["Tu fuerza cae sin bajar de peso", "Cansancio, no la dieta."],
      ], [8.7 * cm, 8.7 * cm]),
      P("6. El motor de menú", "h1"),
      P("Cada día prueba todas las combinaciones de desayuno × comida × cena × tamaño de porción × colación "
        "(hasta un millón al día, de un recetario de más de 1,400 recetas) y se queda con la que mejor equilibra "
        "<b>precio y variedad</b> entre las que cumplen:"),
      lista([
          "tus calorías del día (±5 %) y tu proteína mínima;",
          "las reglas de tu dieta (mexicana, DASH, mediterránea, vegetariana, flexitariana, baja en carbohidratos "
          "o control de glucosa) y de tu estrategia (músculo: proteína en cada comida; saciedad: fibra y volumen);",
          "lo que marcaste como \"no me gusta\".",
      ]),
      P("El menú <b>recuerda las últimas 8 semanas</b>: lo que acabas de comer no vuelve a salir hasta que pasan varias, y en la "
        "misma semana no repite el platillo (tacos, crema, chilaquiles) aunque cambie un ingrediente. La excepción son tus "
        "<b>favoritos</b>: esos sí se repiten, con un tope por semana, y lo que se les parece sale más."),
      P("Abrir un ingrediente nuevo \"cuesta\" lo que se echaría a perder del paquete, así que junta en la semana lo que comparte "
        "ingredientes. Los precios son los de las tiendas donde compras, y si pones un presupuesto lo compara con lo que "
        "de verdad gastas: lo que pagas en la caja menos lo que te queda en la despensa. La comida se cocina para 2 días."),
      P("Puedes pedirle que use primero lo que ya tienes en el refri y reservar comidas libres: lo demás de ese día se ajusta. "
        "Si aceptas un cambio de calorías a media semana, conserva tus recetas y solo cambia las porciones."),
      P("7. El reloj", "h1"),
      P("Cada 1-2 semanas exportas tus datos de Apple Salud y los importas en la app (Historial, Tu reloj). El archivo se "
        "lee en tu teléfono y solo suben totales por día: nunca el pulso minuto a minuto. El motor los usa así:"),
      tabla([
          ["Dato", "Para qué", "Cuándo cuenta"],
          ["<b>Sueño</b>", "Noche mala: suma a los días malos que adelantan la descarga.", "Menos de 5 h en una noche completa"],
          ["<b>Pulso al dormir</b>", "Noche mala: la señal clásica de fatiga o de que te estás enfermando.",
           "5 o más latidos sobre tu base de las últimas 4 semanas"],
          ["<b>HRV</b>", "Noche mala: los latidos varían menos cuando aún no te recuperas.", "Por debajo de tu rango de 4 semanas"],
          ["<b>Entrenos de Fuerza</b>", "Cuánto duran de verdad tus sesiones, y los días que entrenaste sin anotarlo.",
           "3 o más sesiones para calibrar el tiempo"],
          ["<b>Pasos</b>", "Explican por qué se frena la báscula, antes de bajar calorías.", "Caída de 15 % contra las 3 semanas previas"],
          ["<b>Peso</b>", "Llena los días en que no te pesaste en Nutri.", "Solo si ese día no anotaste peso"],
      ], [3.4 * cm, 8.4 * cm, 5.6 * cm]), Spacer(1, 4),
      P("Las noches de menos de 3 h no cuentan: casi siempre es que no traías el reloj puesto. Las calorías del reloj no se "
        "usan, porque se equivocan 20-40 %.", "pequeno"),
      P("8. Tu semana y tu sesión de hoy (en tu teléfono)", "h1"),
      P("Cuando mueves un día (o usas \"Con mañana\"), la app reacomoda el resto para que ningún músculo se "
        "vuelva a cargar antes de recuperarse:"),
      lista([
          "Calcula la carga de cada sesión por músculo: el principal cuenta sus series y los secundarios la mitad.",
          "Un músculo necesita ~72 h si es grande (pecho, dorsales, cuádriceps, isquios, glúteos, lumbar) y ~48 h "
          "si es chico. Volver a cargarlo antes suma un \"choque\", que pesa el doble si es al día siguiente.",
          "Prueba <b>todos</b> los órdenes posibles de las sesiones que quedan (hasta 120) y elige el de menos "
          "choque. Mover una sesión cuesta un poco, para no revolverte la semana sin necesidad.",
          "Nutri cambia las calorías de esos días y el recordatorio sigue tu nuevo orden.",
      ]),
      P("Y al empezar la sesión puedes ajustarla sin tocar tu plan:", "junto"),
      lista([
          "<b>¿Tienes 45 o 30 min?</b> Quita el cardio, junta músculos contrarios en superserie y luego quita el accesorio que "
          "menos aporta por minuto. Lo pesado (Bloque A) se queda.",
          "<b>¿Sin energía o dormiste mal?</b> ~5 % menos de peso y nada al fallo.",
          "<b>Back-off:</b> al terminar tu Top Set, calcula su peso con las reps y el RPE que de verdad hiciste.",
      ])]

# ── 9. Seguridad y dónde corre ─────────────────────────────────────────────────
H += [P("9. Lo que nunca se rompe", "h1"),
      P("Cada vez que se sube un cambio, GitHub corre 6 grupos de pruebas antes de publicar nada. Si una falla, "
        "no se publica:", "junto"),
      tabla([
          ["Prueba", "Qué revisa"],
          ["Motor", "Las reglas una por una (68 secciones): ciclo, reingreso, pesos, volumen, nutrición, reloj, nube..."],
          ["Menú", "Calorías, proteína, dietas, variedad y presupuesto."],
          ["Funcional", "El dashboard, la demo y los estilos de las apps."],
          ["Calidad del plan", "35 casos: generación del plan, progresión, ciclo, descargas y casos límite."],
          ["Simulación", "Atletas virtuales que entrenan 20 semanas: que el motor entrene bien, no solo que cumpla reglas."],
          ["Barrido", "23,040 semanas: todos los enfoques × splits × duraciones × semanas del ciclo."],
      ], [3.4 * cm, 14 * cm]),
      Spacer(1, 6),
      P("Reglas que el barrido comprueba en cada una de esas semanas:"),
      lista([
          "nada al fallo en S1-S2, en la descarga ni en el reingreso;",
          "el peso libre (barra, mancuernas) nunca va al fallo muscular;",
          "nunca el mismo ejercicio en dos bloques del mismo día;",
          "la sesión cabe en tu duración;",
          "ningún salto de carga de más de 30 % en una semana.",
      ]),
      P("10. Dónde corre y cuándo", "h1"),
      tabla([
          ["Lugar", "Qué hace"],
          ["<b>Tu teléfono</b>", "Registras y ves tu plan, importas el reloj y acomodas la semana."],
          ["<b>InfinityFree</b>", "Las apps, la API y la base de datos."],
          ["<b>GitHub (la nube)</b>", "El motor, cada hora: la rutina desde el domingo a las 22:00, tus datos y el recordatorio de "
           "las 6 de la tarde. Cada corrida hace lo que falte, así que si una falla, la siguiente se pone al corriente."],
          ["<b>Google Apps Script</b>", "El despertador: le pide a GitHub que corra el motor, porque los horarios de GitHub llegan "
           "horas tarde."],
          ["<b>Tu laptop</b>", "El dashboard, donde cambias tu configuración. Y el respaldo: si la nube no subió tu semana, la genera."],
      ], [4 * cm, 13.4 * cm]),
      P("Todo es gratis. Antes de generar una rutina, la nube y la laptop revisan si ya está, así que nunca se pisan. Tu "
        "configuración es la misma en los dos lados.", "pequeno"),
      Spacer(1, 8),
      caja("<b>Lo que más ayuda al motor:</b> anotar el RPE real de cada serie, contestar la encuesta al empezar y "
           "terminar, pesarte varias veces por semana, registrar tu proteína y dormir con el reloj puesto.",
           fondo=AVISO, borde=AVISO_BORDE)]

doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=2.1 * cm, rightMargin=2.1 * cm,
                        topMargin=1.8 * cm, bottomMargin=2 * cm,
                        title="Cómo funcionan los motores de GymTracker", author="GymTracker")
doc.build(H, onFirstPage=pie, onLaterPages=pie)
print("ok", SALIDA)
