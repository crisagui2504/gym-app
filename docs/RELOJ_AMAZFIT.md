# El reloj en el motor (Amazfit → Zepp → Apple Salud)

Desde el **25 de noviembre de 2026**, los datos del reloj (un Amazfit Active Max) entran al motor: el sueño, el pulso nocturno, los pasos, el peso y los entrenos. iPhone no deja que un servidor lea Salud solo, así que el camino tiene un paso manual: exportar los datos de Salud cada 1–2 semanas e importarlos en la app.

```
Amazfit ──► app Zepp ──► Apple Salud ──(exportar .zip, a mano)──► GymTracker en el iPhone
                                                                   │ lee el .zip AQUÍ y resume por día
                                                                   ▼
                                    InfinityFree (MySQL: reloj_dias, reloj_entrenos)
                                                                   │
                                                                   ▼
                           motor (reloj.py): recuperación · duración real · entrenos sin anotar
                                             pasos → check-in de Nutri · peso → Nutri
```

---

## 1. Cómo usarlo

### Una sola vez: conectar Zepp con Salud

1. En la app **Zepp**: Perfil → Agregar cuentas → **Apple Health**. Activa sueño, frecuencia cardiaca, pasos y entrenamientos, y acepta los permisos de iOS.
2. Abre Zepp para que sincronice. En la app **Salud** revisa que aparezcan los datos con la fuente "Zepp".

### Cada 1–2 semanas: importar

1. En **Salud**: toca tu foto (arriba a la derecha) → **Exportar todos los datos de salud** → **Guardar en Archivos**. Tarda un poco: es un `.zip` grande.
2. En **GymTracker**: barra de abajo → **Historial** → sección **⌚ Tu reloj** → **Importar de Salud (.zip)** → elige el `.zip` que guardaste.
3. La app muestra "Leyendo… N %", luego "Subiendo…" y al final "✓ Listo".

La sección muestra un resumen de la última importación: la fecha, las noches completas, el sueño y el pulso nocturno promedio, los pasos por día y los entrenos.

Si el `.zip` lo descomprimiste en Archivos, también puedes elegir el `exportar.xml` suelto.

### Para sacarle más provecho

- **Usa el reloj al dormir** y abre Zepp en la mañana para que sincronice. Una noche con el reloj puesto solo un rato (menos de 3 h registradas) no cuenta.
- **Inicia un entreno de Fuerza en el reloj** al llegar al gym y **finalízalo al salir**. Con eso el motor aprende cuánto duran de verdad tus sesiones. No hace falta marcar cada set: el motor no usa los sets del reloj, solo el inicio y el fin.
- **Las calorías del reloj no se usan** (sección 4).

---

## 2. Qué se lee y qué sube

La exportación de Salud es un `.zip` de cientos de MB (el del 25 de noviembre tenía un `exportar.xml` de 200 MB) con el pulso minuto a minuto. **El archivo nunca sale del teléfono.** `app/src/app/salud.ts` lo lee ahí mismo, en streaming: no lo carga entero en memoria.
- **Descompresión:** busca el XML en el directorio central del `.zip` (ignora `export_cda.xml`, rutas y ECG) y lo descomprime con `DecompressionStream`.
- **Lectura:** lo recorre línea por línea, porque cada registro de Salud viene en su propia línea.
- **Requisito:** iOS 16.4 o más nuevo.

Solo mira los **últimos 120 días** y solo sube **totales por día**:

| Dato | Cómo se calcula |
|---|---|
| **Sueño** (`sueno_min`) | Se unen las etapas (ligero, profundo, REM y "dormido") de cada fuente sin contar doble lo que se encima. "En cama" y "despierto" no cuentan. **La noche cuenta para el día en que despiertas:** un tramo pertenece al día de su hora de fin + 6 h. Si el reloj y el teléfono registran la misma noche, gana la fuente con más minutos; sumarlas la contaría doble |
| **Pulso nocturno** (`pulso_noche`) | **Percentil 10** del pulso medido *dentro* de los tramos dormido, con al menos 20 lecturas. El mínimo suelto es ruido del sensor, y una siesta no mete el pulso de cuando estabas despierto. Se ignoran las lecturas de 13:00 a 18:00 |
| **Pulso en reposo** (`pulso_reposo`) | El `RestingHeartRate` de Salud, si el reloj lo manda |
| **HRV** (`hrv`) | Promedio del día del SDNN (ms), si lo hay |
| **Pasos** (`pasos`) | Suma del día **de la fuente con más pasos**: el teléfono y el reloj cuentan los mismos pasos |
| **Peso** (`peso`) | El último pesaje del día, convertido a kg si venía en libras |
| **Entrenos** | Inicio y fin (hora local), tipo (`TraditionalStrengthTraining`, `Elliptical`, `Basketball`…), minutos y pulso promedio |

El nombre de la fuente (que puede llevar tu nombre, como "Apple Watch de…") **no se sube**. Leer tu exportación real (200 MB) tarda ~1 s en la PC; en el iPhone, unos segundos.

En el servidor (`guardar_reloj.php`), cada día y cada entreno se **sobrescriben**, así que reimportar es seguro. Un dato que falte en el envío nuevo conserva el que ya había. Los valores fuera de rango (por ejemplo, un pulso de 300) se descartan, y se rechazan los envíos de más de 400 días o 400 entrenos.

---

## 3. Cómo lo usa el motor (`python-engine/reloj.py`)

### 3.1 Recuperación: noches malas

Antes solo contaban como "día malo" las respuestas de la encuesta de la app ("sin energía" o "dormí mal"). Ahora el reloj también suma (`reloj.dias_malos`):

| Regla | Umbral | Por qué |
|---|---|---|
| Noche corta | Noche **completa** (3 h o más registradas) de **menos de 5 h** | Una sola noche así ya afecta el rendimiento |
| Pulso nocturno alto | **5+ lpm por encima de tu base**. La base es la mediana de tus noches completas de las 4 semanas previas a la semana evaluada; hacen falta al menos 7 | El pulso en reposo que sube sobre tu propia base es la señal clásica de fatiga acumulada o de una enfermedad que empieza (Buchheit 2014; Radin et al. 2020) |
| Pulso en reposo alto | **5+ lpm sobre tu base**, solo si ese día no hay pulso nocturno | Es el respaldo cuando el reloj solo manda el pulso en reposo |
| HRV baja | Por debajo de tu rango normal: la mediana de 28 días menos lo que sea mayor entre 8 ms, 15 % o 0.75 veces tu variación habitual. Hacen falta 7 días | La HRV cambia mucho entre personas: lo que informa es salirte de **tu** rango, no un número fijo (Plews et al. 2013) |
| Noche incompleta | Menos de 3 h registradas → **no cuenta**, ni su sueño ni su pulso | Casi siempre es el reloj sin usar toda la noche |

- La encuesta y el reloj **se suman**, y un mismo día cuenta **una vez** aunque lo marquen los dos.
- Con **3 días malos** en la semana se adelanta la descarga (solo en S2–S4 y fuera del reingreso). Con 2, solo hay aviso. Es la misma regla de antes (Saw et al. 2016).
- **¿Por qué 5 h y no 6?** Mucha gente duerme entre 5.5 y 6.5 h de forma habitual. Con un umbral de 6 h casi todas sus semanas adelantarían la descarga, y lo que hace falta ahí es dormir más, no descansar del gym cada semana.
- En vez de eso hay un **aviso de sueño**: si tu promedio de la semana (3+ noches completas) baja de **7 h** (consenso AASM/SRS, Watson et al. 2015), el motor te lo dice. En déficit, dormir 5.5 h en vez de 8.5 h hizo perder 55 % menos grasa y 60 % más masa magra con la misma dieta (Nedeltcheva et al. 2010).

### 3.2 Duración real de la sesión

El motor estima cuánto dura cada sesión para recortarla o rellenarla a tu duración (80 min): 45 s de trabajo más el descanso por serie, 10 min de calentamiento y 1 min por cambio de ejercicio. Con el reloj compara esa estimación contra la realidad (`reloj.ritmo_sesiones`):

- **Toma** los entrenos de Fuerza del reloj de las **últimas 6 semanas** en días con **6+ series anotadas** en la app.
- **Para cada uno calcula** `minutos reales ÷ minutos que el motor habría estimado para esas series`.
- **Ignora** las sesiones absurdas (cociente fuera de 0.6–1.8, por ejemplo el reloj olvidado prendido).
- **Con 3+ sesiones válidas** usa la mediana, con tope de **−20 % / +30 %** y en pasos de 5 %.
- **Así se aplica:** si tardas 25 % más, una sesión de 80 min se arma como si cupieran 64 minutos estimados (recorta más); si tardas menos, cabe más (rellena).
- **El básquet y el cardio no calibran** la duración de las pesas.

### 3.3 Entrenos sin anotar

Si el reloj registró **Fuerza de 20 min o más** un día en que la app no tiene ninguna serie, el motor avisa: ese entreno no cuenta para tu progreso hasta que lo guardes.

### 3.4 Deporte

Los partidos, carreras, HIIT y demás que el reloj registre (25 min o más) salen en el aviso del domingo y en el dashboard. No cambian tu plan.

### 3.5 Lo que te llega al teléfono

Después de subir la semana, si hay algo que decir, llega una notificación **"⌚ Lo que vio tu reloj"**. Resume tu sueño promedio, las noches malas que contaron, el ritmo real de tus sesiones y los entrenos sin anotar.

### 3.6 Pasos → check-in de Nutri

El check-in semanal ajusta tus calorías según la tendencia de tu peso. En déficit, lo que más cae sin que te des cuenta es la actividad fuera del gym (NEAT; Rosenbaum & Leibel 2010). Por eso (`nutricion.evaluar`, con `reloj.pasos_semana`):

- **Cuándo actúa:** si tocaría **bajar** calorías (la báscula se frenó) y tus pasos de los últimos 7 días cayeron **15 % o más** contra las 3 semanas previas (con al menos 4 días con pasos esta semana y 8 antes).
- **Qué hace:** el check-in pasa al estado **`pasos`**, "recupera tus pasos antes de bajar calorías", y **no recorta kcal**. 3–4 mil pasos valen lo mismo que el ajuste mínimo de 100–150 kcal.
- **Cuándo no frena nada:** si toca subir calorías.
- **Dónde lo ves:** Nutri muestra una tarjeta **"👟 Tus pasos"** con el promedio de la semana contra las 3 anteriores. El dashboard y el aviso del domingo usan la misma evaluación.

### 3.7 Peso del reloj → Nutri

Los pesajes de Zepp pasan a Nutri **solo en días sin pesaje tuyo** (el que anotas siempre manda) y de los **últimos 30 días** (`reloj.pasar_pesos`, en cada refresco de datos).

### 3.8 Dónde verlo

Dashboard → **Fatiga (RPE)** → **Recuperación según tu reloj**: sueño, pulso, HRV y pasos de la semana contra tu base, las noches malas que cuentan y tu deporte. Avisa si la última importación tiene 8 días o más.

---

## 4. Lo que no se usa

- **Las calorías del reloj:** los relojes se equivocan 20–40 % en gasto energético (Shcherbina et al. 2017).
- **SpO₂ y respiración:** casi no sirven para entrenar.
- **Los puntajes de Zepp** (PAI, preparación, calificación del sueño): no vienen en la exportación de Salud.

---

## 5. Si algo falla

| Mensaje | Qué pasa | Qué hacer |
|---|---|---|
| "La exportación no trae datos de los últimos 4 meses" | Zepp no está mandando a Salud | Revisa la conexión de Zepp con Apple Health (sección 1) |
| "Tu iPhone necesita iOS 16.4 o más nuevo" | El navegador no puede descomprimir el `.zip` | Actualiza iOS |
| "El archivo no es un .zip válido" / "El .zip no trae la exportación de Salud" | Elegiste otro archivo | Elige el `.zip` de "Exportar todos los datos de salud" |
| "Se leyó bien, pero no se pudo subir" | Sin red o el servidor no respondió | Vuelve a intentarlo; reimportar es seguro |
| El motor no usa tu sueño o tu pulso | La última importación es vieja, o las noches son incompletas | Importa de nuevo. La regla del pulso necesita ~2 semanas de noches completas para tener base |
| No se calibra la duración | Faltan sesiones con entreno de Fuerza en el reloj **y** series anotadas el mismo día | Inicia y finaliza el entreno de Fuerza en el reloj; hacen falta 3 sesiones |

---

## 6. Archivos y pruebas

| Archivo | Para qué |
|---|---|
| `app/src/app/salud.ts` | Lector del `.zip` y resumen por día (en el teléfono) |
| `app/src/app/app.component.ts/.html` | Sección **⌚ Tu reloj** del Historial |
| `infinityfree/api/reloj_tabla.php`, `guardar_reloj.php`, `get_reloj.php` | Tablas `reloj_dias` y `reloj_entrenos` |
| `python-engine/reloj.py` | Noches malas, aviso de sueño, ritmo real, entrenos sin anotar, pasos, pesos y la notificación |
| `python-engine/planificar.py` | `decidir_semana(reloj=...)` y `generar_filas(ritmo=...)` |
| `python-engine/nutricion.py` | Estado `pasos` del check-in |
| `python-engine/exportar_local.py` | Baja el reloj a `reloj_dias.csv` / `reloj_entrenos.csv` (ignorados por git) y pasa los pesos a Nutri |
| `app/nutri/checkin.component.ts` | Tarjeta "👟 Tus pasos" |

**Pruebas:**
- **`app/tests/salud.test.ts`** (corre en el CI), con un `.zip` sintético armado en la prueba:
  - etapas unidas sin contar doble, reloj contra teléfono y el percentil del pulso con lecturas basura;
  - pasos sin sumar fuentes y peso en libras;
  - entrenos de varias líneas y de una sola, y que no se lea `export_cda.xml`;
  - el `.xml` suelto y los errores claros.
- **`python-engine/tests/test_motor.py` §66:** HRV, pulso en reposo y deporte.
- **`python-engine/tests/test_motor.py` §61:**
  - noche corta, noche incompleta y pulso alto contra la base;
  - encuesta + reloj sin contar doble y el aviso de sueño;
  - ritmo real con tope y sesiones absurdas, y el básquet fuera;
  - entrenos sin anotar y la notificación;
  - pasos → estado `pasos`, y el peso solo en días sin pesaje.

**Privacidad:** los datos de salud son personales. Nunca se copian al repo: las pruebas usan datos sintéticos y los CSV locales del reloj están en `.gitignore`.

Historial de cambios: tanda **CT** de [`CAMBIOS_EVIDENCIA.md`](CAMBIOS_EVIDENCIA.md).
