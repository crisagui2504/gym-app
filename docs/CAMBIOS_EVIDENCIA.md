# Historial de cambios y su evidencia

Cada cambio del proyecto, con el problema que resolvió, los estudios en que se apoya y cómo se verificó. Va en orden: **lo más nuevo está al final**, antes de las referencias.

> Cada sección describe cómo quedó el sistema **en su fecha**; algunas cosas cambiaron después. Para saber cómo funciona hoy: [README](../README.md), [cómo funcionan los motores (PDF)](Como_funcionan_los_motores.pdf) y la [documentación técnica](../DOCUMENTACION.md).

**Para encontrar algo por tema:**

| Tema | Secciones |
|---|---|
| Ciclo, descargas y regreso tras una pausa | [B](#b-deload-reactivo-global-planificarpy--fatiga_global) · [AQ](#aq-periodización-ondulante-entre-mesociclos) · [AT](#at-deload-de-reingreso-tras-interrupción-el-más-útil) · [BG](#bg-descanso-real-en-el-calendario--reinicio-de-mesociclo-2026-09-23) · [BI](#bi-el-reingreso-era-un-acantilado-no-una-rampa-2026-09-23) · [CS](#cs-ppl-de-6-días-sin-básquet-sesiones-de-80-min-y-reingreso-con-todas-las-series-2026-11-25) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) · [CY](#cy-el-motor-aprende-cuántas-series-te-funcionan-y-el-mesociclo-se-reinicia-desde-el-dashboard-2026-12-14) |
| Cuánto peso: RPE, 1RM estimado y progresión | [BJ](#bj-la-prescripción-contradecía-al-filtro-de-progresión-2026-09-23) · [BO](#bo-peso-de-partida-estimado-para-ejercicios-sin-historial-2026-10-08) · [BT](#bt-el-entrenador-modelo-de-fuerza-por-ejercicio-y-atleta-virtual-2026-10-09) · [CJ](#cj-auditoría-científica-del-plan-y-correcciones-del-motor-2026-10-19) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) |
| Qué ejercicios y cuántas series | [AB](#ab-taxonomía-de-submúsculos-con-ponderación-ejercicios_dbpy) · [AC](#ac-selección-por-ganancia-marginal-anti-redundancia) · [AH](#ah-tope-de-ejercicios-compuestos-por-región-y-sesión) · [AY](#ay-top-3-por-submúsculo-y-el-criterio-de-selección-posición-elongada) · [BE](#be-el-bloque-c-no-tenía-ninguna-protección-de-sobrecarga) · [BL](#bl-split-de-5-dias-y-el-tope-semanal-de-repeticion-2026-10-08) · [CS](#cs-ppl-de-6-días-sin-básquet-sesiones-de-80-min-y-reingreso-con-todas-las-series-2026-11-25) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) · [CY](#cy-el-motor-aprende-cuántas-series-te-funcionan-y-el-mesociclo-se-reinicia-desde-el-dashboard-2026-12-14) |
| Reloj Amazfit y bienestar | [BU](#bu-resumen-entreno-a-prueba-de-cierres-bienestar-usar-siempre-y-despliegue-automático-2026-10-09) · [CT](#ct-el-reloj-entra-al-motor-y-la-barra-de-abajo-deja-de-trabarse-2026-11-25) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) |
| Nutrición y menú | [BX](#bx-nutrición-fase-1-proteína-del-día-y-calorías-adaptativas-2026-10-10) · [BY](#by-nutrición-fase-2-menú-semanal-barato-con-comida-mexicana-2026-10-10) · [BZ](#bz-nutrición-fase-3-calorías-según-el-día-y-lo-comí-2026-10-10) · [CB](#cb-nutrición-fase-5-presupuesto-familia-y-nutrientes-clave-2026-10-10) · [CD](#cd-menú-de-50-opciones-por-tiempo-dietas-dash-y-mediterránea-más-proteína-o-carbohidratos-2026-10-10) · [CF](#cf-estrategias-para-ganar-músculo-recomposición-o-perder-grasa-2026-10-10) · [CP](#cp-nutri-lista-del-súper-con-productos-reales-comida-para-2-días-y-70-colaciones-2026-11-02) · [CR](#cr-paso-a-paso-65-recetas-nuevas-y-4-dietas-más-2026-11-02) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) |
| Nutri | [CL](#cl-app-hermana-de-nutrición-crisrodrigoinfinityfreeio-2026-11-02) · [CM](#cm-nutri-fase-2-la-app-de-nutrición-es-la-fuente-única-2026-11-02) · [CN](#cn-nutri-fase-3-diseño-nuevo-y-calorías-y-macros-por-comida-2026-11-02) · [CO](#co-nutri-fase-4-check-in-semanal-con-aplicar-desde-la-app-2026-11-02) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) |
| App en el iPhone | [Q](#q-pwa--app-instalable) · [BV](#bv-modo-demo-oculto-app-y-dashboard-y-barra-flotante-en-ios-26-2026-10-09) · [CG](#cg-mi-semana-mover-cualquier-día-y-acomodar-lo-demás-por-recuperación-2026-10-19) · [DD](#dd-mover-un-día-también-acomoda-los-accesorios-2026-12-22) · [CH](#ch-actualizar-la-app-instalada-en-inicio-2026-10-19) · [CT](#ct-el-reloj-entra-al-motor-y-la-barra-de-abajo-deja-de-trabarse-2026-11-25) · [CX](#cx-el-motor-más-preciso-y-la-sesión-y-el-menú-se-ajustan-a-tu-día-2026-12-14) |
| Dónde corre: VM, nube y laptop | [BR](#br-servidor-dual-vm-de-azure-principal--pc-local-de-respaldo-2026-10-08) · [CU](#cu-el-motor-en-github-actions-mientras-no-hay-vm-2026-12-07) · [CV](#cv-la-nube-se-pone-al-corriente-aunque-github-llegue-tarde-2026-12-14) · [CW](#cw-la-laptop-y-la-nube-comparten-la-config-y-limpieza-de-la-documentación-2026-12-14) |

Las secciones 1 a 9 son la primera revisión, de julio de 2026: contrastó los enfoques, los splits, la progresión, el ciclo y los descansos con la literatura de 2016 a 2025.

---

## Resumen de veredicto

La arquitectura del sistema ya estaba bien fundamentada (frecuencia 2×/semana
por patrón, doble progresión regulada por RPE, deload programado + reactivo,
prioridad muscular al inicio de la sesión, macros por objetivo). Los problemas
encontrados iban casi todos en la misma dirección: **exceso de agresividad**
(demasiado fallo, PR forzado por calendario, descansos cortos) que generaba
fatiga innecesaria y, en dos casos, bloqueaba la propia sobrecarga progresiva
del sistema.

---

## 1. El fallo prescrito bloqueaba la progresión (crítico)

**Problema.** El plan ordena fallo en la última serie (AMRAP en Bloque B,
Rest-Pause/Drop en Bloque C), pero la regla de progresión de esos bloques solo
subía el peso si el **RPE promedio de la sesión** era ≤ 8. La serie al fallo
(RPE 10) arrastraba el promedio por encima de 8 → **los bloques B y C nunca
progresaban en carga, por diseño**.

**Arreglo** (`planificar.py · ultimas_y_records`):
- Se calcula el **RPE de trabajo**: si la última serie fue prescrita al fallo
  (AMRAP / Rest-Pause / Drop), se excluye del promedio. Ese RPE 10 es
  intencional y no informa sobre la carga de las series de trabajo.

**Arreglo relacionado** (`planificar.py · _familia`):
- El historial ahora se agrupa por **familia de técnica** (top set / back-off /
  volumen) en lugar del texto exacto. Antes, cuando la técnica rotaba
  (Tradicional ↔ AMRAP ↔ Drop Set), el motor "perdía" el historial del
  ejercicio y reiniciaba la progresión.

## 2. La semana pico (S4) forzaba un PR por calendario (riesgo de lesión)

**Problema.** En S4 el motor imponía `peso = max(progresión, mejor_del_mes +
microcarga)` sin condición alguna — incluso pisando el caso en que la semana
anterior no se llegó ni al mínimo de reps (donde la regla ya había bajado el
peso 5%). Un intento de PR con fatiga acumulada y rendimiento en caída es la
receta clásica de lesión, especialmente con top sets de 1–3 reps (Fuerza Pura).

**Arreglo** (`planificar.py · peso_top_set`): el intento de superar el mejor
del mes en S4 solo se prescribe si la última sesión **completó el rango de
reps con RPE ≤ 8**. La progresión se gana con rendimiento, no se impone con
fecha. La nota de S4 en la app ahora lo dice explícitamente.

## 3. Exceso de trabajo al fallo crónico

**Evidencia.** Los meta-análisis recientes (Refalo 2023; Robinson 2024; Grgic
2022) muestran que entrenar a 1–3 repeticiones en reserva (RIR) produce una
hipertrofia comparable al fallo con bastante menos fatiga y mejor recuperación
entre sesiones — más relevante aún en déficit calórico (Recomposición y
Definición).

**Arreglo** (`generador.py · _dia_pesas`): el fallo ahora está **periodizado
dentro del mesociclo**:

| Semana | Bloque B | Bloque C (aislamientos) |
|---|---|---|
| S1 | Tradicional, RIR 1–2 | Tradicional, RIR 1–2 |
| S2 (rotación) | Tradicional, RIR 1–2 (estímulo nuevo) | Tradicional, RIR 1–2 |
| S3–S4 | Técnica de intensidad (AMRAP/Drop) en la última serie | Rest-Pause/Drop **solo en la última serie** |
| S5 deload | Tradicional, RIR 3–4 (cero fallo) | (el Bloque C no se hace) |

Además el deload S5 ahora **sustituye activamente** cualquier técnica de fallo
por trabajo tradicional a RIR 3–4 (`planificar.py · generar_filas`): antes la
app mostraba "AMRAP" también en la semana de recuperación.

## 4. Descansos de 90 s en compuestos del Bloque B

**Evidencia.** Con 90 s entre series de multiarticulares se pierden reps en
las series siguientes y con ello volumen efectivo; ≥ 2 min produce más
hipertrofia (Schoenfeld 2016 y metas posteriores).

**Arreglo** (`enfoques.py · DESC`): `volumen: 90 → 120` s. Se mantienen 180 s
(Top Set), 120 s (Back-off), 90 s (aislamientos), 60 s (superserie
antagonista). Se alineó también la app (`entreno-data.ts ·
descansoPorTecnica`) y la plantilla de referencia (`plan_template.py`).

## 5. El pecho quedaba en ~6 series/semana (Upper/Lower)

**Problema.** En el split por defecto, el pecho solo aparecía en el Bloque B
(3 series × 2 días de torso) y el Bloque C de torso no incluía ningún
aislamiento de pecho. La relación dosis-respuesta (Schoenfeld 2017; Pelland
2024) sitúa el rango productivo en ~10–20 series/músculo/semana.

**Arreglo** (`enfoques.py · SPLITS`): los dos días de torso agregan un
aislamiento de empuje horizontal al Bloque C (pec deck / aperturas / cruce de
poleas) → pecho pasa a ~10 series directas/semana.

## 6. El Full Body rompía la regla de frecuencia 2×

**Problema.** El código promete "cada patrón 2×/semana", pero en el split
Full Body el empuje vertical, el tirón vertical y el dominante de cadera
quedaban 1×/semana.

**Arreglo** (`enfoques.py · full_body`): cada día pasa a 2 patrones en A + 2
en B (12 huecos), de modo que **los 6 patrones fundamentales quedan
exactamente 2×/semana**. Verificado por prueba automática.

## 7. Doble progresión estricta

**Problema.** El Top Set subía peso incluso a mitad del rango de reps (p. ej.
6 de un rango 6–8) si el RPE era ≤ 8, lo que producía "dientes de sierra"
(subir peso → caer bajo el mínimo → −5% → repetir).

**Arreglo** (`planificar.py · peso_top_set`): dentro del rango se mantiene el
peso y se progresa en reps; la carga solo sube al **completar** el rango. Es
la doble progresión canónica.

## 8. Bugs de programación con efecto en el entrenamiento

- **Superserie rota en Definición** (`generador.py`): con `n_ejercicios_c = 2`
  el tríceps se recortaba por cupo y el bíceps quedaba etiquetado "Superserie
  con tríceps" sin pareja. La pareja bíceps+tríceps ahora cuenta como **un
  solo movimiento** (comparten los 60 s de descanso) y no se puede recortar a
  medias.
- **Superserie rota por duración** (`planificar.py · _recortar_duracion`): el
  recorte por tiempo (60/75 min) podía eliminar solo un miembro de la
  superserie. Ahora se recorta como unidad (ambos o ninguno).
- **Récord mensual con NaN** (`planificar.py`): `max() or peso` no funciona
  con NaN (NaN es "truthy"); se sustituyó por `pd.notna()`.

## 9. Ajustes menores de evidencia

- **Peso corporal** (`generador.py · _nota_pc`): dominadas y fondos ahora
  llevan ruta de progresión explícita (superar el rango en todas las series →
  agregar lastre +2.5 kg). Antes no tenían forma de sobrecargar.
- **"Estado del SNC" → "Fatiga percibida"** (`dashboard.py`): un promedio de
  RPE semanal es un buen indicador de fatiga percibida, pero llamarlo estado
  del sistema nervioso central sobrevende lo que mide (la literatura actual
  le baja el tono a la "fatiga del SNC" en hipertrofia). El texto de alerta
  ahora recomienda exactamente lo que hace la S5: misma intensidad, mitad de
  volumen, cero fallo.
- **Ritmo de bulk realista** (`enfoques.py · volumen`): "+0.3–0.5 kg/semana"
  → "+0.2–0.4 kg/semana (~0.25–0.5% del peso corporal)"; más rápido es
  mayormente grasa (Iraki/Helms 2019).
- **Creatina 3–5 g/día** añadida a las guías de macros de los 5 enfoques: es
  el suplemento con mayor evidencia para fuerza e hipertrofia, seguro y
  barato.
- **Proteína en Recomposición**: límite inferior 1.6 → 1.8 g/kg (en déficit
  conviene la mitad alta del rango).
- **Fuerza Pura**: nota explícita de no pasar de RPE 9 en top sets de 1–3
  reps.

## Lo que se revisó y NO se cambió (estaba bien)

- Frecuencia 2×/semana por patrón en Upper/Lower y PPL.
- Estructura de bloques A (Top Set + Back-off 80%) / B (volumen) / C
  (aislamiento) y los rangos de reps por enfoque (6–8 / 8–12 / 12–15;
  Powerbuilding 3–5; Fuerza 1–3).
- Deload S5: misma intensidad, −50% volumen, sin Bloque C — coincide con las
  recomendaciones actuales de descarga.
- Deload reactivo por estancamiento (3 semanas sin subir tonelaje + RPE ≥ 9 →
  −10%).
- Cardio LISS Zona 2 dosificado por objetivo (1–3 días) y core separado.
- Guías de macros por enfoque (rangos de proteína/carbos/grasas y tamaño del
  déficit/superávit son consistentes con la literatura).
- Antebrazos al final y en días no consecutivos; superserie antagonista
  bíceps/tríceps; calentamiento con rampa 50/70/90%.

---

# Segunda tanda — mejoras de seguimiento y autorregulación

> Mismo criterio de evidencia; el foco pasa de "corregir la programación" a
> "cerrar los lazos de retroalimentación" (rendimiento → carga, fatiga →
> deload, báscula → kcal).

## A. "Supera tu marca" en cada tarjeta (`planificar.py · marca_anterior`)

La doble progresión vive de comparar contra la sesión anterior. Ahora las
notas del plan incluyen **"Anterior: X kg × Y @RPE Z"** en Top Sets y bloques
de volumen, así la app muestra en el gimnasio exactamente qué hay que superar.
Las notas se recortan a 255 caracteres (límite del `VARCHAR` en MySQL).

## B. Deload reactivo global (`planificar.py · fatiga_global`)

El dashboard ya avisaba "RPE ≥ 9 sostenido 2+ semanas → adelanta el deload",
pero el motor no actuaba. Ahora `planificar.py` calcula esa misma señal y, si
se dispara, genera la semana como deload (S5) sin esperar al calendario. El
mesociclo continúa normal a la semana siguiente.

## C. Progresión por repeticiones para peso corporal y core

Dominadas, fondos, crunch, elevaciones de piernas…: sin carga externa la única
sobrecarga es hacer más reps. Si el rango se completó con RPE ≤ 8, el rango
objetivo sube (p. ej. 15–20 → 18–23), con tope en 30 reps (después: lastre).
Además `peso_volumen` ya no sugiere cargas absurdas (1.25 kg) en ejercicios de
peso corporal.

## D. Objetivo de RPE visible por serie (app Angular)

Cada serie muestra ahora un chip **"Objetivo: RPE 8–9 · deja 1-2 reps"** (o
"al fallo (RPE 10)" en la última serie de AMRAP/Rest-Pause/Drop). Registrar el
RPE honesto es el combustible de todo el motor; darle el objetivo antes mejora
la calidad del dato (`entreno-data.ts · rpeObjetivoDe`).

## E. Filtro de equipo disponible (`generador.py` + Configuración)

Nueva opción "Equipo que tu gym NO tiene" (barra / mancuernas / poleas /
máquinas): el generador sustituye por alternativas del mismo patrón, con
fallback seguro (nunca deja un patrón vacío). No es fisiología: es adherencia,
la variable que más resultados predice.

## F. Macros en gramos, no en g/kg (dashboard · Configuración)

El sistema ya conocía tu peso corporal, pero te dejaba la multiplicación a ti.
La pestaña Configuración muestra ahora **gramos diarios** de proteína, carbos
y grasas para tu peso y enfoque, más la distribución recomendada de proteína
(3–5 comidas de ~0.4–0.55 g/kg, una peri-entreno; Schoenfeld & Aragon 2018).

## G. Peso corporal con tendencia y semáforo calórico (dashboard, nueva pestaña)

El hueco nutricional más grande: el sistema prescribía déficit/superávit pero
nunca verificaba si funcionaba. La nueva pestaña **"Peso corporal"**:

- registra el peso diario en `peso_corporal.csv` (local, gitignoreado);
- grafica el pesaje crudo y la **media móvil de 7 días** (la que manda);
- calcula la tendencia semanal (%) y la compara con el objetivo del enfoque
  (Recomposición −0.5 a 0 %/sem · Definición −1.0 a −0.5 · Bulk +0.25 a +0.5 ·
  Powerbuilding/Fuerza ±0.25);
- semáforo: dentro del rango → no toques nada; fuera → ajustar ±100–200
  kcal/día y reevaluar en 2 semanas.

Registrar el peso también actualiza `peso_corporal` en la config, así los
macros en gramos y el generador quedan sincronizados.

## Verificación (segunda tanda)

38 comprobaciones automáticas en verde (las 31 previas + marca anterior, cap
de 255, deload reactivo positivo/negativo, subida de rango del core, sin pesos
absurdos en peso corporal, y plan sin barra al excluir equipo). Dashboard:
smoke test del layout completo con las pestañas nuevas. App Angular: build de
producción sin errores.

---

# Tercera tanda — robustez y protección de datos (tester/dev)

## H. Guardado blindado en la app (Angular)

- **Cola offline**: si `guardar_entreno` falla (sin señal en el gym, hosting
  caído), el entreno completo queda en `localStorage` y se **reenvía solo** al
  volver la conexión (evento `online`), al abrir la app, o con el botón
  "Reintentar ahora" del banner de pendientes. Un pendiente por fecha:
  reintentar el mismo día reemplaza, nunca duplica.
- **Anti duplicados**: el botón se deshabilita durante el envío y, tras
  guardar, cambia a "Guardado ✓"; un segundo envío el mismo día pide
  confirmación explícita (protege el historial, que es el combustible del
  motor de progresión).
- **Caché del plan**: la rutina del día se guarda en el teléfono al cargarla;
  si el servidor no responde, la app muestra la última copia y avisa que está
  en modo offline — puedes entrenar normal.

## I. Backups fechados del historial (`exportar_local.py`)

Cada descarga guarda además una copia en `python-engine/backups/historial-AAAA-MM-DD.csv`
(una por día, se conservan las últimas 30). El historial vive en un hosting
gratuito: estas copias locales son el respaldo real de tus datos.

## J. Botón "Recalcular y subir plan" (dashboard · Plan semana)

Corre el motor completo (`planificar.main()`: historial → progresión → subida
a MySQL) desde el navegador, sin terminal. Muestra el resultado y avisa si se
activó el deload reactivo.

## K. Suite de pruebas en el repo

`python-engine/tests/test_motor.py` — 38 comprobaciones automáticas de toda la
lógica de rutinas y progresión. Se corre con
`python tests/test_motor.py` desde `python-engine/`.

---

# Cuarta tanda — "tope de gama": autorregulación fina, e1RM, cintura, PWA

## L. Check-in de readiness pre-sesión (app)

Antes de entrenar, un toque: 😃 Bien / 😐 Normal / 😫 Cansada. En día "Cansada"
la app mantiene el mismo entreno pero cambia todos los objetivos de RPE a
7-8 **sin series al fallo** (RIR 3-4). Es la autorregulación diaria que la
evidencia respalda como mejor modulador sesión a sesión: entrenar suave
siempre gana a no entrenar. La elección persiste el día (localStorage).

## M. e1RM estimado — la fuerza real (dashboard)

Fórmula de Epley (`peso × (1 + reps/30)`, reps limitadas a 15):
- **Progresión**: nueva línea de e1RM junto a peso máximo y tonelaje — detecta
  PRs "invisibles" (mismos kg, más reps).
- **Records**: ahora rankea por e1RM y muestra la serie que lo produjo
  (`62.5 kg (50×8)`), no solo el peso más pesado.

## N. Cintura en la pestaña de peso (dashboard)

Campo opcional de cintura (1-2 veces/semana, a la altura del ombligo). Motivo:
en recomposición la báscula puede quedarse plana mientras pierdes grasa y
ganas músculo — solo el dúo peso+cintura lo distingue de un estancamiento.
El semáforo ahora tiene un **detector de recomposición**: peso plano + cintura
bajando ⇒ "no cambies nada, estás ganando".

## O. Historial en la app + endpoint nuevo

- `infinityfree/api/get_historial.php` (**hay que subirlo por FTP a `api/`**):
  devuelve las series de los últimos N días (JSON, tope 90).
- Botón 📓 en la app: últimas sesiones agrupadas por fecha con la mejor serie
  de cada ejercicio (por e1RM) — tu logbook en el teléfono.

## P. Confeti de PR 🎉 (app)

Al guardar, la app calcula el e1RM de cada ejercicio y lo compara con tu
récord local: si lo rompes, lluvia de confeti + vibración + mensaje con los
PRs. La primera vez solo registra la línea base (sin celebrar aire). La
gamificación de PRs tiene efecto medible en adherencia.

## Q. PWA — app instalable

`manifest.webmanifest` + `icon.svg` + `sw.js` (+3 archivos en el hosting):
- Instalable como ícono en el teléfono (Chrome/Android: "Agregar a pantalla
  de inicio").
- Service worker: navegación red-primero (nunca un shell viejo), estáticos
  caché-primero con refresco en segundo plano; `/api/` jamás se cachea.

## Verificación (cuarta tanda)

Suite completa en verde, smoke del dashboard con datos reales (e1RM, récords,
panel de peso con cintura), build de producción de la app sin errores.

---

# Quinta tanda — cobertura muscular garantizada y selección con intención

> Auditoría: ¿algún músculo queda "desapercibido"? ¿la selección de ejercicios
> y las alternativas son dirigidas o genéricas? Respuesta: había 4 huecos
> reales. Todos cerrados y ahora protegidos por pruebas automáticas.

## R. Hombro posterior y manguito — patrón propio

El Face Pull y el Pec Deck Invertido vivían dentro del patrón "hombro", donde
el generador siempre elegía elevaciones laterales: **el deltoide posterior
nunca aparecía en los planes generados**. Ahora `AISL_HOMBRO_POST` es un
patrón propio, presente cada semana (2.º día de torso en Upper/Lower, días
Pull en PPL, FB B en Full Body), siempre Tradicional a RIR 2-3 — es trabajo de
salud de hombro, jamás al fallo.

## S. Curl femoral — patrón propio en ambos días de pierna

Los curls de isquios vivían en "dominante de cadera", donde perdían contra las
extensiones lumbares: **la flexión de rodilla no aparecía nunca**. El RDL no la
cubre (la cabeza corta del bíceps femoral solo trabaja flexionando la
rodilla). Ahora `AISL_ISQUIOS` va en los dos días de pierna (tumbado un día,
sentado el otro).

## T. Variedad con intención entre días repetidos (Bloque C)

El 2.º día del mismo foco ahora usa el aislamiento alternativo: curl EZ ↔ curl
con mancuernas, extensión con cuerda ↔ con barra, laterales con mancuerna ↔ en
polea, curl femoral tumbado ↔ sentado. Cobertura de cabezas/ángulos distintos
en vez de repetir el estímulo exacto.

## U. El recorte por tiempo ya no "sacrifica" músculos enteros

Dos bugs del recorte por duración:
1. La superserie bíceps+tríceps contaba como 2 ejercicios (cuesta el tiempo de
   1: rondas de 60 s) → **a 60/75 min desaparecía todo el trabajo directo de
   brazos**. Ahora cuenta como 1.
2. El orden del Bloque C ahora ES la prioridad ante el recorte: primero lo que
   nadie más cubre (brazos, curl femoral, pantorrilla), al final lo redundante
   con los compuestos del día (aislamiento de pecho, extensión de cuádriceps).

## V. Alternativas de la app por FUNCIÓN, no por músculo genérico

`alternativasDe` ofrecía "mismo músculo primario": para un press militar
sugería elevaciones laterales o face pulls (no son sustitutos). Ahora cada
ejercicio del catálogo tiene un **grupo funcional** (empuje vertical, tirón
horizontal, bisagra de cadera, curl femoral…) y las alternativas se buscan por
grupo — un press se sustituye con otro press, un remo con otro remo. Si no hay
ninguna del mismo grupo, cae al músculo primario como red de seguridad.

## Volumen resultante (config real: recomposición, U/L, 75 min)

| Día | Ejercicios | Series |
|---|---|---|
| Torso A / Torso Bombeo | 7 | 18 |
| Pierna A / Pierna Bombeo | 6 | 16 |
| Cardio + Core ×2 | 4 | 10 |

Series directas/semana: dorsales 12 · cuádriceps 12 · hombros 10 · isquios 10
· pecho 6 (+aislamiento con sesiones de 90 min) · glúteos 6 · bíceps, tríceps
y gemelos 4 c/u (+ todo el trabajo indirecto de los compuestos). Ningún grupo
en cero; por sesión ningún músculo pasa de ~9 series duras (techo productivo
~8-10/sesión).

## Verificación (quinta tanda)

47 comprobaciones en verde, incluidas las nuevas: hombro posterior y curl
femoral presentes cada semana (U/L y PPL), bíceps distinto entre los dos días
de torso, hombro posterior nunca al fallo, y brazos directos conservados
incluso con recorte a 60 y 75 minutos.

---

# Sexta tanda — orden Push/Piernas/Pull y rotación por mesociclo

## W. PPL en orden Push · Piernas · Pull

A petición del usuario, el split PPL pasa de Push/Pull/Legs a
**Push/Piernas/Pull** (×2, domingo libre): el día de pierna separa las dos
sesiones de torso, de modo que hombros, codos y agarre llegan más recuperados
a cada sesión de empuje/tirón. Los antebrazos siguen anclados a los días de
Pull (miércoles y sábado, no consecutivos).

## X. Rotación de ejercicios por mesociclo (anti-tedio con método)

Cada mesociclo de 5 semanas el generador **rota al siguiente ejercicio
preferido** de cada patrón (press militar → Arnold → militar con barra → …,
con envoltura circular). El algoritmo, los patrones, los bloques y la
progresión no cambian — solo el ejercicio concreto que ocupa cada hueco.

**Fundamento**: la variación de ejercicios produce un desarrollo más uniforme
de la musculatura que repetir siempre el mismo movimiento (Fonseca 2014,
ref. 16), y la adherencia — el mejor predictor de resultados — mejora cuando
el plan no es tedioso. La progresión no se pierde: el historial es por
ejercicio, así que al volver un ejercicio 5 semanas después el motor retoma
su última marca. Verificado con pruebas: los ciclos 0–3 generan selecciones
distintas pero **la cobertura muscular y los patrones son idénticos**.

---

# Séptima tanda — rediseño mobile-first del front (iPhone)

> Auditoría de UX móvil con referencias de las apps mejor valoradas (Hevy,
> Strong) y las guías de iOS. El diagnóstico: el header apilaba 5 controles
> —difíciles de tocar en un iPhone— y la acción más importante (Guardar) estaba
> en la esquina superior derecha, el punto más incómodo para el pulgar.

## Y. Barra de acciones inferior (zona del pulgar)

Las apps líderes ponen las acciones en la mitad inferior de la pantalla, donde
el pulgar alcanza con una mano. Ahora hay una **barra fija al fondo** con los
toggles (Historial, Semana, Tema) y un botón grande **«Guardar entreno»**
(52 px de alto, muy por encima del mínimo de 44 px recomendado por Apple).
Respeta el `safe-area-inset-bottom` del iPhone. El cronómetro de descanso
flota justo encima de ella.

## Z. Barra de progreso de la sesión

Bajo el header, una barra muestra **«N/M series»** completadas con relleno
animado — patrón directo de Hevy. Da orientación (cuánto falta) y motivación;
al llegar al 100 % muestra «¡completo! 🎉».

## AA. Header simplificado + pulido táctil

El header se reduce a marca + día + racha. Se añadió `touch-action:
manipulation` (elimina el zoom por doble toque en iOS), estados `:active` con
micro-escala en los botones, y objetivos táctiles de 52 px. Verificado en
viewport de iPhone (375 × 812) vía dev server: barra fija anclada al fondo,
progreso reactivo al completar series, y cronómetro por encima de la barra.

**Referencias de diseño**: Hevy y Strong (apps de registro mejor valoradas en
la App Store) y las guías de área segura y objetivos táctiles de iOS.

---

# Octava tanda — ponderación por submúsculos y selección anti-redundancia

> Reporte de la usuaria: "hoy me pedía dominadas y el siguiente ejercicio
> jalón al pecho" (mismo dorsal ancho, estímulo casi idéntico) y "jalón
> unilateral con alternativa elevaciones laterales" (absurdo funcional).
> Ambos confirmados en el código y corregidos de raíz.

## AB. Taxonomía de submúsculos con ponderación (`ejercicios_db.py`)

Cada nodo muscular se divide en sus subregiones funcionales (espalda →
dorsal / espalda alta / trapecio superior / lumbar; hombro → anterior /
lateral / posterior; pecho → clavicular / esternal; pierna → cuádriceps /
isquios / glúteo / aductor / gemelo…) y **cada ejercicio declara cuánto
estimula cada una** en series efectivas (1.0 primario · 0.75 fuerte ·
0.5 secundario · 0.25 accesorio), según anatomía funcional y literatura EMG.
Ya no existe "espalda y ya": las dominadas son dorsal 1.0 + espalda alta 0.5
+ bíceps 0.5; un remo es espalda alta 1.0 + dorsal 0.75.

## AC. Selección por ganancia marginal (anti-redundancia)

Los bloques B y C ya no eligen "el preferido del patrón" a ciegas: cada día
lleva un **acumulador de estímulo por submúsculo**, y el candidato elegido es
el que más estímulo aporta donde MENOS se ha acumulado (retornos decrecientes,
la forma matemática de la dosis-respuesta). El peso del músculo objetivo
manda (v²) y los casi-empates los resuelve el orden canónico + rotación del
mesociclo. El Bloque A mantiene selección estable (progresión comparable).

## AD. Tope de saturación por sesión (anti-sobrecarga)

Si añadir un ejercicio dejaría TODOS sus submúsculos primarios por encima de
~10 series efectivas en la sesión, el slot se omite: era volumen basura.
Las simulaciones lo confirmaron: los picos bajaron de 14.0 (cuádriceps y
espalda alta en los combos de Volumen y Fuerza) a ≤12.

## AE. Rediseño de los días Pull/Push del PPL

La causa raíz de "dominadas + jalón": el día Pull llevaba tirón vertical en
el Bloque A **y** en el B. Ahora el B acumula en el patrón con más variedad
interna (remos: espalda alta/dorsal según agarre; presses de pecho: ángulos),
el jalón pesado es top set del segundo día de pull, y en días de Drop Set se
excluye el peso corporal (no se puede bajar −20 % a unas dominadas). Además
los aislamientos del Bloque C **no se repiten en la semana**.

## AF. Fix del clasificador del front ("unilateral" ≠ "lateral")

Las claves se buscaban por subcadena: "jalón **unilateral**" contenía
"lateral" → la app lo clasificaba como hombro y ofrecía elevaciones laterales
como alternativa. Ahora el matching exige **límites de palabra**. Verificado
en navegador: el Jalón Unilateral ofrece "Jalón al Pecho / Dominadas" y su
mapa muscular pinta dorsales/trapecios/bíceps.

## AG. Simulaciones automáticas (el "que no vuelva a pasar")

30 combinaciones (5 enfoques × 3 splits × 2 ciclos) se simulan en cada corrida
de tests: (1) ningún submúsculo supera 12.5 series efectivas por sesión,
(2) ningún submúsculo clave queda sin estímulo semanal, (3) máximo un tirón
vertical y un empuje vertical por día, (4) ningún aislamiento se repite
idéntico en la semana. Los picos reales quedaron en: isquios 12.0,
cuádriceps 11.8, espalda alta 11.5 — dentro del techo útil.

---

# Novena tanda — tope de compuestos por región (no 3 presses el mismo día)

> Observación de la usuaria (validada): su Push B tenía **Press de Banca Barra
> + Press de Banca Mancuernas** en el Bloque B — dos press planos = estímulo
> casi idéntico ("volumen basura", como lo describió su análisis). El sistema
> de submúsculos evitaba la *sobrecarga* (pecho en 10.2, bajo el techo) pero no
> esta *redundancia de variedad*. También se detectó espalda alta en **23
> series efectivas/semana**, por encima del rango productivo (10-20).

## AH. Tope de ejercicios compuestos por región y sesión

Cada región muscular tiene ahora un máximo de compuestos (Bloque A+B) por
sesión, según su tamaño y número de subregiones:

| Región | Tope/sesión | Razón |
|---|---|---|
| Pecho | 2 | Un plano + un inclinado, no tres presses |
| Press de hombro | 1 | No hacen falta dos press verticales |
| Espalda | 3 | Jalón + 2 remos (más subregiones: dorsal / espalda alta) |
| Cuádriceps | 2 | Sentadilla + prensa |
| Cadera | 3 | Glúteo + isquios + aductor |

Si un slot del Bloque B añadiría un compuesto por encima del tope de su
región, se omite (era redundante). Resultado en el Push B real: pasó de
**3 presses de pecho** (incline + 2 flat) a **2** (incline + 1 flat) + hombro
+ laterales + tríceps — exactamente la corrección que pedía el análisis.

## AI. Efecto en el volumen semanal (todo en rango productivo)

| Submúsculo | Antes | Ahora |
|---|---|---|
| Espalda alta | 23.0 (exceso) | 17.0 ✓ |
| Dorsal | 19.5 | 15.0 ✓ |
| Pico por sesión (espalda alta) | 11.5 | 10.0 |

Ningún grande queda fuera del rango 10-20 y ningún submúsculo supera ~12
series efectivas en una sesión. La regla se verifica sobre las 45
combinaciones (5 enfoques × 3 splits × 3 ciclos) en cada corrida de tests.

## Nota sobre "¿es un día de Push o falta la espalda?"

El análisis preguntaba si faltaban los patrones de tirón. **No faltan**: en un
split Push/Piernas/Pull, el día de empuje entrena a propósito solo pecho,
hombro y tríceps; la espalda tiene sus dos días de Pull dedicados. Es la
estructura del split, no un hueco.

---

# Décima tanda — protección lumbar (tope de bisagras axiales por sesión)

> Observación de la usuaria (validada): su Legs B apilaba **3 bisagras
> axiales** — Peso Muerto Rumano barra (A) + Peso Muerto Sumo (B) + Peso
> Muerto Rumano mancuernas (B) = 9 series de peso muerto pesado en un día,
> sobrecargando los erectores espinales con riesgo de lesión lumbar.

## AJ. Por qué el tope de región no bastaba

El tope de compuestos por región (tanda 9) permite hasta 3 en "cadera", pero
trata igual un hip thrust (espalda apoyada, sin carga espinal) que un peso
muerto (carga axial máxima sobre la columna). El volumen lumbar por submúsculo
quedaba en 4.5 (bajo el techo), así que ni el techo de submúsculo ni el de
región cazaban el problema real: la **fatiga sistémica y axial** de apilar
varios pesos muertos.

## AK. Tope de bisagras axiales (`ejercicios_db.py` + `generador.py`)

Nuevo concepto **`BISAGRA_AXIAL`**: los pesos muertos y RDL (barra, mancuernas,
convencional, sumo) cargan axialmente la columna; el hip thrust y el curl
femoral NO. Límite de **2 bisagras axiales por sesión** (`MAX_AXIAL_SESION`).
Al alcanzarlo, el Bloque B excluye las bisagras del pool, y el acumulador elige
trabajo de cadena posterior sin carga espinal (hip thrust, extensión lumbar en
máquina, curl femoral).

Resultado en Legs B: de **3 pesos muertos pesados** a **2** (RDL + Sumo) + un
accesorio seguro (extensión lumbar en máquina). Verificado en los 3 ciclos y
en las 45 combinaciones de la simulación: ninguna sesión apila más de 2
bisagras axiales, sin introducir huecos ni bajar el volumen fuera de rango.

---

# Undécima tanda — vista del mesociclo completo + automatización semanal

## AL. Pestaña «Mesociclo (5 sem)» en el dashboard

Nueva vista que muestra las **5 semanas del mesociclo actual** de un vistazo
(S1 base · S2 rotación · S3 superar S1 · S4 pico · S5 deload), con día,
bloque, ejercicio, técnica, series, reps y peso. La **estructura es exacta**;
los **pesos son la proyección** con el historial de hoy y se reajustan cada
semana con el rendimiento real. Se puede filtrar por «Semana» y copiar toda la
tabla al portapapeles. Las filas de Deload y Pico van resaltadas.

Aclara la duda de por qué el plan se calcula semana a semana: la sobrecarga
progresiva y el deload reactivo dependen del rendimiento REAL de cada semana,
así que los pesos no se pueden fijar el mes entero por adelantado — pero la
estructura sí es previsible, y ahora se puede ver completa.

## AM. Automatización semanal (`motor_semanal.bat` + tarea programada)

- **`motor_semanal.bat`**: lanzador que se sitúa en `python-engine/` y corre
  `motor_semanal.py` con el Python del venv (descarga historial → recalcula →
  sube el plan). Sirve también para probar con doble clic.
- **Tarea programada de Windows** «GymTracker Semanal»: corre el .bat los
  **domingos a las 20:00** (en la sesión del usuario, sin admin). El domingo el
  motor calcula la semana que arranca el lunes con el rendimiento real de la
  semana que termina.

Para cambiar la hora o quitarla:
```
schtasks /Change /TN "GymTracker Semanal" /ST 21:30   (nueva hora)
schtasks /Delete /TN "GymTracker Semanal" /F          (eliminarla)
```

---

# Duodécima tanda — "El Ancla y la Zona de Juego" + 1 sola bisagra axial

> Observación experta (validada punto por punto): (1) preocupación de que la
> rotación de la S2 rompiera la sobrecarga progresiva, y (2) el fantasma lumbar
> en Legs B (la S2 duplicaba el peso muerto).

## AN. Verificación: el modelo "Ancla y Zona de Juego" ya se cumplía

Se auditó el mesociclo real y se confirmó que:

- **El Bloque A es un ancla**: el mismo ejercicio pesado (Top Set + Back-off) se
  mantiene idéntico en S1-S4 — solo cambia el peso, que es lo que permite medir
  el 1RM estimado y los récords. La rotación **nunca** toca el Bloque A.
- **La rotación de la S2 es por función**: `_elegir` usa el mismo patrón de
  movimiento, así que un cambio Prensa → Búlgara conserva la función
  biomecánica (Fonseca 2014). Es exactamente la "Zona de Juego" recomendada.

Es decir, el sistema ya implementaba el modelo correcto; no hizo falta cambiar
la rotación.

## AO. Una sola bisagra axial por sesión + rediseño de la pierna de cadera

El fantasma lumbar sí era real: el tope axial estaba en 2 y la rotación S2 no lo
respetaba, así que Legs B llegaba a 2-3 pesos muertos. Cambios:

- **`MAX_AXIAL_SESION = 2 → 1`**: un solo peso muerto pesado por sesión (en el
  Bloque A). Con **corte duro** que ignora el fallback de selección: si el único
  candidato que queda es axial, se omite el hueco antes que meter otra bisagra.
  La rotación S2 también respeta el tope.
- **Extensiones Lumbares → solo Bloque C**: deja de competir como compuesto de
  volumen con los pesos muertos (la espalda baja ya trabaja estabilizando).
- **Bloque B de la pierna de cadera = unilateral de cuádriceps/glúteo**
  (Legs B del PPL y Pierna Bombeo del U/L): en vez de una 2ª bisagra, un
  movimiento de rodilla (sentadilla/búlgara/zancada) que no carga la columna y
  además da variedad real para la rotación S2.

**Legs B resultante**: RDL pesado (A) + prensa (A) + cuádriceps/unilateral (B,
rota a búlgara en S2) + curl femoral (C) + pantorrilla (C). **1 bisagra axial**,
sin Sumo ni extensiones lumbares. Verificado en las 45 combinaciones; volúmenes
semanales dentro de rango (espalda alta 17, cuádriceps 14.8, glúteo 12.8).

---

# Decimotercera tanda — 6 puntos ciegos fisiológicos pulidos

> Observaciones expertas (todas implementadas): fallo técnico vs muscular,
> periodización ondulante, calentamiento por carga, sinergia de prioridades,
> deload de reingreso y calibración de RPE.

## AP. Fallo técnico vs muscular en el Bloque B (peso libre → RPE 9)

En S3-S4, el AMRAP (RPE 10) solo se prescribe en **máquina, polea o peso
corporal**, donde ir al fallo es seguro. En **peso libre (barra/mancuerna)** la
última serie se topa en **RPE 9 (fallo técnico)**: en un peso muerto, sentadilla
o remo, la postura (erectores, core) falla antes que el músculo objetivo, y
empujar al fallo real es la vía directa a la lesión (`_intensidad_s34`).

## AQ. Periodización ondulante entre mesociclos

El rango del Top Set ondula por ciclo para evitar la acomodación del SNC:
ciclo 0 base (6-8), ciclo 1 más pesado (4-6), ciclo 2 más ligero (8-10), y
vuelve. Solo en rangos de hipertrofia (≥4 reps); fuerza pura (1-3) y
powerbuilding (3-5) se mantienen estables (`_ondular_reps`). El ejercicio-ancla
no cambia; solo la zona de intensidad.

## AR. Calentamiento con saltos dinámicos según la carga

`seriesAproximacion` (app) es ahora adaptativa: hasta 80 kg mantiene la rampa
50/70/90 %; por encima inserta tantos escalones como haga falta para que **ningún
salto supere ~15 kg** (una sentadilla de 140 kg calienta en 70→84→98→112→126→140,
no en saltos de 28 kg que asustan al SNC antes del Top Set).

## AS. Sinergia de prioridades (patrones que se fatigan entre sí)

Si se marcan dos prioridades del mismo patrón (p. ej. pecho y hombros, ambos de
empuje), el motor **alterna cuál va primero** entre los días A y B (Push A
prioriza pecho, Push B prioriza hombros) — no se puede dar el 100 % a las dos el
mismo día. El dashboard **avisa** al configurarlas (`_aviso_sinergia`,
`_patron_prioritario` con `variante`).

## AT. Deload de reingreso tras interrupción (el más útil)

Si pasaron **más de 10 días** sin entrenar (enfermedad, viaje, faltas), la
primera semana de vuelta es **deload automático**: volumen de descarga +
**carga −10 %**. Es el escenario más probable de lesión —volver con el peso de
antes tras 2-3 semanas parado— y ahora el sistema lo cubre solo, sin que tengas
que acordarte de nada (`dias_desde_ultimo`, `generar_filas(reingreso=True)`).

## AU. Calibración de RPE en el tiempo (dashboard)

Chequeo en la pestaña Fatiga: si tu **e1RM lleva ~3 semanas sin subir** y
reportás **RPE bajo (<8)**, avisa que podrías estar subestimando el esfuerzo
(y por eso el motor no sube el peso). Si el e1RM está plano con **RPE ≥9**,
señala fatiga acumulada (deload / dormir / comer más) — `_mensaje_calibracion`.

---

# Decimocuarta tanda — QA exhaustivo (80 casos) y pulido final

> Plan de pruebas de 80 casos (motor, API, frontend, dashboard, límites).
> Resultado: 72 PASA · 4 FALLA (2 de seguridad de credenciales, 1 legacy PHP,
> 1 CSV vacío menor) · 4 BLOQUEADO (necesitan MySQL en vivo). Reporte completo
> en [`RESULTADOS_PRUEBAS_QA.json`](RESULTADOS_PRUEBAS_QA.json).

**3 bugs reales detectados y corregidos por el testeo:**
- **Historial corrupto** (`peso_kg` no numérico → NaN) crasheaba el motor. Ahora
  se descartan las series con datos inválidos.
- **Full Body sin curl femoral**: la flexión de rodilla no se entrenaba en ese
  split. Se añadió el patrón de isquios a su Bloque C.
- **Prioridad de pecho en Upper/Lower**: no aplicaba (el pecho es Bloque B ahí).
  Ahora una prioridad con patrón en B se sube al Bloque A.

**Funciones antes sin probar, ahora verificadas:** e1RM (Epley), semáforo de
peso + detector de recomposición, macros en gramos, calibración de RPE (ambas
ramas), rotación de antebrazo por semana, backups fechados.

**Mejora encontrada y aplicada:** el calentamiento dinámico topaba en 6
escalones, dejando saltos de 17.5 kg en cargas muy altas (200 kg). Tope subido
a 8; saltos ≤15 kg verificados hasta 240 kg.

**Coherencia final lógica ↔ evidencia:** verificada por script — descansos,
topes de volumen/región, bisagras axiales, rangos de reps por enfoque y guías
de proteína/creatina, todas alineadas con la literatura citada.

---

# Decimoquinta tanda — ampliación del banco de ejercicios (68 → 81)

> A petición de la usuaria («faltan rotación de hombro, patada de burro,
> abductores»). La auditoría confirmó que **todos esos huecos eran reales**, y
> destapó dos más (trapecio y aductores directos).

## AV. Glúteo medio / abductores — el hueco más grave

**No se entrenaba en absoluto**: ni existía el submúsculo. Ningún compuesto lo
trabaja de motor (sentadilla y peso muerto lo usan como estabilizador). Es clave
para la estabilidad de cadera/rodilla y la forma del glúteo. Nuevo patrón
`AISL_ABDUCTOR` con submúsculo `gluteo_med`: Abducción en Máquina / en Polea /
Caminata Lateral con Banda. Programado en **los dos días de pierna**
(frecuencia 2×/semana → 4.0 series efectivas/semana, antes 0).

## AW. Rotadores / manguito, patada de glúteo, trapecio y aductores

| Patrón nuevo | Submúsculo | Ejercicios |
|---|---|---|
| `ROTADORES` | `manguito` (nuevo) | Rotación Externa en Polea / con Mancuerna, Cubanos |
| `AISL_GLUTEO` | `gluteo` | Patada de Glúteo en Polea / Máquina, Puente a 1 Pierna |
| `TRAPECIO` | `trapecio_sup` | Encogimientos con Mancuernas / Barra |
| `AISL_ADUCTOR` | `aductor` | Aducción en Máquina, Sentadilla Sumo con Mancuerna |

Los **rotadores** se tratan como trabajo de salud (igual que el hombro
posterior): exentos del cupo, 15-20 reps, **nunca al fallo** (RIR 3-4). El
manguito estabiliza cada press y jalón pero ningún ejercicio lo entrena de
motor; es prehab, no volumen.

## AX. Bug encontrado de paso

La clave `'patada'` del tríceps (para «patada de tríceps») matcheaba **«Patada
de Glúteo»** y la clasificaba como ejercicio de tríceps en la app. Corregido a
`'patada de triceps'`. También se añadió el músculo `aductores` al front (tipo,
etiqueta, clasificación y catálogo de alternativas).

**Cobertura semanal resultante:** glúteo medio 4.0 · manguito 5.0 · trapecio
9.0 · aductores 4.5 series efectivas. Las 3 suites (motor, funcional, QA 35/35)
siguen en verde.

## AY. Top-3 por submúsculo y el criterio de selección (posición elongada)

**Criterio aplicado.** La evidencia 2024 sobre *entrenamiento en posición
elongada* (stretch-mediated hypertrophy) es hoy el mejor discriminador entre
dos ejercicios del mismo músculo: entrenar el músculo estirado produce ~5–15 %
más hipertrofia. Se auditó el catálogo con ese criterio y se reordenó `pref`
(el orden canónico de preferencia) donde contradecía la evidencia:

| Submúsculo | Antes (pref 1) | Ahora (pref 1) | Motivo |
|---|---|---|---|
| Isquios | Curl tumbado | **Curl sentado** | Maeo 2021: cadera flexionada = isquio elongado, ~2× hipertrofia |
| Tríceps | Extensión en polea | **Extensión sobre cabeza** | La cabeza larga (la mayor) solo se estira con el hombro flexionado |
| Bíceps | Curl con barra EZ | **Curl inclinado** | Hombro en extensión = bíceps elongado |

Base ampliada de 81 → **96 ejercicios**. Todos los submúsculos (20) tienen ya
≥3 opciones primarias. Nuevos: cruce de poleas bajo-alto, press inclinado en
máquina, pullover en polea, sentadilla frontal, hiperextensión con lastre e
inversa, pájaros, pantorrilla en prensa, encogimientos en polea, Pallof press,
curl inclinado, curl predicador, press cerrado, curl nórdico, zancada lateral.

## AZ. El bug que anulaba la rotación (`_ganancia` sumaba submúsculos)

`_ganancia` sumaba `v²/(1+acumulado)` sobre **todos** los submúsculos, así que
**el ejercicio con más etiquetas puntuaba más alto**. Consecuencias reales:

- **La rotación del tríceps estaba muerta**: `Press Cerrado con Barra` ganaba
  las **6** posiciones de rotación (ganancia 1.3 vs 1.0) porque sus etiquetas
  accesorias `pecho_inf 0.5` + `delt_ant 0.25` le inflaban la puntuación. En el
  bloque de **aislamiento** el motor premiaba al candidato **menos aislado**, y
  encima metía un press de pecho justo después de los presses de pecho.
- Bastaba un accesorio de `0.25` para romper un empate que debía resolver la
  rotación: los tres pref=1 por evidencia (curl sentado, curl inclinado,
  extensión sobre cabeza) **nunca se elegían**.

**Corrección:** la ganancia puntúa el **mejor objetivo** (`max`), no la suma.
Las etiquetas accesorias siguen acumulando fatiga en `acumulado` (la
anti-redundancia dominadas→remo sigue verificada en los 3 ciclos); lo que ya no
hacen es *elegir* el ejercicio. Rotación restaurada en isquios, bíceps y
tríceps, y el pref por evidencia manda.

## BA. Cardio que estimulaba abdomen (estímulo fantasma)

`Elíptica`, `Bicicleta` y `Caminata` están etiquetadas `musculo="abdomen"`, y
`estimulo_de()` cae al fallback `{musculo: 1.0}` cuando no hay entrada en
`ESTIMULOS`. Un *finisher* de cardio sumaba por tanto **1.0 de abdomen** al
acumulado del día y hundía la ganancia del abdominal real. Corregido con perfil
vacío: el cardio no genera hipertrofia de ningún submúsculo.

## BB. El aductor era código muerto

`AISL_ADUCTOR` estaba definido, con 3 ejercicios y etiqueta… pero **ningún día
lo referenciaba**: el aductor no se entrenaba nunca de forma directa. El
abductor, en cambio, estaba en los dos días de pierna. Se **alternan**: aductor
en el día A, abductor en el B (coste cero en duración, el bloque C ya iba
lleno). El aductor mayor es el músculo más grande de la cadera tras el glúteo y
ningún compuesto lo lleva a posición elongada.

## BC. Clasificación del front: 12 primarios erróneos (preexistentes)

Ejecutando `musculosDe()` contra los 96 nombres reales: **15 sin clasificar y
12 con el músculo primario equivocado**. Dos fallos sistemáticos:

1. **El matcher de palabra rompía los plurales.** `contieneClave('dominadas',
   'dominada')` exigía frontera de palabra tras la clave y la `s` no lo es →
   *Dominadas*, *Zancadas*, *Encogimientos* y *Pájaros* **no clasificaban**.
   Corregido admitiendo el plural (`(e?s)?`).
2. **`'elevacion'` y `'lateral'` a secas capturaban de todo**: *Elevaciones de
   Pantorrilla* y *Elevaciones de Piernas Colgado* salían como **hombros**
   primario (de ahí que se ofrecieran elevaciones laterales como alternativa de
   un ejercicio de gemelo). Acotado a los vuelos de hombro reales.

Otros corregidos: *Curl Nórdico* → isquios (no bíceps), *Press Cerrado* →
tríceps, *Fondos en Banco* → tríceps, *Curl Martillo* → bíceps (no antebrazo),
*Peso Muerto Convencional/Sumo* → glúteo primario, *Zancada/Sentadilla Sumo* →
aductores. **Resultado: 93/93 ejercicios de fuerza con el primario correcto**
(los 3 de cardio devuelven `[]` a propósito).

## BD. Catálogo inalcanzable — pendiente de decisión

Barriendo **825 configuraciones** (5 enfoques × 3 splits × 5 ciclos × 11 combos
de equipo excluido), 85/96 ejercicios son alcanzables. Los **11 restantes no
salen con ninguna configuración**, porque hay **tres zonas con plantilla fija**
que se saltan el motor de selección por evidencia:

| Zona | Cómo se programa | Inalcanzables |
|---|---|---|
| Core | lista fija en `_dia_cardio`, y **solo en días de cardio** | Rueda Abdominal, Pallof Press |
| Antebrazo | mapa fijo `ANTEBRAZO_SEMANA` por semana | Curl Invertido, Curl de Muñeca Inverso (extensores) |
| Cardio | `Eliptica` fija | Bicicleta, Caminata |

Y dos patrones que **ningún día pide en bloque C**:

- **Lumbar (los 3)**: al dejar `Extensiones Lumbares` «solo en C» para arreglar
  el colapso lumbar de Legs B, el efecto real fue **quitarlo del plan por
  completo**. Hoy el lumbar solo recibe etiquetas secundarias del RDL.
- **Pullover en polea**: `TIRON_VERTICAL` en C no lo pide nadie. Engancharlo a
  un día de tirón reintroduciría la redundancia dorsal (dominadas + pullover)
  que se corrigió en su día.

Son decisiones de entrenamiento, no de código, y quedan **abiertas**: ¿se
quiere trabajo lumbar directo pese al RDL/peso muerto? ¿el core debe pasar por
el motor razonado (y existir fuera de los días de cardio)? Los extensores de
muñeca (salud del codo) no se entrenan nunca.

> **Resuelto en la tanda BE**: se cierran ambas, con protección verificada.

## BE. El Bloque C no tenía NINGUNA protección de sobrecarga

Al ir a enganchar el lumbar apareció la causa raíz: `_saturado` —el guarda
anti-sobrecarga— **solo se aplicaba en el Bloque B** (una sola línea, la 330).
El Bloque C añadía el aislamiento **siempre**, aunque todos sus objetivos
estuvieran ya al techo de la sesión: series basura que solo suman fatiga.
Enganchar ahí el lumbar sin más habría sido exactamente el error que se quería
evitar. **El Bloque C usa ya el mismo guarda que el B.**

### Lumbar directo: condicional a la carga axial real, no plantilla

Regla: el accesorio lumbar (hiperextensión) **solo se programa si la sesión no
llevó bisagra axial**. Si hubo peso muerto o RDL, los erectores ya trabajaron
isométricamente y al límite → el slot se omite. Si el día salió con hip thrust
o prensa (sin carga espinal), el lumbar no recibió nada y el accesorio directo
sí está justificado. Es una decisión *reactiva al día*, no un hueco fijo.

**Verificado sobre 825 configuraciones** (5 enfoques × 3 splits × 5 ciclos × 11
combinaciones de equipo excluido): **0 sesiones** mezclan peso muerto con
hiperextensión lastrada. El estímulo lumbar semanal **no subió** (media 6.16;
los máximos son días axiales, donde el guarda bloquea el añadido).

### El bug de cupo que lo hacía invisible

El lumbar seguía sin entrar pese a que `n_c=3 < tope=4`. La instrumentación del
bucle real lo destapó: **`exento` significa «no me pueden recortar», pero el
patrón consume cupo igualmente** (`n_c += 1` corre para todos salvo el tríceps
pareado). La pantorrilla, exenta y colocada antes, se comía el slot y dejaba al
lumbar justo en el tope. Por eso `DOMINANTE_CADERA` va ahora **antes** de los
patrones exentos: detrás de ellos nunca entraría.

Los 3 ejercicios lumbares son alcanzables; rotan en los ciclos **4, 9 y 14**
(m.c.m. de la rotación de 5 bisagras × 3 lumbares = 15).

### Core y cardio: del template fijo al motor razonado

`_dia_cardio` tenía 3 nombres de core hardcodeados y la elíptica fija. Ahora el
core se elige con `_elegir` (patrón `CORE`, rotación por mesociclo, sin repetir
entre los días de cardio de la semana) y la modalidad de cardio también rota.
**Mismo volumen (3 × 3 series), misma dosis**: lo que cambia es que rota y
cubre el catálogo. La rueda abdominal y el Pallof press ya salen.

**Alcanzabilidad: 85 → 89 de 96.** Los 6 que siguen sin salir con ninguna
configuración: `Press Hombro en Máquina` y `Pullover en Polea` (su patrón no se
pide en ese bloque; el pullover, además, reintroduciría la redundancia dorsal
de dominadas+jalón si se enganchase a un día de tirón), los 2 de antebrazo
(plantilla fija `ANTEBRAZO_SEMANA`; **los extensores de muñeca siguen sin
entrenarse**, relevante para epicondilitis) y 2 de cardio ya cubiertos por la
rotación de modalidad.

### Tests de regresión (que no vuelva a fallar)

Tres bloques nuevos en `test_motor.py`, que barren 825 configuraciones × 15
ciclos: (24) ninguna sesión mezcla axial + lumbar directo **y** el lumbar
directo sí llega a programarse —no es código muerto—; (25) el aislamiento
saturado no se añade; (26) el core rota y no repite en la semana.

## BF. El antebrazo: partir el submúsculo para que el balance emerja solo

Última plantilla fija (`ANTEBRAZO_SEMANA`: 4 nombres por semana). Consecuencia
clínica, no estética: **los extensores de muñeca no se entrenaban nunca**. Cada
remo, dominada y peso muerto entrena los **flexores** en isométrico (el agarre),
así que se hipertrofian solos, mientras los extensores quedan débiles tirando de
la inserción del codo → epicondilitis lateral (codo de tenista), que es
tendinopatía **del extensor** (ECRB).

**El problema no era la plantilla, era el modelo.** Enchufar el patrón a
`_elegir` sin más no habría balanceado nada: `antebrazo` era **un solo
submúsculo**, así que los 6 ejercicios empataban a `{antebrazo: 1.0}` y la
rotación era ciega. El motor no puede equilibrar lo que no distingue.

### 1. Partición anatómica del submúsculo

| Submúsculo | Qué es | Ejemplos |
|---|---|---|
| `flexor_muneca` | flexores + agarre | curl de muñeca, farmer's, pinzamiento |
| `extensor_muneca` | extensores (sitio de la epicondilitis) | curl de muñeca inverso, banda |
| `braquiorradial` | flexor del codo alojado en el antebrazo | curl invertido, martillo, zottman |

### 2. Etiquetar el agarre en los tirones (la pieza que faltaba)

Los remos y dominadas **no etiquetaban agarre en absoluto**, así que los
flexores nunca acumulaban y el desbalance era invisible. Ahora sí: dominadas
`flexor_muneca 0.75` (colgarse del peso corporal), remos con peso libre `0.5`,
polea/máquina `0.25`, peso muerto `0.5–0.75`.

### 3. El resultado emerge de los datos, sin reglas especiales

```
Pull A: flexor_muneca=8.00   extensor_muneca=0.00   <- agarre de remos/dominadas
   S1: Curl de Muneca Inverso (Extensores)   {extensor_muneca: 1.0}
   S2: Curl Invertido con Barra EZ           {braquiorradial: 1.0, extensor_muneca: 0.75}
   S3: Farmer's Carry                        {flexor_muneca: 1.0}
   S4: Rodillo de Muneca                     {flexor_muneca: 1.0, extensor_muneca: 1.0}
```

El motor pone los extensores primero **porque ve flexores a 8.0 y extensores a
0.0**. No hay ninguna regla que diga «entrena extensores»: sale de la ganancia
marginal, igual que el resto del cuerpo. Y no sobrecorrige: una vez entrenados,
su ganancia baja y los flexores recuperan turno (farmer's y pinzamiento siguen
apareciendo). **0 de 225 semanas se quedan sin estímulo de extensores** (antes,
225 de 225).

### 4. Dos ejercicios nuevos (estándar de ≥3 opciones primarias)

- **Curl Zottman con Mancuernas**: sube supinado, baja pronado → excéntrico de
  braquiorradial y extensores en un solo movimiento.
- **Extensión de Muñeca con Banda**: excéntrico lento, el ejercicio con más
  evidencia para la epicondilitis lateral (Tyler 2010). Nota explícita en el
  plan: sin dolor, no buscar el fallo — es prehab, no volumen.

Catálogo: **98 ejercicios**, alcanzables 95/98 en el barrido de 5 ciclos (los 3
restantes: `Extensiones Lumbares` sale en el ciclo 14; `Press Hombro en Máquina`
y `Pullover en Polea` siguen sin un bloque que los pida). Test 27 de regresión:
ninguna semana sin extensores, la rotación cubre todo el catálogo, y el balance
emerge del acumulado (no de una regla escrita a mano).

## BG. Descanso real en el calendario + reinicio de mesociclo (2026-09-23)

> **Parcialmente superada por la tanda BH**, el mismo día: el usuario aclaró que
> los martes y jueves juega **básquet hora y media**, así que no son días de
> descanso sino de deporte. Eso invalidó la elección de PPL (sólo quedan 5 días
> de gym, y PPL necesita 6) y el calendario descrito aquí. Lo que sigue vigente:
> la reserva de un día de descanso real, el core fuera de los días de cardio, el
> reinicio del mesociclo y los tests que dejaron de fijar días a mano.

Petición: descansar **martes y jueves** y arrancar un mesociclo nuevo hoy.

### El conflicto que había que resolver primero

Quitando martes y jueves quedan 5 días, y **PPL necesita 6**. Peor: el `zip` de
`generar_plan` empareja `split.dias_pesas` con `layout["pesas"]` y **truncaría en
silencio** — se perdería `Pull B` y el tirón bajaría a 1×/semana, rompiendo la
frecuencia 2× (Schoenfeld 2019). Decisión del usuario: **mantener PPL 6 días**,
así que sólo cabe un día libre.

**Descanso el JUEVES**, porque es el único que parte la semana en los dos bloques
naturales del split — A: Lun-Mié (Push/Legs/Pull) · **Jue libre** · B: Vie-Dom.
Con el martes quedarían 5 días seguidos de entrenamiento.

### PPL no tenía NINGÚN día de descanso

Al revisarlo apareció un agujero de fondo: `libres` para PPL era `[7]` (1 día) y
recomposición pide `cardio_dias=2`, así que el reparto asignaba **cardio al
domingo y cero descanso**: 7 días seguidos de actividad. Corregido reservando
siempre al menos un día de descanso real:

```python
n_cardio = min(enf.cardio_dias, max(0, len(layout["libres"]) - 1))
```

Sólo cambia PPL (Upper/Lower y Full Body tienen 3 y 4 días libres y mantienen sus
2 de cardio). **Verificado: 0 de 825 configuraciones se quedan sin descanso.**
La recuperación es parte del estímulo, no el hueco que sobra.

### Regresión detectada por los tests: PPL se quedó sin core

Quitar el día de cardio de PPL **borró el core** (abdomen semanal 0.8, sólo
etiquetas indirectas), porque el core vivía únicamente en `_dia_cardio` — el
agujero ya documentado en la tanda BD. Cerrado en la raíz:

- `P.CORE` entra en el Bloque C de **Push A y Push B** (su bloque C es el más
  holgado: no compite con el lumbar ni con los accesorios de pierna).
- `CORE` pasa a ser **exento** del recorte por duración, como pantorrilla y
  rotadores: es trabajo corto y de poca fatiga que ningún compuesto cubre. Sin la
  exención se recortaba en Definición (`n_ejercicios_c=2`) y el abdomen volvía a
  cero.
- Rama propia para el core en el Bloque C: nunca rest-pause/drop, y los
  isométricos (plancha, Pallof) no llevan repeticiones.

Resultado: core 2×/semana, abdomen 8.5–9.2 series ponderadas. **0 de 825
configuraciones sin core.**

### Reinicio del mesociclo: por qué el ancla es el lunes SIGUIENTE

La última sesión registrada es del **2026-07-22: 61 días de pausa**, así que el
*deload de reingreso* se activa y fuerza la semana a descarga (−10 % de carga).
Eso tiene una consecuencia no obvia en el ancla:

| `MES_INICIO` | Esta semana (21-sep) | Siguiente (28-sep) |
|---|---|---|
| 2026-09-21 | deload forzado | **S2 — se pierde la S1** |
| **2026-09-28** | deload de reingreso | **S1 limpia** |

Anclar en el lunes de esta semana haría que el mesociclo saltara a **S2**, y la S3
(«supera la S1») se quedaría sin la semana base que debe superar. Con el ancla en
el **2026-09-28**: esta semana es la vuelta suave y el lunes 28 arranca la S1.
`ciclo_mesociclo` = 0 → rotación de ejercicios reiniciada.

El historial se **conserva** (143 filas): borrarlo dejaría al motor sin pesos de
referencia y sin poder calcular el deload. El `DELETE` de `actualizar_plan.php` es
`WHERE semana_inicio = :s` y el historial sobrevive por `ON DELETE SET NULL`.

### Tests: dejar de fijar el calendario a mano

4 tests fallaron por asertar días concretos (`{1:"Push A", …, 6:"Pull B"}`), no la
intención. Reescritos para comprobar la **secuencia** de los días de pesas en
orden de calendario, derivada de `SPLITS["ppl"].dias_pesas`: así sobreviven a
cualquier cambio de descansos **y además detectan el truncamiento del `zip`** (si
faltara un día del split, la secuencia no cuadra). Los días se localizan por
nombre, no por número.

El test 26 del core también era mío y era **demasiado estricto**: exigía cero
repetidos en la semana, imposible en Upper/Lower (6 huecos de core y 5 ejercicios
en catálogo → un repetido es inevitable y lo cubre el *fallback* de `_elegir`).
Ahora vigila el invariante real: que la semana use **la máxima variedad que
permite el catálogo**, que es lo que rompería si `usados_core` dejara de
funcionar. Añadido además: ningún split puede quedarse sin core.

**Semana en vivo verificada contra el servidor:** Lun Push A · Mar Legs A · Mié
Pull A · **Jue Descanso Activo** · Vie Push B · Sáb Legs B · Dom Pull B.

## BH. Básquet 2×/semana: el deporte como variable del plan (2026-09-23)

Dato nuevo: **martes y jueves, básquet hora y media**. No son días de descanso,
son días de entrenamiento fuera del gym. Eso cambió tres cosas de golpe.

### 1. PPL dejó de ser posible

Si martes y jueves no hay gym, quedan 5 días (Lun, Mié, Vie, Sáb, Dom) y PPL
necesita 6. Ya no era una preferencia: era aritmética. Y el plan que se había
subido una hora antes ponía **`Legs A` el martes** — pierna pesada el mismo día
que hora y media de saltos. Split → **Upper/Lower 4 días**.

### 2. El calendario se ordena alrededor del deporte

```
Lun Torso A · Mar BÁSQUET · Mié Torso Bombeo · Jue BÁSQUET
Vie Pierna A · Sáb DESCANSO · Dom Pierna Bombeo
```

`LAYOUTS["upper_lower"]["pesas"] = [1, 5, 3, 7]`. El orden **no es un typo**: se
empareja posicionalmente con `dias_pesas = [Torso A, Pierna A, Torso Bombeo,
Pierna Bombeo]`, así que Torso A→Lun, Pierna A→Vie, Torso Bombeo→Mié, Pierna
Bombeo→Dom. Es decir: **torso al principio de la semana y pierna al final.**

El criterio es de seguridad, no de comodidad. El básquet es un deporte de salto,
frenada y cambio de dirección: llegar a la cancha con agujetas de sentadilla
degrada la mecánica de aterrizaje (riesgo de rodilla y tobillo). Con lunes y
miércoles de torso, **los dos días de básquet caen siempre tras un día que no
toca pierna**. Las dos sesiones de pierna quedan además a 48 h (Vie y Dom).

**Compromiso asumido y explícito:** el viernes de pierna cae el día *después* del
básquet del jueves. Con 4 días de gym, el único día totalmente libre de básquet
es el domingo, así que las dos sesiones de pierna no pueden estarlo. Se elige que
una caiga de «resaca» antes que de «víspera»: perder algo de rendimiento en el
levantamiento es preferible a saltar con las piernas tocadas. El test 28 asserta
exactamente eso — **ningún día de pierna en víspera** — y no la versión fuerte,
que el propio test destapó como falsa.

### 3. El deporte es una variable, no un hueco

`deporte` vive en `config_usuario.json` (es un dato de la semana del usuario, no
del split):

```json
"deporte": {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}
```

- Se pinta como día propio (`bloque: "Deporte"`), así la semana en la app es la
  real. `tecnica=None` y `series=0`: no contamina el estímulo ni los cálculos.
- **Descuenta días de cardio.** Recomposición pide `cardio_dias=2` y los días
  libres eran justo martes y jueves: el motor habría prescrito 40 min de elíptica
  **encima** de hora y media de básquet. Un deporte de equipo ya es
  acondicionamiento intervalado. Resultado: cardio prescrito = **ninguno**.
- La nota avisa de lo que el deporte castiga de verdad (gemelo, cuádriceps,
  aductor y los aterrizajes) y recuerda calentar tobillo y cadera.

### Red de seguridad

Si se cambia el split desde el dashboard, el deporte puede caer encima de un día
de pesas sin que nadie avise. Verificado: con PPL + básquet, la semana se queda
**sin ningún día de descanso** y el martes colisiona. Ahora la nota del día de
deporte lo dice (`OJO: este dia el plan TAMBIEN trae sesion de gym…`) y el test
28 comprueba que el aviso salta.

### Carga de pierna: observación abierta

El plan ya pone ~**25 series ponderadas de cuádriceps y 24.5 de glúteo** por
semana, más 10.8 de aductor y 5.0 de gemelo. El básquet añade encima saltos y
cambios de dirección sobre esos mismos músculos. No se ha tocado el volumen
—nadie lo pidió— pero es el primer sitio donde mirar si aparecen molestias de
rodilla o el rendimiento en cancha baja. Candidatos a recortar: **gemelo** (el
básquet lo machaca de sobra) y una serie de cuádriceps. En el otro sentido, el
**curl nórdico** (isquios, ya en el catálogo) y el trabajo de **aductor** ganan
valor: isquios fuertes y aductores sanos son prevención de ACL y de pubalgia en
deportes de corte.

### Tests

- **28 nuevo**: los días de deporte aparecen; **nunca** hay cardio el mismo día;
  el calendario Upper/Lower es el diseñado; ningún día de pierna en víspera de
  básquet; el aviso de colisión salta.
- **22 arreglado (defecto de diseño)**: `generar_filas` se llamaba **sin `plan`**,
  así que el test usaba `config_usuario.json` y se rompió en cuanto cambió el
  split (el ejercicio fijo dejó de tener Top Set). Ahora recibe un plan explícito
  y saca el ejercicio de ese plan: un test no debe depender de la config personal.

## BI. El reingreso era un acantilado, no una rampa (2026-09-23)

Lo detectó el usuario, no una prueba: *«¿es normal que el entrenamiento de hoy lo
sintiera muy liviano y además muy corto?»*. Sí lo era —estaba en la semana de
reingreso, **6 series frente a las 18 de un miércoles normal (33 %)**— pero al
mirarlo apareció un defecto de razonamiento y un error mío de medición.

### Corrección de un dato mal medido

En la sesión anterior se afirmó que el plan prescribía **24.8 series ponderadas de
cuádriceps** por semana y que eso era «el doble de lo necesario», con una
recomendación de recortar el volumen un 35 %. **Era falso y el recorte habría
sido un error.** Se midió el artefacto equivocado: la salida de `generar_plan()`
contiene filas alternativas para S1, S2 y S3-S4 (las suma como si coexistieran) y
es *previa* a `_recortar_duracion`. El volumen realmente prescrito, medido sobre
`generar_filas`, es glúteo 15.2 · cuádriceps 12.8 · dorsal 10.5 — **dentro del
rango de 10-20 series/músculo/semana**. 18 series y ~64 min por sesión. El
recorte habría dejado al usuario por debajo del umbral productivo.

Lección: medir siempre sobre `generar_filas` (lo que se sube al servidor), nunca
sobre la plantilla de `generar_plan`.

### Deload y reingreso son problemas distintos

`reingreso` hacía simplemente `semana = 5`, o sea reutilizaba la semana de
descarga tal cual. Pero:

| | Deload (tras 4 semanas duras) | Reingreso (tras 61 días) |
|---|---|---|
| Estado | fatiga acumulada | descansado y **desentrenado** |
| Objetivo | **disipar** fatiga | recuperar estímulo y hábito |
| Volumen | cortar a fondo (correcto) | suficiente, no mínimo |
| Carga | mantener algo de intensidad | baja, proteger tejido conectivo |

Tras dos meses de pausa no hay fatiga que disipar. Aplicar el deload entero daba
**un acantilado**: 33 % de volumen una semana y 100 % la siguiente.

```
ANTES:  22 series  ->  66 series        (x3 en una semana)
AHORA:  22 series  ->  40  ->  66       (rampa de 2 semanas)
```

Ese salto de x3 es donde uno se lesiona o lo vuelve a dejar — y en este caso el
cuello de botella documentado es precisamente la adherencia (9 sesiones en 5
semanas y luego 61 días de pausa).

### Implementación

`fase_reingreso(df, objetivo)` devuelve 0 / 1 / 2 leyendo el historial: busca la
última pausa > 10 días y cuenta las semanas desde que se retomó.

- **Fase 1** — ~1/3 del volumen (1 serie en A/B, sin Bloque C), carga **−10 %**,
  cero fallo.
- **Fase 2** — ~2/3 del volumen (`round(series * 2/3)`), **Bloque C de vuelta**
  (es una rampa, no una descarga), carga **−5 %**, cero fallo. El trabajo al
  fallo no reaparece hasta la S3.
- **Fase 0** — normal.

`reingreso` pasó de `bool` a `int` sin romper a los llamadores antiguos:
`True == 1` en Python, así que `reingreso=True` sigue siendo la fase 1.

Se **autocorrige**: si se vuelve a fallar una semana, el gap reaparece y la fase
vuelve a 1. Verificado contra el historial real del servidor: semana del 21-sep →
fase 1, del 28-sep → fase 2, del 5-oct → fase 0 si se entrena de forma
consistente.

### Lo que sigue abierto

De la revisión como entrenador, lo único que se sostiene tras corregir el error de
medición: **el 50 % de las series están a RPE ≥ 9** (media 8.6, 12 series a RPE
10) en un atleta con sentadilla a 0.55× peso corporal, es decir novato. Y la
progresión sólo sube la carga si la última sesión cerró el rango con **RPE ≤ 8**,
así que el propio esfuerzo excesivo bloquea la subida de peso la mitad de las
veces. El volumen y los 4 días se dejan como están.

### Tests

**29 nuevo**: fase 1 < fase 2 < normal (es rampa); la fase 2 queda por encima del
50 % del volumen normal y la fase 1 por debajo del 45 %; fase 1 sin Bloque C y
fase 2 con él; ninguna fase lleva series al fallo; y la detección de fase desde el
historial en los 4 escenarios (pausa abierta, vuelta reciente, dos semanas
entrenadas, historial continuo).

## BJ. La prescripción contradecía al filtro de progresión (2026-09-23)

El diagnóstico inicial fue equivocado. Parecía que el usuario «entrenaba demasiado
cerca del fallo» (50 % de series a RPE ≥ 9, media 8.6). En realidad **estaba
obedeciendo al plan, y el plan se contradecía consigo mismo**:

| | |
|---|---|
| El plan prescribía | «Deja 1-2 reps en reserva (**RIR 1-2**)» = RPE 8-9 |
| `peso_volumen` exigía para subir carga | **RPE ≤ 8** (= RIR 2 o más) |

`peso_volumen` gobierna *Tradicional, AMRAP, Drop, Rest-Pause y Superserie*, o
sea **los bloques B y C completos**. Así que quien cerraba a RIR 1 —exactamente
lo prescrito— **no volvía a ver una subida de peso**. Y peor: a las 3 semanas de
tonelaje plano, `ultimas_y_records` lo marcaba como `estancado` y
`peso_top_set` le bajaba la carga un 10 %. **El sistema castigaba al que cumplía
y lo llamaba estancamiento.**

### Arreglo 1: alinear la prescripción con el filtro

`RIR 1-2` → **`RIR 2-3`** en las series de trabajo de los bloques B y C (16
sustituciones). No se toca el Top Set (su filtro ya admite RPE ≤ 9, coherente con
un esfuerzo pesado) ni las series al fallo deliberadas de S3-S4, que son el uso
con evidencia del fallo. RIR 2-3 sigue dentro del rango respaldado (1-3 reps en
reserva: Refalo 2023, Robinson 2024) y además es lo indicado para un principiante.

Se arregla el sentido correcto: **la prescripción, no el filtro**. Aflojar el
filtro a RPE ≤ 9 habría premiado el machaque y acumulado fatiga.

### Arreglo 2: decir POR QUÉ no sube la carga

Antes el peso se quedaba igual **en silencio**. Sin señal, la reacción natural es
apretar más, que es justo lo que lo bloquea. Ahora, si la sesión anterior cerró el
rango por encima del umbral, la nota lo dice:

> «Cerraste el rango a RPE 9: la carga no sube hasta que lo cierres a RPE 8 o
> menos (deja 2-3 reps en reserva).»

Umbral por bloque (9 para Top Set, 8 para el resto). **No avisa en deload ni en
reingreso**, donde la carga baja a propósito. Verificado contra el historial real:
salta exactamente en los dos ejercicios que estaban clavados (*Curl con Barra EZ*
y *Curl de Isquios Sentado*, ambos cerrados a RPE 9).

### No se re-subió la semana en curso

`exportar_csv.php` obtiene `bloque`, `nombre_dia` y `semana_inicio` con
`LEFT JOIN plan_rutina ON p.id = r.plan_id`, y `actualizar_plan.php` borra por
`semana_inicio`. Re-subir habría puesto `plan_id = NULL` en las series ya
registradas del lunes y el miércoles, perdiendo su contexto para siempre. La
progresión no se ve afectada porque `get_historial.php` lee sólo de
`registro_series`, sin JOIN. La prescripción corregida entra el lunes siguiente,
junto con la fase 2 de la rampa.

### Tests

- **30**: ninguna nota prescribe ya RIR 1-2; las series de trabajo piden RIR 2-3;
  cerrando a RPE 8 (lo prescrito) **la carga sube**; cerrando a RPE 9 no sube (el
  filtro sigue vigente). Este es el invariante que evita que prescripción y filtro
  vuelvan a divergir.
- **31**: si se cerró el rango con RPE alto la nota lo explica, y **no** avisa en
  deload S5 ni en las dos fases del reingreso.

## BK. Auditoria del sistema completo (2026-09-23)

Revision de extremo a extremo, no solo de los cambios del dia. Se encontraron
**tres fallos activos** (dos introducidos ese mismo dia) y **tres pendientes**.

### 1. El front no sabia dibujar el dia de `Deporte` (introducido ese dia)

Al anadir el bloque `Deporte` en el motor no se toco el front. Consecuencias:

- `esDiaDescanso` se calcula con `/descanso/i.test(nombreDia())`, y `"Basquetbol"`
  no casa, asi que el martes se dibujaba la **vista de sesion completa**.
- `nSeriesDe("0")` devuelve **1** (por el `Math.max(1, n)`), asi que se generaba
  una tarjeta *Basquetbol* con **1 serie, 0 kg y slider de RPE** pidiendo
  registrar una serie de basquet.
- `descansarEn()` permitia **intercambiar el dia de basquet** con el de descanso:
  el basquet es un compromiso a hora fija, no una sesion movible.

Arreglos: `esDiaDeporte` derivado del **bloque** (no del nombre — el nombre lo
pone el usuario en su config); panel propio con el deporte; guardas en barra de
progreso, readiness, calentamiento y lista de ejercicios; `medidaDe` reconoce
`deporte` (minutos, sin peso ni RPE) como red de seguridad; y los dias de deporte
quedan fuera del intercambio de descanso, con etiqueta propia en «Mi semana».

**Verificado en el navegador** sembrando la cache offline del propio app: con el
dia de deporte hay panel y **0** tarjetas de ejercicio, 0 barras de progreso, 0
readiness, 0 calentamiento y 0 inputs de peso/RPE; con un dia de gym normal
vuelven las 2 tarjetas, la barra, el readiness y el calentamiento.

### 2. El bundle desplegado estaba desactualizado

`deploy/` era de las 23:20 y `entreno-data.ts` de las 00:16 del dia siguiente:
**todas las correcciones de clasificacion del front estaban sin desplegar**.
Reconstruido (el hash del bundle cambio de `main-Y2SD3QPM` a `main-3QAO3XJC`, o
sea el contenido era distinto de verdad) y verificado en vivo:

| Ejercicio | Antes | Ahora |
|---|---|---|
| Dominadas | *(sin clasificar)* | Dorsales, Trapecios, Biceps |
| Elevaciones de Pantorrilla | **Hombros** | Gemelos |
| Curl Nordico | **Biceps** | Isquios, Gluteos |
| Encogimientos con Barra | *(sin clasificar)* | Trapecios |

Leccion: el typecheck no sustituye al build. Cambiar `app/src` exige reconstruir
`deploy/` o el telefono sigue con el codigo viejo.

### 3. La automatizacion semanal nunca se activo

`motor_semanal.bat` y `motor_semanal.py` existen (exportan el historial y
recalculan la rutina, con log en `motor.log`), pero **no hay ninguna tarea
registrada** en el Programador de tareas. El plan no se autogenera: hay que
correrlo a mano. Efecto colateral: `historial.csv` local llevaba dos meses sin
refrescarse (el motor no se ve afectado porque `planificar.py` descarga el
historial del servidor en cada ejecucion, pero cualquier analisis local si).
El `.venv` esta sano (pandas, requests, Crypto, dotenv, dash, plotly). Registrar
la tarea modifica configuracion del sistema, asi que se deja el comando al
usuario en vez de ejecutarlo.

### Lo que esta bien (comprobado, no supuesto)

- **Nutricion**: no modela las calorias del deporte *a proposito* — la bascula
  pilota las kcal y reacciona al cambio de peso real. Diseno correcto.
- **Dashboard**: no filtra por nombre de bloque, asi que `Deporte` no lo rompe.
- **API**: `actualizar_plan.php` acepta el bloque nuevo sin cambios.
- **RPE**: la conclusion de la tanda BJ se sostiene con datos del servidor
  (media 8.54, 50 % >= 9 sobre 149 filas), no solo con el CSV local desfasado.

### Pendientes conocidos

| Tema | Estado |
|---|---|
| Tarea programada sin registrar | comando pendiente de ejecutar |
| 11 commits sin subir a GitHub | solo en local (+OneDrive) |
| `Press Hombro en Maquina` y `Pullover en Polea` inalcanzables | ningun bloque los pide (tanda BF) |
| API-09: CSV vacio sin cabeceras | diferido |
| Cero tests de Angular | diferido |
| Credenciales / seguridad | **despriorizado por el usuario** |

## BL. Split de 5 dias y el tope semanal de repeticion (2026-10-08)

El usuario pide 5 dias de gym: el basquet no le deja cansado, asi que los martes
y jueves pasan a ser sus dias suaves y el sabado se recupera para entrenar.

### El calendario dicta torso 3x / pierna 2x

Con 5 dias de gym (Lun/Mie/Vie/Sab/Dom) y basquet los martes y jueves, **ningun
dia de pierna puede caer en la vispera del deporte** (lunes ni miercoles). Las
dos piernas van entonces viernes y domingo —48 h, con el sabado en medio— y los
otros tres dias son torso. No es una preferencia: es lo unico que cabe.

Y encaja: sus prioridades (hombros, dorsales) son de torso, y el basquet ya carga
pierna. **El volumen de pierna no cambia** (gluteo 15.2, cuadriceps 12.8, isquios
9.0 series ponderadas/semana, identicos al split de 4 dias); lo que sube es el
torso, ~+5 en todo: dorsal 10.5 -> 15.8, triceps 10 -> 15, biceps 9.5 -> 14.5,
pecho_inf 6 -> 10. Total 66 -> 84 series/semana, y nada supera las 20 por musculo.

`SPLITS["upper_lower_5"]` **hereda** los 4 DiaPlan del U/L
(`SPLITS["upper_lower"].dias_pesas + [Torso C]`) en vez de copiarlos, para que no
divergan. Layout `pesas = [1, 5, 3, 7, 6]` (emparejado posicionalmente) y
`libres = [2, 4]`.

### El bug que destapo: el press de banca plano 3 veces por semana

Al medir el split de 5 dias aparecio que **`Press de Banca con Barra` se
prescribia los TRES dias de torso** y el pecho SUPERIOR se quedaba en 0.8 series
ponderadas — practicamente cero. Es un fallo **preexistente** (en el U/L de 4
dias los dos dias de torso tambien hacian banca plana), solo que con 3 dias se
volvio evidente.

El mecanismo no es una rotacion mal puesta, y por eso no bastaba cambiar
`orden_pref`: el press militar del Bloque A etiqueta `pecho_sup: 0.25`, que
acumulado (x3 series = 0.75) deja al press inclinado en **0.6** de ganancia
marginal frente al **1.0** del plano. **No es un empate: el plano gana siempre.**
La causa de fondo es que `est_dia` es *por sesion* — el motor optimiza cada dia
en aislamiento y puede dejar una subregion a cero toda la semana, que es
exactamente lo contrario de su objetivo declarado («que ninguna subregion se
sobrecargue ni quede en cero»).

**Arreglo: `MAX_REPES_SEMANA = 2`.** Un mismo ejercicio de Bloque A/B no puede
aparecer en mas de 2 dias de la semana. El Bloque C ya tenia variedad garantizada
(`usados_c_semana`), A y B no tenian nada. Con 2 dias por foco (U/L de 4 dias,
PPL) el tope no se alcanza y el comportamiento es **identico** al de antes; con 3
dias del mismo foco obliga a que la 3a exposicion sea otro angulo — variacion con
intencion (Fonseca 2014).

Resultado: `pecho_sup` 0.8 -> **3.8**, el sabado pasa a press inclinado, y la
cobertura del catalogo sube de 95 a **96/98** alcanzables.

### Interaccion con el sistema de prioridades (no es un bug)

Torso C se diseno invirtiendo los bloques (empuje HORIZONTAL y tiron VERTICAL al
Bloque A) porque en el U/L de 4 dias esos dos patrones viven siempre en el Bloque
B y **nunca ven un Top Set**. Pero con «hombros» como prioridad, la promocion de
prioridad del Bloque B al A devuelve el empuje vertical a A y desplaza al pecho a
volumen. Es el sistema de prioridades funcionando: el usuario pidio hombros. El
dorsal si gana su dia pesado (dominadas en Bloque A el sabado) y el pecho gana
volumen por el tope semanal.

### Cero dias de descanso: decision explicita del usuario

Con 5 dias de gym y 2 de deporte la semana se queda **sin dia de descanso**. La
garantia de «al menos un dia de descanso real» sigue vigente para las configs sin
`deporte` (verificado: 0 de 825 sin descanso); aqui la decision es del usuario, y
su razon es que el basquet le sale suave. Los dias de deporte son sus dias
faciles de facto.

### Tests

**32**: el split existe con 5 dias y hereda los 4 del U/L sin divergir; torso 3x
/ pierna 2x; ningun dia de pierna en vispera del deporte; las dos piernas a 48 h;
**ningun ejercicio de A/B en mas de 2 dias** (barrido de 4 splits x 5 ciclos); y
con 3 dias de torso el pecho superior ya no queda en cero.

### Nota de metodo

La segunda vez que un error de medicion casi cambia una decision: contar *filas*
en vez de dias dio «3 ejercicios repetidos 3 veces» cuando en realidad el Top Set
y el Back-off son dos filas del mismo ejercicio. Medir por `(dia, ejercicio)`
unicos, no por filas.

## BM. Historial huerfano por cambios de nombre (2026-10-08)

Al preguntar el usuario si el cambio de split habia reiniciado el mesociclo (no:
`MES_INICIO` no se toca al cambiar de split, y es lo correcto — la progresion es
por ejercicio desde el historial, no por semana del ciclo) aparecio que el nuevo
dia de torso tenia **5 de 7 ejercicios sin peso sugerido**. Al investigar por que,
salieron dos cosas distintas.

### 1. Ejercicios que perdieron el historial por un renombre (arreglado)

El catalogo renombro ejercicios en tandas anteriores y el historial registrado
con el nombre viejo quedo **huerfano**: el motor no reconoce que son el mismo,
los presenta como nuevos y sin peso, y la referencia del usuario se pierde.

| Registrado como | Nombre actual | Referencia recuperada |
|---|---|---|
| Remo Sentado en Polea | Remo en Polea Baja Agarre Neutro | top set 35 kg |
| Remo en Maquina (T-Bar) | Remo en Punta (T-Bar) | top set 27 kg |
| Elevaciones Laterales | Elevaciones Laterales Mancuernas | (gana el registro mas reciente) |

`ALIAS_HISTORICOS` en `ejercicios_db.py` (fuente unica de los nombres) y
`nombre_canonico()` se aplica en `ultimas_y_records` **antes** de normalizar la
clave, asi que el historial antiguo alimenta al ejercicio actual. Solo se mapean
equivalencias claras (mismo movimiento y agarre): ante la duda, mejor sin peso que
con uno equivocado. El sabado, el remo en polea pasa de `None` a **25 kg**.

**Regla para el futuro:** renombrar un ejercicio del catalogo sin anadir su alias
rompe la progresion de quien ya lo entrenaba. El test 33 exige que cada alias
apunte a un ejercicio que existe.

### 2. Pesos en blanco por la rotacion de mesociclo (abierto)

La mayor parte de los pesos en blanco **no** son renombres: son ejercicios que el
usuario nunca ha hecho. Medido sobre el plan real:

| Ciclo | Ejercicios en la semana | Sin historial |
|---|---|---|
| 0 | 44 | 24 (54 %) |
| 1 | 42 | 25 (59 %) |
| 2 | 44 | 28 (63 %) |

La rotacion por mesociclo existe para evitar el tedio (Fonseca 2014), pero **cada
rotacion deja mas pesos en blanco**, y un principiante que todavia no calibra bien
el RPE es justo quien peor elige un peso de partida. Un estimador desde un
ejercicio analogo (mismo patron, mismo equipo) resolveria la mayoria, pero tiene
una ambiguedad previa que resolver: **no esta definido si las mancuernas se
registran por mano o en total**, y el historial sugiere que no siempre igual. Con
esa duda, estimar podria equivocarse x2. Queda abierto.

### Evidencia en produccion del bug del dia de deporte

El historial tiene **«Basquetbol» registrado como sesion el 24-09**: el usuario vio
la tarjeta rota (1 serie, 0 kg, slider de RPE) que se corrigio en la tanda BK y la
rellenó. Confirma que el bug era real, y que el `deploy/` corregido tiene que
subirse a InfinityFree.

## BN. Auditoria de futuro: todos los entrenos, todos los datos (2026-10-08)

Peticion: buscar los errores que podrian aparecer en el futuro o con otros tipos
de entreno. Metodo: en vez de revisar a ojo, un **barrido de invariantes** sobre
**13.440 semanas** (5 enfoques x 4 splits x con/sin deporte x 12 ciclos de
mesociclo x 4 duraciones x 7 variantes de semana: S1-S5, deload y las dos fases
del reingreso), mas pruebas de datos sucios. Queda como suite permanente:
`tests/test_barrido.py` (~15 s).

### 1. Seguridad: peso libre peligroso al fallo muscular en el Bloque C

El guarda que topa el peso libre a RPE 9 (`_intensidad_s34`) solo existia en el
Bloque B. En el C, en S3-S4, tocaba rest-pause o drop set **al fallo muscular**
con barra o mancuerna. El criterio correcto no es cuantos musculos trabaja el
ejercicio sino **que pasa al fallar**: un curl o una elevacion lateral se sueltan
y ya, pero en estos cuatro no:

| Ejercicio | Que pasa al fallar sin ayudante |
|---|---|
| Press Cerrado con Barra | la barra queda sobre el pecho/cuello |
| Press Frances con Barra EZ | «rompecraneos»: la barra cae hacia la frente |
| Sentadilla Sumo con Mancuerna | se rompe la postura abajo, con carga |
| Zancada Lateral con Mancuerna | valgo de rodilla, perdida de equilibrio |

Lista explicita `FALLO_LIBRE_INSEGURO` (como `BISAGRA_AXIAL`): en S3-S4 su
ultima serie va a RPE 9 de fallo tecnico. Los aislamientos seguros conservan su
tecnica de intensidad.

### 2. El dashboard decidia la semana con su propia copia de la logica

`_tabla_plan` reimplementaba el calculo de la semana **sin** la rampa de
reingreso ni el deload reactivo, que solo vivian en `main()`. Tras una pausa o
con fatiga alta, el dashboard mostraba un plan **distinto** del que se subia al
telefono. Ahora hay una unica `decidir_semana()` que usan los dos; cualquier
regla nueva se anade ahi y la ven ambos.

### 3. Datos sucios del movil

Ni la app ni `guardar_entreno.php` validaban rangos (el PHP solo valida el RPE,
y acepta la fecha que manda el cliente). Comprobado con datos deliberadamente
rotos:

| Dato | Antes | Ahora |
|---|---|---|
| Peso negativo (-20) | Top Set de **-17.5 kg** | se descarta |
| Typo 300 en vez de 30 | **302.5 kg** la semana siguiente, y la S4 intentaba superar 300 hasta 28 dias despues | se descarta como typo |
| Historial entero sin fecha valida | `fatiga_global` revienta (NaT) y no hay plan | sin plan de pausa, sin crash |
| RPE 0 u 11 | se tomaba como real | se trata como dato ausente |

`sanear_historial()` se aplica en las entradas (`ultimas_y_records`,
`fatiga_global`, `decidir_semana`). El typo se detecta como una serie de mas de
`TYPO_FACTOR = 2.5` veces la mediana de su ejercicio (con >= 3 registros):
ninguna progresion real multiplica la carga por 2.5 entre sesiones. **Aplicado al
historial real (174 filas): 0 descartadas**, asi que el plan del usuario no
cambia. Ademas `min="0"` en los campos de peso y reps del movil.

### 4. Logica que adivinaba por el NOMBRE del dia

- **Calentamiento del front**: buscaba «pierna», «torso»... en el nombre. Los dias
  de PPL se llaman en ingles (*Legs A*, *Push B*, *Pull A*), asi que **los seis
  caian en el calentamiento generico**: un *Legs A* con sentadilla pesada no
  proponia movilidad de tobillo ni cadera. Anadidas las claves en ingles.
- **`es_bombeo`**: bastaba con que el nombre acabase en «B», y *Full Body B* (que
  no tiene dia pareja) heredaba drop sets por accidente. Ahora exige un foco
  pareado (push/pull/pierna).
- **`_recortar_duracion`**: contaba como Bloque C todo lo que empezara por «C»,
  incluidos **C**ardio y **C**ore. Latente (un dia de cardio tiene 4 elementos y
  el cupo minimo es 5), corregido por prefijo `"C - "`.

### 5. La duracion se leia a escondidas de la config global

`generar_filas` recortaba siempre con la `duracion_min` de `config_usuario.json`,
aunque el plan viniera de otra config. Coherente en produccion, pero un plan de
90 min se recortaba con los 75 del usuario sin que el llamador lo supiera (e hizo
inutil la mitad del primer barrido). Ahora es un parametro; por defecto, la
config.

### Pendiente conocido (sin cambios)

Un usuario **sin historial** no tiene peso de partida en varios compuestos (hip
thrust, jalon, RDL, prensa). Ligado a la ambiguedad mancuerna por mano/total de la
tanda BM. El barrido lo reporta como INFO, no como fallo.

### Tests

34 (datos sucios), 35 (decision unica de semana), 36 (peso libre peligroso nunca
al fallo; Full Body B sin drop sets), 37 (la duracion viaja con el plan) y la
suite nueva `test_barrido.py`.

## BO. Peso de partida estimado para ejercicios sin historial (2026-10-08)

Resuelta la ambiguedad de la tanda BM: **el usuario registra las mancuernas como
PESO TOTAL de las dos.** Con eso se puede estimar el peso de partida de un
ejercicio nuevo desde uno analogo que si tiene historial (`estimar_peso`).

Reglas, todas orientadas a que **la primera sesion salga a RPE 6-7**: quedarse
corto se corrige solo con la doble progresion; pasarse, no.

- Solo desde un ejercicio del **mismo patron** de movimiento.
- Conversion por equipo: barra -> mancuernas x0.8 (dos mancuernas suman ~80 % de
  la barra por la estabilizacion), mancuernas -> barra x1.15. Maquina y polea solo
  desde la misma clase de equipo: sus palancas no son comparables.
- Margen de seguridad x0.85 y, si hay varios analogos, **el mas bajo**.
- **Compuesto solo desde compuesto**: la primera version estimo la prensa desde la
  extension de cuadriceps (17.5 kg, menos que el carro).
- **Una bisagra axial solo desde otra axial**: estimar el rumano desde el hip
  thrust se pasa en avanzados (el hip thrust puede doblarlo) justo donde la carga
  es espinal.
- **Nunca por debajo de la barra vacia** (20 kg olimpica, 10 kg EZ).
- La nota dice que es una estimacion y desde que ejercicio sale.

Efecto sobre el historial real: el ciclo 0 pasa de 11 ejercicios sin peso a 6; el
ciclo 1 rellena 9 y el 2 rellena 13. El sabado (Torso C) queda sin ninguna casilla
vacia: press militar con barra 25 kg, press de banca con mancuernas 22.5 kg
(total), press cerrado 20 kg. Los que siguen en blanco no tienen ningun analogo
fiable (abductores, aductores, gemelo de pie, patada de gluteo): mejor vacio que
inventado. Test 38.

## BP. Rediseño "Atleta" y paleta unificada móvil + dashboard (2026-10-08)

### Paleta

La del usuario: White, Fit Green, Fit Green 40%, Black 88%, Black. **Los hex
impresos en su imagen de referencia no correspondían a los colores** (p. ej.
«Fit Green #F1DFCF» es un beige; «Black #854627», un marrón): era una plantilla
sin actualizar. Se midieron los píxeles reales:

| Color | Real |
|---|---|
| White | `#FEF9F5` |
| Fit Green | `#AFFB05` |
| Fit Green 40% | `#CEEC8A` |
| Black 88% | `#1C1C1C` |
| Black | `#000000` |

En tema claro el lima **solo se usa como relleno**: como texto sobre blanco no se
lee, así que ahí el acento de texto es `#3D5A00` (móvil) / `#4F7A00` (dashboard).

### Estructura "Atleta" (móvil)

- **Una serie a la vez**: la primera serie pendiente se muestra en grande
  (`25 kg × 6-8 reps`, legible a un metro) con sus controles; las demás quedan
  plegadas en una línea (`20 kg · 12 · RPE 8`) y se abren tocándolas. Al marcar
  una serie se pliega y la siguiente pasa a ser la activa.
- **Anillo de progreso** en la cabecera y segmentos por serie en cada tarjeta.
- Borde lima en el ejercicio en curso; títulos en Inter 800 cursiva.
- Barra inferior con iconos de línea (SVG en línea, sin descargas).
- **«kg total»** en todo ejercicio con mancuernas: la convención del usuario
  queda escrita en la propia pantalla.

### Límites de InfinityFree / iPhone respetados

Sigue siendo estático; el CSS adelgaza (18 → 16 KB) y el JS crece +4 KB. Solo se
carga Inter desde Google Fonts, con la fuente del sistema de respaldo — **las
fuentes anteriores (Plus Jakarta, Lexend) estaban referenciadas pero nunca
cargaban**. Se eliminó `backdrop-filter` (coste de GPU en Safari; también hacía
fallar las capturas de verificación). Zonas táctiles ≥ 44 px, inputs a 16 px
(Safari hace zoom por debajo), márgenes seguros, `prefers-reduced-motion`. La
caché del service worker pasa a `gymtracker-v2` para purgar en el teléfono el
icono, el manifiesto y los bundles viejos.

### Dashboard

Misma paleta en `TEMAS` (Python) y en `assets/dashboard.css`, que tenía su propia
copia de los tokens y una docena de colores turquesa/azul marino escritos a mano
(botones, bordes, scrollbar, desplegables, rellenos de gráficas). Cero restos.

### Bugs encontrados al verificar visualmente

1. **El móvil seguía pidiendo «RPE 8-9 · deja 1-2 reps»** en los bloques B y C.
   Es la contradicción de la tanda BJ, corregida en el motor pero viva en
   `rpeObjetivoDe` del front: el móvil empujaba a la zona que bloquea la subida
   de peso. Ahora «RPE 7-8 · deja 2-3 reps». **Test 40** lee el TypeScript y
   falla si el objetivo del móvil vuelve a superar el RPE con el que el motor sube
   carga.
2. **El botón «Guardar entreno» funcionaba en días de descanso y de deporte**, y
   guardaba el pseudo-ejercicio como sesión. En el historial real había
   «Descanso Activo» ×4 y «Basquetbol» ×1. Bloqueado en el front («Hoy sin
   pesas») y filtrado en `sanear_historial`.
3. **Esos registros fantasma ocultaban una pausa.** De las 5 «sesiones» desde el
   reinicio, 3 eran fantasma: el usuario lleva **2 sesiones de gym en 16 días**
   (23 y 30 de septiembre), no 5. Esta semana no cambia (S2); la siguiente será
   S3 si entrena antes del lunes, o reingreso si pasan 12 días sin gym.
4. **`sanear_historial` (tanda BN) reventaba con índices repetidos** — lo que
   produce un `pd.concat` sin `ignore_index` — y tumbaba el planificador entero.
   Ahora trabaja sobre un índice limpio. **Test 39.**
5. El dashboard calculaba KPI y gráficas **sin** el saneamiento: un typo habría
   disparado la gráfica de tonelaje. Ahora usa el mismo filtro que el motor.

## BQ. Rediseño violeta + lima (lenguaje visual del tablero de referencia) (2026-10-09)

El usuario aportó un tablero de marca de referencia. Se adopta su **lenguaje
visual** (paleta, tipografías, degradado aurora, formas de píldora) manteniendo
la estructura "Atleta". **No se copian su logo ni su nombre**, que son marca
registrada (llevan ® y ™): el ícono sigue siendo la mancuerna de GymTracker.

### Paleta (medida en píxeles)

Esta vez los códigos impresos eran correctos **salvo uno**: la segunda muestra
violeta venía rotulada `#7D51FE` y en realidad es **`#5920FF`**.

| Rol | Color |
|---|---|
| Violeta / violeta intenso | `#7D51FE` / `#5920FF` |
| Lima / verde | `#AAFF00` / `#7AB800` |
| Negro / gris | `#141414` / `#333333` |
| Blanco / gris claro | `#FFFFFF` / `#F2F2F3` |

Regla de uso: **lima = lo que hay que hacer ahora** (guardar, check, serie
activa); **violeta = estructura e identidad** (pastilla de bloque, ejercicio en
curso, segmento en curso, anillo). En claro el lima solo como relleno y el
violeta intenso como acento de texto.

### Tipografía

**Anton** (condensada) para titulares y números grandes, **Encode Sans** para el
texto. Al ser condensada, los números suben de tamaño sin desbordar (72 px el
peso de la serie activa). `font-synthesis: none`: Anton tiene un solo peso y sin
esto el navegador inventaría una negrita falsa.

### Aurora

Degradado radial violeta → negro → lima (CSS puro, sin imágenes ni blur) en el
bloque grande de la serie activa, el cronómetro y los días de descanso/deporte.
La aurora es oscura en ambos temas, así que su texto va siempre en blanco.

### Dashboard

Misma paleta en `TEMAS` y `assets/dashboard.css`, mismas fuentes; KPI en Anton;
gráficas con línea lima sobre relleno violeta y récords en lima frente al resto
en violeta. **Regresión corregida:** Encode Sans es algo más ancha que Inter y
las 9 pestañas, con `flex-wrap`, se comprimían a 58 px y el texto se desbordaba
sobre la vecina. Ahora la barra se desliza en horizontal con cada pestaña a su
ancho natural.

### Verificación

iPhone 375×812 en oscuro y claro, flujo de completar serie con cronómetro, carga
real de las fuentes comprobada con `document.fonts.check`. En desarrollo el
service worker servía `/styles.css` antiguo desde caché (sin hash en el nombre);
en producción no ocurre porque los bundles llevan hash, y la caché pasa a
`gymtracker-v3` para purgar el ícono y el manifiesto anteriores.

## BR. Servidor dual: VM de Azure principal + PC local de respaldo (2026-10-08)

**Objetivo.** Un dashboard público accesible desde cualquier sitio y dos
servidores con la misma información: la VM genera la rutina cada lunes y, si
falla, la genera el PC.

**Una sola fuente de la verdad.** Los dos leen y escriben en la misma API de
InfinityFree, y ninguno guarda datos que el otro no vea. El historial de la VM
se refresca cada 3 h (`gymtracker-datos.timer`).

| Domingo (hora de México) | Dónde | Qué hace |
|---|---|---|
| 22:00 | VM (`gymtracker-motor.timer`, `Persistent=true`) | genera y sube la rutina de la semana siguiente |
| 23:30 | PC (tarea "GymTracker respaldo semanal", también al encenderse si estaba apagado) | lo comprueba y solo genera si falta |
| cuando quieras | PC, `python-engine/generar_rutina_manual.bat` | lo mismo a mano; opción 2 = regenerar aunque ya esté |

Los tres caminos ejecutan `respaldo_semanal.py`, que comprueba antes de
generar. Así, un arranque tardío (por ejemplo, la VM encendida el miércoles)
no rehace a media semana una rutina ya subida. En domingo se genera la semana
que empieza el lunes; cualquier otro día, la semana en curso. Las tareas
antiguas del PC «GymTracker Semanal» (domingo 20:00) y «GymTracker-Motor»
(domingo 21:00) generaban sin comprobar y antes que la VM. Quedan
deshabilitadas, no borradas.

**Detección del fallo.** `get_rutina_hoy.php` devuelve el plan más reciente
con `semana_inicio` ≤ la fecha pedida. Si la VM fallara, devolvería el plan de
la semana pasada, y comprobar solo que "hay filas" daría un falso OK. Por eso
`respaldo_semanal.py` compara el `semana_inicio` de cada fila con el lunes
buscado. Se comprobó contra el servidor real: para 2026-10-12 la comprobación
ingenua da True y la correcta da False.

**Config compartida.** Antes de generar, el respaldo copia por scp el
`config_usuario.json` de la VM, con la clave dedicada `id_gymvm` y
`BatchMode`. Si la VM no responde, usa la última copia local.

**Dashboard público.** gunicorn (1 worker y 4 hilos, porque la VM tiene
841 MB) detrás de Caddy, con certificado de Let's Encrypt, en
`https://20-150-209-104.sslip.io`. El acceso es abierto por decisión del
usuario.

**Despliegue.** `servidor/desplegar.sh` copia `.env` y la config, y luego
ejecuta `servidor/instalar_vm.sh`. Ese script es idempotente y corre
`test_motor.py` antes de activar nada: si las pruebas fallan, no despliega.

**Verificado (2026-10-08).**

- `gymtracker-dashboard` y `caddy` están activos. Responde HTTP 200 dentro de
  la VM y HTTPS 200 desde fuera.
- El planificador en la VM, en DRY_RUN contra InfinityFree, generó la semana
  2026-10-05 (S2/4) con 45 filas.
- La memoria usada es de 557 de 841 MB.

## BS. Funciones nuevas tras la comparativa con apps reales (2026-10-08)

Se compararon Hevy, Strong, Fitbod, RP Hypertrophy, Alpha Progression,
Boostcamp, Juggernaut AI y repos abiertos (wger, Liftosaur, Workout.cool).
Se implementó lo que encaja con los límites de InfinityFree (sin tareas
programadas y con sistema anti-bots) y de la VM (841 MB):

| # | Función | Inspirada en | Dónde vive |
|---|---|---|---|
| 1 | Encuesta de la sesión → volumen autorregulado por músculo | RP Hypertrophy | app + 2 PHP + `feedback.py` |
| 2 | Pestaña «Volumen»: series efectivas/semana vs MEV-MAV-MRV | Boostcamp Pro, RP | `volumen.py` + dashboard |
| 3 | Calculadora de discos y peso por mancuerna | Hevy, Alpha Pro, Liftosaur | app |
| 4 | Pantalla siempre encendida durante el entreno | Hevy | app (Screen Wake Lock) |
| 5 | Notas del motor visibles («Coach») + nota propia por ejercicio | Hevy, Strong | app + `get_notas.php` |
| 6 | Avisos push: rutina lista + recordatorio diario | — | app/SW + 3 PHP + `avisos.py` / `recordatorio.py` en la VM |
| 7 | Mapa de recuperación en descanso y deporte | Fitbod | app |
| 8 | Ajuste de las series siguientes según el RPE real | Juggernaut AI | app |
| 9 | Reloj de la sesión | Hevy, Strong | app |

**Encuesta (1).** Al empezar se preguntan las agujetas de la vez anterior por
músculo. Al terminar, el bombeo, la carga y si molestó alguna articulación. El
motor suma +1 serie por semana cuando te recuperas de sobra sin carga ni bombeo
extremos, y resta 1 si no te recuperas o la carga fue demasiada. El ajuste se
acumula dentro del mesociclo con tope [-2, +3] y se reinicia con cada mesociclo
nuevo. Nunca se aplica en deload ni en reingreso. Solo cambia ejercicios de
volumen (el Top Set y su Back-off no) y ninguna sesión crece más de 3 series.
El dolor articular reportado 1 vez deja un aviso y bloquea series extra; 2
sesiones con dolor en 3 semanas cambian el ejercicio por otro del mismo patrón.
El dashboard aplica los mismos ajustes, leyendo `feedback.csv` del export cada
3 h, así que muestra el mismo plan que recibe el teléfono.

**Pesos cargables (3).** La calculadora reveló que el motor sugería 41.25 kg en
barra, un peso que no se puede cargar. Ahora, en barra, se progresa de 2.5 en
2.5 y todo peso sugerido se redondea hacia abajo a un múltiplo de 2.5 (sin bajar
de la barra vacía). El back-off sale del Top Set ya redondeado.

**Notas (5).** Las notas del motor («Anterior: 25 kg x 6 @RPE 9», «Cerraste el
rango a RPE 9…») llegaban a la app pero nunca se mostraban. Ahora aparecen
como «Coach» en cada ejercicio.

**Avisos (6).** InfinityFree solo guarda las suscripciones; envía la VM con
VAPID. La clave privada vive en el `.env`, nunca en git. El contacto VAPID es
la URL del sitio, no un correo. En iPhone solo funcionan con la app instalada
(iOS 16.4+).

**Autorregulación en la sesión (8).** Se aplica con desvíos claros: RPE 2+
puntos por debajo del objetivo con el rango completo sube un salto; RPE 10 sin
llegar al mínimo baja ~10%. Los saltos son reales para cada equipo: barra 2.5,
mancuernas 5 en total (2.5 por mano), y 2.5 a una mano o en máquina. No toca
series editadas a mano, ni series al fallo, drop o rest-pause.

**Verificado:** 44 secciones de `test_motor`, incluidas las nuevas 41 a 44
(pesos cargables, encuesta, series efectivas, recordatorio), 35 de
`test_plan_qa` y el barrido de 13.440 semanas. En el navegador a 375 px se
comprobaron la calculadora, la encuesta (con su cola sin conexión), las notas,
el mapa de recuperación y el ajuste en la sesión. Del push se comprobaron las
claves, la firma VAPID y el cifrado aes128gcm. El envío real queda pendiente
de que los PHP estén subidos.

## BT. El entrenador: modelo de fuerza por ejercicio y atleta virtual (2026-10-09)

**El problema.** El motor solo miraba la última sesión de cada ejercicio y
técnica. Al cerrar el rango subía +2.5 pasara lo que pasara, y nunca bajaba en
volumen. Para comprobar si eso entrena bien hacía falta medirlo, no razonarlo.

**El atleta virtual (`simulador.py`).** Es un "gemelo digital" que entrena 20
semanas con lo que prescribe el motor:

- Su fuerza real sigue la curva %1RM–reps de la tabla RTS.
- Reporta el RPE con sesgo y ruido (Halperin 2022: la gente infravalora en ~1
  las reps que le quedan).
- Gana fuerza con rendimientos decrecientes y dosis-respuesta por series duras.
- Acumula fatiga y desentrena tras 4 semanas (Bosquet 2013).
- Sigue los ajustes que la app hace dentro de la sesión.

Hay 9 perfiles: intermedio, principiante, RPE ruidoso, sin sesgo, RPE siempre
8, arranque muy ligero, vacaciones, estrés e irregular. Las métricas son las de
un entrenador: series en zona (dentro del rango y a 0-4 del fallo), imposibles,
demasiado fáciles, series efectivas por semana, ganancia y saltos de más de un
escalón por encima del 20%.

**El modelo (`entrenador.py`).**

- e1RM por ejercicio con cada serie y su RPE (tabla RTS, escala RIR de
  Zourdos/Helms 2016), suavizado con una media exponencial.
- Las series con RPE < 6 cuentan como cota inferior.
- Sesgo de RPE asumido: 0.5.
- Desentrenamiento a partir de 4 semanas, con tope de -15%.
- Prescribe la carga exacta para el tope del rango al RPE objetivo. El Top Set
  sube de RPE 8 a 9 a lo largo del mesociclo.
- Límites por sesión: +10% normal, +15% de sondeo si sobraron 5+ reps, +30% si
  el dato es fiable (serie a ≤3 del fallo). Hacia abajo, -15%, o -30% si no
  llegó ni a la mitad del mínimo. Un escalón hacia abajo siempre se permite.
- Nunca contradice a la doble progresión: una subida ganada da al menos un
  escalón, y un fallo nunca sube. Sin evidencia (RPE dentro del objetivo) no
  baja.
- **Serie de calibración.** Si no sabe tu fuerza en un ejercicio, la última
  serie pide todas las reps posibles dejando 1-2 en reserva.
- **Deload por rendimiento.** Se adelanta si la mitad o más de los ejercicios
  de la última semana rinden 4%+ por debajo de su tendencia, contando solo las
  sesiones exigentes (un deload no dispara otro).
- **Estancamiento.** Ahora se mide por e1RM, no por tonelaje.
- **Aviso** si el RPE es siempre el mismo. En ese caso el modelo se aparta y
  vuelve la doble progresión clásica.

**Errores encontrados con el simulador y corregidos:**

- `peso_volumen` nunca bajaba.
- La regla de S4 copiaba "el mejor peso del mes" aunque con ese peso hubiera
  salido 1 rep (+43% de golpe).
- El back-off al 80% del Top Set dejaba 8-10 reps en reserva.
- Las mancuernas ligeras duplicaban el peso al subir un escalón (ahora van de
  1 kg por mano hasta 10 kg).
- El curl de muñeca de extensores, el ejercicio del codo, tenía el suelo de
  20 kg de la barra.
- El "récord del mes" se medía contra la fecha real y no contra la semana que
  se planifica.
- Truncar las series de más de 20 reps tiraba la señal de las calibraciones.
- Redondear tras el límite de bajada rompía el límite.

**Probado y descartado.** La replanificación diaria en la VM: 59% → 58% de
series en zona, porque el plan casi no repite ejercicio en la semana. La
calibración del sesgo con series al fallo daba el signo al revés por la fatiga
de las series previas.

**Resultado** (mismo simulador final, 3 semillas por perfil, motor anterior →
nuevo):

| Perfil | En zona | Imposibles | Demasiado fáciles | Efectivas/sem |
|---|---|---|---|---|
| intermedio | 67% → 82% | 7% → 3% | 21% → 12% | 41 → 50 |
| principiante | 68% → 76% | 9% → 6% | 19% → 13% | 41 → 46 |
| arranque muy ligero | 53% → 68% | 3% → 2% | 42% → 27% | 32 → 42 |
| estrés | 63% → 76% | 11% → 5% | 22% → 15% | 38 → 42 |
| irregular | 58% → 72% | 6% → 3% | 32% → 21% | 21 → 25 |

Los saltos de más de un escalón por encima del 20% quedan en el 2-3% de los
casos, todos de calibración. Corrección honesta: una primera medición daba al
motor anterior un 48% en zona. Eran 67% una vez que el simulador incluyó el
ajuste dentro de la sesión que ya hace la app.

**App.** Añadida la opción RPE 5 ("muy fácil, 5+ en reserva"): sin ella, una
carga ridícula se marcaba como 6 y no disparaba el sondeo. Los escalones de
mancuerna son ahora iguales a los del motor.

**Pruebas.** Sección 45 de `test_motor` (modelo) y `tests/test_simulacion.py`
(umbrales sobre los 9 perfiles, unos 2 minutos). `test_barrido` vuelve a tardar
unos 18 s tras cachear el catálogo y la config.

## BU. Resumen, entreno a prueba de cierres, bienestar, "Usar siempre" y despliegue automático (2026-10-09)

**Entreno en curso a prueba de cierres (IndexedDB).** Se encontró que el
entreno en curso NO se guardaba en ningún sitio hasta pulsar Guardar: si el
sistema cerraba la PWA a mitad (iPhone al cambiar de app), se perdía todo lo
marcado. Ahora `almacen.ts` (IndexedDB, con caída a localStorage) guarda una
foto en cada serie marcada, en cada ajuste y al salir de la app (`pagehide` y
`visibilitychange`), y la restaura al volver ("Recuperé tu entreno en curso: N
series"). Las colas de envío pendiente pasan de localStorage a IndexedDB
(migración automática) y se pide `navigator.storage.persist()`. Se verificó
recargando la página a mitad de un entreno: volvieron los pesos, las reps, el
RPE, las marcas y la alternativa elegida.

**Resumen al guardar.** Muestra series, volumen (kg × reps, sin las asistidas),
minutos y récords. Compara la fuerza estimada (1RM) y el volumen de cada
ejercicio con la última vez que se hizo. Después sigue la encuesta.

**Bienestar → motor.** "¿Cómo te sientes hoy?" y la nueva "¿Cómo dormiste?" se
envían al servidor (`feedback_sesion`, tipo `dia`). Con 3 o más días malos en la
última semana se adelanta la descarga (S2-S4); con 2, solo un aviso. Dormir mal
también activa el día suave en la app. Base: los cuestionarios subjetivos de
bienestar reflejan la carga mejor que los marcadores objetivos (Saw, Main &
Gastin 2016, Br J Sports Med).

**Catálogo único y "Usar siempre".** De las 214 alternativas que ofrecía la app,
solo 38 existían en el motor: lo elegido en el gym se registraba con nombres que
el motor no conoce (sin progresión ni volumen). Ahora la app sale del catálogo
del motor (`exportar_catalogo.py` → `catalogo.generado.ts`; una prueba falla si
se desincroniza): 498 de 498 alternativas existen. Botón "Siempre" →
`preferencia_ejercicio`. El motor aplica el cambio cada semana si el reemplazo
existe y es del mismo patrón, sin chocar con el mismo ejercicio en las mismas
semanas del día. "Volver a X" lo deshace. El dashboard usa las mismas
preferencias (`preferencias.csv` del export).

**Despliegue automático (`.github/workflows/desplegar.yml`).** En cada push a
`main` se ejecutan las 5 suites (motor, funcional, calidad del plan, barrido y
atleta virtual), se compila la app y se arma `deploy/` igual que el `.bat`, sin
`config.php`. Después se sube por FTPS (`ftpupload.net`, puerto 21) a `htdocs/`.
Si falla una prueba no se sube nada. Si no hay secretos FTP, solo prueba y
compila.

**Pruebas.** `test_motor`: sección 47 (bienestar) y 48 (preferencias y catálogo
al día). Las pruebas pasan en un checkout limpio, sin `.env` ni config, como en
GitHub.

## BV. Modo demo oculto (app y dashboard) y barra flotante en iOS 26 (2026-10-09)

**Barra flotante en iPhone.** En iOS 26, al cerrar el teclado (al escribir un
peso), el viewport queda encogido o desplazado y los `position: fixed` de abajo
(la barra de acciones y el cronómetro) se quedan a media pantalla. Es una
regresión de WebKit (foros de Apple, hilos 800125 y 800154). Mientras se
escribe, se ocultan. Al cerrar el teclado, si el viewport quedó mal, se fuerza
a WebKit a volver a medirlo ocultando y mostrando la raíz de la app,
conservando el scroll.

**Demo de la app.** Se entra con 5 toques al logo en menos de 3 s (o abriendo
`?demo=1`) y se sale con "Salir". Funciona así:

- `DemoApiService` sustituye a la API real: no hay red, y lo que se "guarda" se
  olvida.
- `localStorage` se reemplaza por memoria, e IndexedDB también, antes de
  arrancar la app.
- Los avisos push quedan bloqueados, para no tocar la suscripción real.
- Una barra permite elegir el día y ver cada tipo: torso, pierna, básquet,
  cardio y descanso.

Verificado:

- Tras usar la demo y guardar un entreno en ella, la racha, los récords, el
  "último guardado", la cola de envío pendiente y el entreno en curso reales
  quedaron idénticos.

**Demo del dashboard.** El título es un enlace invisible a `/demo`, que pone
una cookie; `/demo/salir` la quita. Con la cookie:

- Los datos son los del atleta virtual.
- El peso corporal, la configuración y la encuesta personales no se muestran.
- Los 5 callbacks que escriben (config, tema, peso, subir plan y actualizar
  datos) solo avisan.
- El plan y el mesociclo usan la config de la demo.

Lo protege `test_funcional` (8 pruebas de aislamiento).

**Datos.** `exportar_demo.py` hace entrenar 9 semanas al atleta virtual con
una config que tiene todos los tipos de día, y el motor planifica la semana
siguiente. Las fechas se guardan relativas al lunes, así que la demo nunca
envejece. Archivos: `demo.generado.ts` (app) y `demo_historial.csv`
(dashboard).

## BW. Demo con cualquier tipo de entreno y las 5 semanas del mesociclo (2026-10-09)

La demo de BV solo mostraba una config fija y una semana. Ahora enseña todo
lo que el motor sabe hacer.

**Motor de la demo (`demo_motor.py`).** Para cualquier config (5 enfoques × 4
splits, duración, prioridades, básquetbol sí/no), el atleta virtual entrena dos
mesociclos con ella y el motor planifica las 5 semanas del siguiente, de S1 Base
a S5 Deload. Corre dentro de `planificar.config_fija(...)`, un override por hilo
de `_cfg()`: no lee tu `config_usuario.json` (mancuernas, asistidas) y no
interfiere con el dashboard real que atiende otras peticiones al mismo tiempo.

- Tarda 3–7 s la primera vez por config.
- Queda en caché, con 16 configs como máximo.
- El escenario por defecto se precalcula al arrancar el dashboard.

**Dashboard.** En demo, Configuración muestra el formulario normal con la
config de la demo. "Generar y guardar plan" la guarda en la cookie
`gym_demo_cfg` (3 h) y nunca en el archivo. El historial, el plan y la pestaña
Mesociclo (S1–S5) salen de ese escenario. `/demo/salir` borra las dos cookies.

**API pública de la demo** (CORS abierto, solo datos simulados):

- `/demo/api/opciones` devuelve los enfoques, splits, duraciones y semanas.
- `/demo/api/escenario?enfoque=&split=&duracion=&prioridades=&deporte=`
  devuelve las 5 semanas × 7 días y el último mes de historial.
- Un valor desconocido cae al valor por defecto.

**App.** La banda de demo tiene:

- selectores de Enfoque, Split y Duración;
- botones S1–S5 con el nombre de la semana;
- los 7 días.

Lo elegido va en la URL (`?demo=1&enfoque=…&split=…&sem=…`), así que recargar
lo conserva. Los planes los pide a la API de la VM. Si la VM no responde, usa
`demo.generado.ts`, el escenario por defecto con sus 5 semanas, y avisa.
`demo.generado.ts` se carga con `import()` en un archivo aparte, así que la app
normal no crece. `demo_historial.csv` desaparece: el dashboard genera al vuelo.

**Verificación.**

- `test_funcional` tiene 17 pruebas de demo, entre ellas:
  - la config se guarda en la cookie y el archivo real queda intacto;
  - el mesociclo muestra S1–S5;
  - la API tiene CORS, devuelve 5 × 7 días, el S5 lleva menos series que el S4
    y tolera parámetros basura;
  - el respaldo TS está sincronizado.
- Se generaron las 20 combinaciones de enfoque × split: ninguna semana quedó
  vacía y el deload salió en todas.
- En el navegador se probó el cambio de semana, de split y de día, el aviso de
  "Generando…" y el respaldo sin servidor.

## BX. Nutrición fase 1: proteína del día y calorías adaptativas (2026-10-10)

**Por qué estas dos cosas primero.** La investigación que sustenta esta tanda arrojó tres conclusiones:

- **Proteína.** Lo que más pesa para el músculo es llegar a la proteína diaria. La ganancia de masa magra casi deja de crecer alrededor de 1.6 g/kg (Morton et al. 2018). En déficit conviene 2.3–3.1 g/kg (ISSN, Jäger et al. 2017).
- **Déficit.** Un déficit de ~500 kcal/día o más frena la ganancia de masa magra (Murphy & Koehler 2022).
- **Superávit.** Uno grande solo suma grasa: un superávit de 5 % dio el mismo músculo que uno de 15 % (Helms et al. 2023).

Registrar la comida ayuda, pero casi todos dejan de hacerlo con el tiempo. Por eso la app no pide pesar comida ni contar calorías: se anota la proteína **por porciones** y las calorías se ajustan con **la báscula**, que el usuario ya registra.

**App: "Proteína de hoy"** (botón 🍗 en la barra inferior; `nutricion.ts`, `proteina.component.ts`).

- Se toca una porción y suma; tocar lo anotado lo resta. Hay 17 porciones mexicanas (huevo, frijol, lentejas, soya texturizada, atún, sardina, pollo, tortilla…), con valores aproximados de USDA y SMAE.
- La marca **$** señala lo más barato por gramo de proteína según los precios de Profeco de 2026. Con 25 g de proteína como referencia: frijol ~$3, pollo entero ~$8, huevo ~$9.50, res ~$13.
- La meta (rango en g/día) la calcula el motor con tu peso y tu enfoque. Sin meta todavía, la app usa 120–150 g.
- El total del día se guarda en el teléfono (IndexedDB) y se manda al servidor 1.5 s después del último toque. Sin red queda pendiente y se reenvía al volver la conexión. Reenviarlo no duplica: es un upsert por fecha.
- En demo todo vive en memoria.

**API:**

- Tablas autocreadas `nutricion_dia` (una fila por día, con total y porciones) y `nutricion_meta` (una sola fila).
- Endpoints `guardar_proteina.php`, `get_nutricion.php` y `guardar_meta_nutricion.php`.

**Motor y dashboard** (`nutricion.py`).

- **Metas:** proteína = rango g/kg del enfoque × peso. Las kcal salen del punto medio de los macros del enfoque más los ajustes que aceptaste.
- **Calorías adaptativas:**
  - La tendencia se calcula como la pendiente de una recta sobre los pesajes de los últimos 21 días; necesita 8 o más pesajes y 10 o más días de rango. Es más estable que comparar dos medias semanales.
  - Si queda fuera del objetivo del enfoque, se sugieren entre ±100 y ±300 kcal/día hacia el centro del rango, con un botón **Aplicar**.
  - Después de aplicar un ajuste se esperan 14 días antes de sugerir otro.
  - Si la báscula está plana y la cintura baja, es recomposición y no se toca nada.
  - Si bajas demasiado rápido en recomposición, la sugerencia es comer **más**.
- **Proteína en el dashboard:** promedio de los últimos 7 días contra la meta, con ejemplos baratos de cuánto falta.
- **Cuándo se sube la meta:** al generar la semana, al guardar la configuración, al registrar tu peso y al aplicar un ajuste. Desde el dashboard se sube en segundo plano, para que la página no espere a InfinityFree.
- **Datos:** `exportar_local.py` baja `nutricion.csv` cada 3 h en la VM.

**Verificación.**

- `test_motor` §49 (12 pruebas):
  - las metas por enfoque;
  - la pendiente con ruido diario;
  - pocos datos;
  - subir, bajar y en rango;
  - bajar demasiado rápido en recomposición lleva a comer más;
  - la espera de 14 días y la recomposición;
  - la adherencia de 7 días.
- `test_funcional`: el panel de peso trae las tres tarjetas.
- En el navegador (vista móvil): las porciones suman y restan, la meta y el promedio se muestran, y la barra inferior con 4 botones deja caber "Guardar entreno". El dashboard se probó con datos sintéticos temporales.
- "Aplicar" acumula el ajuste y la fecha. En demo no escribe nada.

## BY. Nutrición fase 2: menú semanal barato con comida mexicana (2026-10-10)

**Objetivo.** Probar que se puede comer rico, sano y barato. Las apps que generan menús con presupuesto (Eat This Much, Fitia, MyFitnessPal Premium+) cobran y usan alimentos y precios de EE. UU. Aquí el menú sale de comida mexicana de diario con precios de México.

**Datos** (`alimentos_mx.py`, 35 alimentos).

- **Nutrimentos:** por 100 g, aproximados de USDA FoodData Central y tablas mexicanas. Las leguminosas, el arroz, la avena y la pasta van en seco.
- **Precios de Profeco 2026:**
  - huevo, frijol y pollo entero (promedios de mayo);
  - res, cerdo, leche, aceite, papa y frutas y verduras (canasta PACIC de septiembre).
- **Pollo entero:** se convierte a carne aprovechable con un rendimiento de ~65 %.
- **Lo demás es estimado** y lo dice en cada lugar. Se corrige en el dashboard y se guarda en `precios_alimentos.json`, que git ignora: solo guarda lo que cambiaste.

**Recetas** (`recetas_mx.py`, 47).

- Por tiempo de comida: 9 desayunos, 16 comidas, 13 cenas y 9 colaciones.
- Platillos de casa: huevos a la mexicana, tinga, lentejas guisadas, picadillo, enfrijoladas, soya a la mexicana, tostadas de atún, caldo de pollo…
- Cada receta trae porciones base y una o dos frases de preparación.

**Generador** (`menu.py`).

- **Búsqueda:** cada día prueba todas las combinaciones de desayuno × comida × cena × tamaño de porción (0.75×–2×) × colación, unas 70 mil, con numpy.
- **Criterio:** elige la más barata que queda a ±5 % de las kcal objetivo y llega a la proteína mínima. Ambas metas salen de `nutricion.metas`, así que el menú sigue a las calorías adaptativas de la fase 1.
- **Revisión real:** como huevos y tortillas se redondean a piezas enteras, se revisan los 600 mejores candidatos con sus totales **reales** ya redondeados y se toma el primero que cumple.
- **Variedad:**
  - cada repetición de una receta en la semana "cuesta" $9 de más;
  - cada receta tiene un tope de veces por semana (desayuno 3, comida y cena 2);
  - la comida y la cena del mismo día nunca repiten la proteína principal;
  - como máximo 4 huevos al día.
- **"Generar otro":** usa otra semilla, así que da otro menú.
- **Exclusiones:** "No como" carnes, pescado, lácteos o huevo, o alimentos sueltos.
- **Proteína en polvo:** solo si la activas, porque es lo más caro por gramo.
- **Si no se llega a la proteína con comida,** lo avisa en vez de inventar.

**Resultados** (precios de referencia):

| Enfoque y peso | Costo por semana | Al día | Kcal | Proteína |
|---|---|---|---|---|
| Recomposición, 73 kg | ~$380 | ~$54 | ~2,440 | ≥131 g |
| Definición, 80 kg | ~$700 | ~$100 | — | ≥184 g, con proteína magra y sin suplementos |
| Vegetariano, 70 kg | ~$370 | — | — | Algunos días quedan unos gramos cortos y se avisa |

**Dónde se ve:**

- **Dashboard, pestaña 🍽️ Menú:**
  - resumen con costo y promedios contra la meta;
  - los 7 días con comidas, ingredientes y preparación;
  - lista del súper con costo;
  - "No como" y suplementos;
  - "Generar otro menú";
  - tabla editable de precios.
- **App, botón 🍗 Comida:** vista Proteína / Menú, selector de día (abre en hoy), comidas y lista del súper. Sin red usa la última copia guardada.
- **Motor semanal:** genera y sube el menú junto con la rutina; si falla, la rutina sigue.

**API:** tabla autocreada `menu_semana` (una fila por semana, todo el menú en JSON, ~22 KB), con `guardar_menu.php` y `get_menu.php`.

**Demo.** La app trae un menú del atleta virtual generado con precios de **referencia**, así que tus precios nunca entran a la demo. En el dashboard demo se generan menús sin guardar nada.

**Verificación.**

- `test_motor` §50 (17 pruebas):
  - recetas válidas;
  - kcal y proteína en 4 configuraciones;
  - topes de receta y de huevo;
  - comida y cena sin repetir proteína;
  - la lista del súper suma exactamente lo de los 7 días;
  - el costo es coherente;
  - vegetariano y sin suplementos;
  - semilla determinista;
  - precios propios que solo guardan cambios;
  - cantidades legibles;
  - error claro si se excluye todo.
- `test_funcional`: el menú en demo no guarda nada y tus precios quedan intactos.
- Las 5 suites pasan.
- En el navegador (vista móvil), app y dashboard.

## BZ. Nutrición fase 3: calorías según el día y "Lo comí" (2026-10-10)

**Calorías por tipo de día** (`nutricion.kcal_por_dia`).

- **El total semanal no cambia:** es lo que decide si subes o bajas, y lo ajusta la fase 1. Lo que cambia es el reparto según lo que gasta cada día.
- **Tipos de día:** salen del plan de tu split. Pesas si hay bloques A/B/C; deporte si hay un bloque "Deporte"; cardio si hay "Cardio"; descanso en lo demás.
- **Gasto neto de la actividad** = (MET − 1) × kg × horas. Los MET vienen del Compendium of Physical Activities (Ainsworth 2011; Herrmann 2024):

  | Tipo de día | MET | Duración |
  |---|---|---|
  | Pesas | 4.5 (entre moderado 3.5 y vigoroso 6.0, porque la sesión incluye descansos) | La de tu sesión |
  | Básquetbol | 6.5 ("general") | La de tu config |
  | Cardio LISS | 4.0 | 40 min |

- **Reparto:** cada día recibe la meta más su gasto menos el gasto medio de la semana. Hay un tope de ±20 %, y lo que se recorta se reparte entre los días libres hasta que la semana sume exactamente 7 × la meta.
- **Para ti** (73 kg, 5 días de pesas y 2 de básquetbol de 90 min): pesas ~2,330 kcal y básquetbol ~2,610. El promedio queda exacto en 2,410.
- **Proteína:** es la misma todos los días.
- **Menú:** cada día apunta a su propia meta, y el día muestra su tipo.
- **Dashboard:** la tarjeta de calorías muestra el reparto por tipo de día.

**"Lo comí"** (app, menú de hoy).

- Cada comida del menú de hoy tiene un botón que suma su proteína al conteo del día. Se guarda como `menu_<tiempo>`, con los gramos como valor; el servidor acepta hasta 300 en esas claves.
- Tocar otra vez, o tocar su chip en Proteína, lo quita.
- En demo, el menú de muestra se mueve a la semana actual para que el botón aparezca.

**Lo que se rompió y se arregló.** Las pestañas Proteína/Menú de la fase 2 usaban la clase `.seg`, que ya existía para la barra de progreso de la sesión. Mis estilos la pisaban: la barra se deformaba y las pestañas se encimaban con el texto. La revisión de la fase 2 no lo vio.

- **Arreglo:** la clase ahora se llama `.comida-tabs`. Se comprobó que la barra de progreso vuelve a sus segmentos de 6 px.
- **Guarda nueva en `test_funcional`:** falla si un selector **nuevo** se define dos veces en `app/src/styles.css`. Las 11 repeticiones antiguas están revisadas y quedan permitidas. Se comprobó que detecta el caso de `.seg`.

**Verificación.**

- `test_motor` §51 (12 pruebas):
  - los tipos de día de los 3 splits;
  - el promedio semanal igual a la meta;
  - pesas > cardio > descanso, y básquetbol > pesas;
  - el tope del ±20 % aun con 5 h de deporte (esta prueba encontró que el reajuste lo rompía);
  - el menú sigue la meta de cada día.
- Las 5 suites pasan.
- En el navegador (vista móvil): "Lo comí" suma, se ve como chip y se quita.

**La app se quedaba con la versión anterior tras cada despliegue.** El service worker pedía `index.html` "a la red", pero con la caché HTTP normal del navegador. InfinityFree no manda `Cache-Control`, así que el navegador servía un `index.html` viejo, que apunta a los bundles viejos. Se comprobó en vivo: el servidor ya tenía `main-X3ZMGVL5.js` y la app seguía cargando el anterior.

Cambios:

- **`sw.js` v5:** la navegación usa `fetch(url, {cache: 'no-store', redirect: 'manual'})` y solo guarda respuestas normales.
- **`.htaccess`:** `Cache-Control: no-cache` para `index.html`, `sw.js` y el manifiesto.

## CA. Nutrición fase 4: lo práctico del día a día (2026-10-10)

Comparadas con MacroFactor, MyFitnessPal, Cronometer, Fitia, Eat This Much y Mealime, las fases 1-3 ya tenían lo "inteligente". Lo que faltaba era flexibilidad diaria, que es donde se sostiene o se abandona una dieta.

**Cambiar una comida** (como en Eat This Much o Mealime).

- `menu.py` da a cada comida hasta 3 alternativas del mismo tiempo. Deben quedar a ±12 % en kcal (±40 % en colaciones) y con al menos 85 % de su proteína (50 % en colaciones).
- No repiten la proteína de la otra comida fuerte ni se pasan del tope de huevo. Van de la más barata a la más cara.
- En la app, "⟳ Cambiar (n/m)" recorre las opciones. La elección se guarda en el teléfono y los totales del día se recalculan. Si ya la habías marcado con "Lo comí", su proteína se actualiza.
- El dashboard muestra "Otras opciones" bajo cada comida.

**Cocina por adelantado.**

- Lo cocido dura 3-4 días en el refri (USDA, *Leftovers and Food Safety*), así que hay dos tandas: domingo (para lunes a miércoles) y miércoles en la noche (para jueves a domingo).
- Cada tanda incluye leguminosas en olla (en seco, con tazas cocidas), arroz y pollo o pechuga para cocer y deshebrar.
- La app la recalcula con tus cambios (`menu-semana.ts`, con las mismas reglas que Python, gracias a la ficha `alimentos` que trae el menú).

**Lista del súper:**

- **"Ya tengo en casa":** tocas un renglón, se tacha y sale de la cuenta. Se guarda por semana en el teléfono.
- **"Compartir lista":** usa la opción de compartir del teléfono (Web Share) o, si no hay, la copia al portapapeles. No incluye lo que ya tienes.

**Comí fuera** (por qué Fitia gana en Latinoamérica: la comida local). 20 platillos de calle y fonda con proteína y kcal **aproximadas**: tacos al pastor y de asada, torta, comida corrida, pozole, enchiladas, chilaquiles, rostizado… Se anotan como porciones.

**Revisión semanal por push** (como el check-in semanal de MacroFactor). El domingo, tras generar la rutina, llega un aviso con:

- la proteína promedio contra la meta;
- la tendencia del peso;
- los días con creatina;
- qué hacer con las calorías: el mismo criterio de la fase 1.

**Creatina:** un ✓ diario, con racha. Es el suplemento con más evidencia: 3-5 g diarios, según la ISSN.

**Verificación.**

- `test_motor` §52 (10 pruebas):
  - alternativas válidas y ordenadas por costo, también en vegetariano;
  - la ficha de alimentos completa;
  - la cocina suma todo el frijol de la semana;
  - los días con creatina;
  - la revisión semanal, con datos y sin datos;
  - nunca "-0.00 %".
- Las 5 suites pasan.
- En el navegador (demo, 375 px) se probaron creatina, "comí fuera", cambiar, cocina y "ya tengo".
- Regresión: rutina, barra de progreso (`.seg`) y Guardar.

## CB. Nutrición fase 5: presupuesto, familia y nutrientes clave (2026-10-10)

**Presupuesto semanal** (`menu_presupuesto`, en $ para todo el hogar). El menú ya es el más barato posible con variedad. Si no cabe en tu tope, se cambia variedad por precio en tres pasos: castigo por repetir al 50 %, 20 % y 0 %, y topes de uso +1 y +2. Se queda con el primero que cabe. Si ninguno cabe, avisa cuál es lo mínimo posible con tus calorías y tu proteína (para ti, ~$334/semana) en vez de recortar comida.

**Cocino para la familia** (`menu_adultos`, `menu_ninos`). La lista del súper y la cocina por adelantado se multiplican por adultos + 0.6 × niños (aproximado). Tu menú, tus calorías y tu proteína no cambian.

**Fibra, hierro y calcio.**

- Se agregaron a los 35 alimentos, aproximados de USDA. La tortilla nixtamalizada aporta calcio por la cal.
- Cada comida y cada día los suma, y la semana los compara con estas referencias:
  - fibra ≥ 25 g (OMS) e ~14 g por cada 1,000 kcal (Dietary Guidelines 2020-2025);
  - hierro: 8 mg hombres y 18 mg mujeres de 19-50 años (NIH ODS);
  - calcio: 1,000 mg (NIH ODS).
- Los consejos solo sugieren lo que sí comes. Siempre recuerda que el hierro del frijol se absorbe mejor con vitamina C.
- Tu menú: fibra 52 g, hierro 20 mg y calcio 1,317 mg al día.

**Encontrado por las pruebas.** Excluir lácteos y pescado (alguien con intolerancia a la lactosa) dejaba **sin menú**: con pocas recetas, los topes de variedad bloqueaban todos los días.

- El generador tiene dos etapas finales que relajan la variedad: repetir recetas o la misma proteína en comida y cena. El tope de huevo nunca se relaja. Si se usan, se avisa.
- Se agregaron 3 desayunos sin huevo ni lácteos: avena con crema de cacahuate, tacos de frijol con nopales y tacos de soya.
- Resultado: hasta un menú 100 % vegetal funciona: **$306/semana, cumpliendo la proteína con soya y frijol**.

**Verificación.**

- `test_motor` §53 (11 pruebas):
  - presupuesto amplio, justo e imposible;
  - kcal y proteína se mantienen aunque baje la variedad;
  - factor de familia en la lista y en la cocina;
  - promedios de nutrientes y sus referencias;
  - aviso de calcio sin lácteos.
- Las 5 suites pasan.
- Navegador (375 px): app y dashboard.

## CC. Peso corporal en la app y en MySQL (2026-10-10)

**Problema.** Las calorías adaptativas (`nutricion.evaluar`, `tendencia_pct_sem`) y la revisión del domingo dependen de la tendencia del peso, pero el peso solo se podía registrar en el dashboard y vivía en `python-engine/peso_corporal.csv` de la VM, **sin respaldo**. Sin pesajes, ninguna de las dos se activaba nunca.

**API (InfinityFree).**

- Tabla `peso_corporal` (fecha PK, peso, cintura opcional), autocreada como las de nutrición (`peso_tabla.php`) y en `schema.sql`.
- `guardar_peso.php`: POST `{fecha, peso 30-250, cintura 40-200 opcional}`, upsert por fecha. Sin cintura conserva la que ya hubiera ese día (`COALESCE`): pesarte otra vez no borra la cintura.
- `get_peso.php?dias=N` (60 por defecto, tope 3650).

**App: "⚖️ Peso de hoy"** en la vista Proteína del panel Comida.

- Peso y cintura opcional; "Anotar" / "Corregir" (un pesaje por día).
- Sin internet: queda en el teléfono (IndexedDB, `peso-pendiente`) y se reenvía al volver la red o al abrir la app, igual que la proteína. Solo se borra de la cola si no cambió mientras viajaba.
- Muestra la tendencia con **la misma cuenta que el motor**: recta sobre los pesajes de los últimos 21 días, con al menos 8 pesajes y 10 días de rango. Si faltan, dice cuántos pesajes más hacen falta.
- Modo demo: el atleta virtual trae 3 semanas de pesajes y lo que anotes queda solo en memoria.

**Motor y dashboard.** La fuente pasa a ser MySQL.

- `exportar_local.py` (cada 3 h en la VM) baja todos los pesajes a `peso_corporal.csv` y guarda un backup fechado (`backups/peso-AAAA-MM-DD.csv`, últimos 30), como el historial.
- Antes de reescribir el CSV sube a MySQL las fechas que **solo** estén en el CSV local. Así se migra una sola vez lo que hubiera en la VM (hoy no hay nada) y se recupera un envío del dashboard que haya fallado. Si una fecha está en los dos, gana MySQL. Si el servidor no responde, el CSV no se toca.
- El último pesaje pasa a `peso_corporal` de la config y la meta de proteína/kcal se vuelve a subir (`nutricion.subir_meta` sigue usando el último peso), aunque lo hayas anotado en la app.
- "Guardar" del dashboard escribe el CSV y además lo manda a la API (en segundo plano).
- La revisión del domingo ahora también recibe la tendencia de la cintura, para detectar la recomposición.

**Verificación.**

- `test_motor` §54 (17 pruebas), con un servidor simulado que hace lo mismo que los PHP:
  - migración: sube solo las fechas locales, una sola vez, con su cintura;
  - si una fecha está en los dos lados, gana MySQL;
  - servidor caído o respuesta HTML del antibot: el CSV local no se toca;
  - si la subida falla, lo local se queda para reintentar;
  - backup fechado, el último peso pasa a la config y la meta se resube (solo si cambió);
  - con 21 pesajes las calorías adaptativas ya salen de `pocos_datos`;
  - la revisión del domingo detecta la recomposición con la cintura.
- `test_funcional`: "Guardar" del dashboard escribe el CSV y llama a la API (simulada).
- Las 5 suites pasan y `npx ng build` compila sin avisos.
- API en vivo, sin escribir datos: `get_peso.php` → `{ok, pesos: []}` (la tabla se creó sola); peso 10 y fecha inválida → 400; sin token → 401.
- VM actualizada: `exportar_local` deja `peso_corporal.csv` y `backups/peso-2026-10-10.csv` (0 pesajes; no había CSV que migrar).
- Navegador a 375 px:
  - demo: anotar 74.6 kg + 83 cm, corregir a 74.4 sin cintura (la conserva), peso 10 rechazado, tendencia visible;
  - app real (bundle nuevo `main-5A3MEAC2.js`, sin anotar nada): bloque con "Con 8 pesajes más se ve tu tendencia" y `get_peso.php` 200;
  - en las dos siguen funcionando la rutina del día, la barra `.seg`, Guardar, Historial, Semana y Comida (Proteína y Menú), sin scroll horizontal.

## CD. Menú de ~50 opciones por tiempo, dietas DASH y mediterránea, más proteína o carbohidratos (2026-10-10)

**Pedido.**

- Unas 50 opciones de desayuno, 50 de comida y 50 de cena.
- Poder cargar el menú a proteína o a carbohidratos.
- Tipos de dieta, en especial **DASH**, que es la que sigues.

**Catálogo.**

- `alimentos_mx.py`: de 35 a **69 alimentos**. Los precios de los nuevos son estimados (corrígelos en el dashboard). Nuevos:
  - leguminosas: garbanzo, habas y tofu;
  - origen animal: claras, res magra, tilapia, camarón, leche descremada, yogur griego y requesón;
  - cereales: arroz y pasta integrales, pan integral, amaranto, camote y elote;
  - 14 verduras y frutas;
  - grasas: nuez, almendra, chía y aceite de oliva.
- Todos traen **grasa saturada y sodio** por 100 g, aproximados de USDA FoodData Central. El sodio es el del alimento, sin la sal que se agrega al cocinar.
- `recetas_mx.py`: de 48 a **174 recetas**: 50 desayunos, 51 comidas, 50 cenas y 23 colaciones. Van de 210 a 781 kcal y de 10 a 50 g de proteína por plato, para que haya combinaciones en todo el rango de calorías.

**Tipos de dieta** (`menu_dieta`):

| Dieta | Cambia ingredientes | Reglas que el generador respeta |
|---|---|---|
| Mexicana (Plato del Bien Comer) | — | Las de siempre (kcal, proteína, variedad) |
| **DASH** (NHLBI) | leche → descremada, arroz y pasta → integrales, res → magra, pollo → pechuga, queso fresco → panela | Sodio ≤ 2,300 mg/día (o **1,500** con `menu_sodio_max`); grasa saturada ≤ 7 % de las kcal; ≥ 600 g de verdura y fruta (≈ 4-5 + 4-5 porciones); 2-3 lácteos bajos en grasa; carne roja ≤ 2 veces/semana |
| Mediterránea (pirámide de la Fundación Dieta Mediterránea, PREDIMED) | aceite → de oliva, res → magra | Grasa saturada ≤ 9 %; ≥ 500 g de verdura y fruta; pescado o mariscos ≥ 2 veces/semana; carne roja ≤ 1 vez/semana |

- **DASH:** las porciones y los límites de sodio son los del plan de 2,000 kcal del NHLBI:
  - granos 6-8, verduras 4-5, frutas 4-5 y lácteos bajos en grasa 2-3 al día;
  - carnes ≤ 6 oz al día;
  - nueces y leguminosas 4-5 a la semana.
- El 7 % de grasa saturada es un criterio conservador; las Guías Alimentarias de EE. UU. piden < 10 %.
- Si excluiste lácteos, la regla de lácteos se marca "los excluiste" (no como falla). Se sugiere cubrir el calcio con tofu, sardina, chía, almendra o tortilla.

**Énfasis** (`menu_enfasis`):

- "Más proteína" pide el tope del rango de proteína de tu enfoque, no solo el mínimo.
- "Más carbohidratos" pide el tope del rango de carbohidratos del enfoque (g/kg × peso), para semanas de mucho entreno o deporte.
- Las kcal del día no cambian: lo que sube de un macro baja de otro.

**Cómo lo arma** (`menu.py`).

- **Selección del día.** Con ~50 recetas por tiempo, probar todo serían ~18 millones de combinaciones al día, así que cada día entran 18 por tiempo (~1 s por menú):
  - las 5 más baratas por kcal;
  - las 3 con más kcal y las 2 con más proteína, para que alcance a 3,500+ kcal;
  - las 4 que mejor cumplen la dieta;
  - las 4 con más proteína o carbos, si hay énfasis;
  - el resto al azar.
- **Etapas:** dieta completa con énfasis → dieta básica (sodio, saturada, verdura mínima) → sin énfasis → sin dieta → sin proteína → sin variedad. Lo que se suelta se avisa.
- **Pescado de la mediterránea:** se reparte en la semana (martes y viernes, o cuando ya no alcanzan los días).
- **"Cambiar":** las alternativas respetan el sodio que le queda al día y el tope de carne roja.
- **Variedad:** cada comida y cena sale como mucho una vez a la semana, y cada desayuno dos veces. Un poco de azar por receta hace que cada semana sea distinta.

**Encontrado al probar.**

- **Costos ×100.** Mi primer vector de costos multiplicaba el precio ×100. El costo aplastaba la variedad y las reglas de la dieta:
  - DASH no llegaba a los lácteos;
  - la mediterránea salía con 0 pescados;
  - otra semilla daba el mismo menú.

  Ya está corregido.
- **Sin menú para 95-110 kg.** Con 3,600+ kcal no había combinación posible:
  - se agregaron porciones de 2.25× y 2.5×;
  - las recetas más llenadoras siempre entran a las 18 del día.

  En un barrido de 225 perfiles, ninguno se quedó sin menú.

**Resultado** (recomposición, 73 kg):

| | $/semana | Recetas distintas | Sodio máx./día | Saturada | Verdura+fruta |
|---|---|---|---|---|---|
| Mexicana | ~$350 | 21 | — | 5 % | ~410 g |
| DASH | ~$405 | 24 | < 1,700 mg | 4 % | ~630 g |
| Mediterránea | ~$375 | 24 | — | 5 % | ~570 g |

Comparado con la versión anterior (mismo perfil y semana): antes $358, 22 recetas y 28 alimentos en la lista; ahora $352, 23 recetas y **37 alimentos** en la lista. Cuesta lo mismo, pero hay más cosas distintas que comprar (y más paquetes que se usan a medias). Con presupuesto (`menu_presupuesto`), se cambia variedad por precio.

**Dashboard y app.**

- La pestaña Menú tiene "Tipo de dieta" (mexicana, DASH 2,300, DASH 1,500, mediterránea) y "Énfasis".
- El resumen y la app muestran:
  - la dieta;
  - cada regla con ✓/✗;
  - los carbohidratos del día;
  - el sodio sin sal de mesa.

**Verificación.**

- `tests/test_menu.py` (nuevo, en el CI, 33 pruebas):
  - 50 opciones por tiempo;
  - cada regla de DASH y DASH 1,500, también en las alternativas;
  - mediterránea con pescado y aceite de oliva;
  - sin lácteos o sin pescado, no se inventan;
  - más proteína y más carbohidratos sin mover las kcal;
  - otra semilla = otro menú;
  - barrido de 108 perfiles sin quedarse sin menú.
- `test_motor`: "si excluyes todo" ahora también excluye garbanzo, habas y tofu.
- Las 6 suites pasan y `npx ng build` compila.
- Dashboard a 375 px en demo, sin tocar tu configuración:
  - los dos menús desplegables se leen completos;
  - "DASH" genera un menú con todas las reglas en ✓;
  - no hay scroll horizontal.

## CE. Menú comparado con apps probadas: sal en DASH, lista más corta y "No me gusta" (2026-10-10)

**Por qué.** Comparé el menú de la tanda CD con apps de planes de comida ya probadas (Eat This Much, Mealime) y con ensayos de apps DASH. Salieron tres huecos reales.

**1. La sal en DASH.**

- **Hueco:** el límite DASH (2,300 o 1,500 mg) es de todo el sodio del día, pero el menú solo contaba el de los alimentos, no la sal de cocinar. En el menú real de la VM hubo un día con 2,089 mg solo de alimentos: quedaban ~0.5 g de sal para todo el día.
- **Evidencia:** en el ensayo DASH Cloud (59 mujeres, 3 meses), las dos ramas siguieron en ~3,000 mg de sodio al día, arriba de la meta. Anotar lo que comes y recibir una calificación DASH no lo bajó.
- **Cambio:**
  - Se reserva la sal de cocinar. Con 2,300 mg, los alimentos quedan en ≤ 1,500 mg y caben 2 g de sal (⅓ de cucharadita). Con 1,500 mg, los alimentos quedan en ≤ 1,200 mg y caben 0.75 g de sal (⅛ de cucharadita).
  - Cada día dice "🧂 Sal para cocinar hoy: hasta X g", en gramos y en cucharaditas (app y dashboard).
  - Las alternativas de "Cambiar" respetan el mismo límite.

**2. La lista del súper (como Mealime).**

- **Hueco:** con 50 opciones, la lista subió de 28 a 37 alimentos distintos, con más paquetes usados a medias.
- **Referencia:** Mealime arma la semana con recetas que comparten ingredientes para reducir el desperdicio.
- **Cambio:** el generador cobra $5 virtuales por cada ingrediente que aún no está en la lista de la semana. Así prefiere recetas que reusan lo que ya compraste.
- **Medido** (12 menús: mexicana, DASH, mediterránea y definición, con 3 semillas cada uno):

  | | Recetas distintas | Cosas en la lista | Costo (por gramos) |
  |---|---|---|---|
  | Sin reusar | 25.2 | 34.1 | $431 |
  | Reusando ($5) | 23.8 | **27.7** (–19 %) | $447 (+4 %) |

  El costo por gramos sube 4 %, pero ese número no ve los paquetes que se quedan a medias.

**3. "No me gusta" por receta o alimento (como Eat This Much).**

- **Hueco:** solo se podían excluir grupos completos (carnes, lácteos…).
- **App:** botón 👎 en cada comida.
  - La marca y la cambia por otra opción en ese momento.
  - "Cambiar" ya no la ofrece.
  - Sin internet, se guarda en el teléfono y se manda después.
- **Dashboard:** "No me gustan estas recetas" y "No como estos alimentos", con buscador.
- **API:** `guardar_no_me_gusta.php` y `get_no_me_gusta.php`, con la tabla `menu_no_me_gusta`, que se crea sola.
- **Motor:** `generar_y_publicar` baja la lista antes de generar y deja una copia en `no_me_gusta.json`. Las recetas marcadas no salen ni en el menú ni en "Cambiar", y los alimentos marcados se excluyen.

**Lo que no cambié, y por qué.** La lista de reglas con ✓/✗ se queda como información. En DASH Cloud, una calificación DASH de 0 a 9 con las metas cumplidas y fallidas no mejoró la adherencia, y a los participantes no les motivó. En Nourish (301 adultos, app con metas, mensajes y coach), la puntuación DASH a los 6 meses no fue distinta a la del grupo control. No hay que esperar que la lista haga cumplir la dieta.

**Verificación.**

- `tests/test_menu.py` (47 pruebas):
  - DASH deja ≥ 2 g de sal y los alimentos ≤ 1,500 mg cada día; alimentos + sal = 2,300;
  - DASH bajo en sodio: alimentos ≤ 1,200 mg;
  - medidas en cucharaditas;
  - reusar ingredientes deja ≥ 10 % menos cosas sin bajar de 18 recetas;
  - la receta marcada no sale ni en "Cambiar" y el alimento marcado en ninguna receta;
  - una copia local rota se ignora;
  - el dashboard manda a MySQL solo lo que cambió.
- PHP sin errores de sintaxis (`php -l`). Las 6 suites pasan y `npx ng build` compila.
- App en demo a 375 px: 👎 cambia la comida en el momento, "Cambiar" pasa por las opciones 2→3→4 sin volver a la marcada y no hay scroll horizontal.

## CF. Estrategias para ganar músculo, recomposición o perder grasa (2026-10-10)

**Antes que nada.** Para el músculo y la grasa, lo que más pesa es el **total** de kcal y de proteína, y eso ya lo pone tu enfoque:

- proteína de 1.6 a 2.5 g/kg;
- superávit, mantenimiento o déficit según el enfoque;
- calorías adaptativas.

No hay una "dieta" que gane por sí sola. Lo que se agregó son las dos estrategias con más respaldo para acomodar el día. Se combinan con cualquier dieta (DASH, mediterránea…) y énfasis.

**Proteína repartida (ganar músculo y recomposición).**

- ≥ 0.4 g/kg de proteína en desayuno, comida y cena, más una colación con ≥ 0.24 g/kg (tope 20 g): 4 tomas al día.
- **Evidencia:**
  - Schoenfeld y Aragon (2018, JISSN): ~0.4 g/kg por comida en al menos 4 comidas para maximizar la síntesis de músculo. Ellos mismos dicen que el total del día manda y el reparto es secundario.
  - Moore et al. (2015): ~0.24 g/kg por toma en adultos jóvenes.
  - El tope de 20 g para la colación es la dosis clásica en la que la síntesis se aplana con proteína rápida.
- **Con 73 kg:** ≥ 29 g por comida y una colación de ≥ 18 g.
- **Nota:** "Si cenas temprano, come la colación antes de dormir."

**Saciedad (perder grasa).**

- La misma proteína por comida: es el macro que más llena y cuida el músculo en déficit.
- Fibra ≥ 14 g por cada 1,000 kcal: en POUNDS Lost, el aumento de fibra fue el mejor predictor de la pérdida de peso y de la adherencia. Es una asociación, no prueba causa.
- ≥ 500 g de verdura y fruta, que llenan con pocas kcal.
- Grasa ≤ 30 % de las kcal: Helms, Aragon y Fitschen (2014) recomiendan 15-30 % en definición.

**Automática.** Por defecto (`menu_estrategia: "auto"`), definición usa saciedad y recomposición, volumen, fuerza y powerbuilding usan proteína repartida. Se cambia en el dashboard ("Estrategia para tu objetivo") o se apaga con "Ninguna".

**Encontrado al probar.**

- **Colaciones:** casi ninguna llegaba a 18 g de proteína (la de huevo 12.6 g, la de requesón 11.8 g). Proteína repartida fallaba toda la semana. Se agregaron 6 colaciones de diario:
  - tostadas de atún (28 g);
  - soya a la mexicana (20 g);
  - yogur griego con fresas (20 g);
  - licuado de leche descremada, avena y cacahuate (19 g);
  - tres huevos cocidos (19 g);
  - tostadas de requesón (19 g).
- **95 kg o más:** la colación pedía 23 g y solo la de atún llegaba. Se puso el tope de 20 g.
- **Costo:** DASH + proteína repartida cuesta más que DASH solo (~$475 contra ~$410 a la semana con 73 kg). Llegar a 29 g en cada comida obliga a más pechuga, atún y lácteos. Si el presupuesto aprieta, "Ninguna" o el tope de presupuesto lo bajan.

**Lo que no se agregó, y por qué.**

- **Ayuno o ventana de comidas:** en Liu et al. (2022, NEJM) no dio más pérdida de peso que la misma restricción de calorías. Además choca con las 4 tomas de proteína.
- **Keto:** no pierde más grasa a largo plazo y le quita carbohidratos al entreno.
- **Ciclado de carbohidratos:** las kcal ya cambian según el tipo de día (fase 3). No hay evidencia de que ciclar más ayude a la composición corporal.

**Verificación.**

- `tests/test_menu.py` (57 pruebas), lo nuevo:
  - "auto" según el enfoque;
  - con proteína repartida, cada comida ≥ 0.4 g/kg y la colación ≥ 0.24 g/kg los 7 días, sin avisos;
  - "Cambiar" también llega a la proteína por comida;
  - las kcal no se mueven;
  - saciedad cumple fibra, verdura y grasa;
  - DASH o mediterránea + proteína repartida cumplen todas sus reglas a la vez;
  - el barrido de 108 perfiles (ya con estrategia) nunca se queda sin menú.
- Las 6 suites pasan y `npx ng build` compila.
- Dashboard en demo: el selector nuevo y la línea "🥗 DASH · Equilibrado · 💪 Proteína repartida", sin ✗.

## CG. "Mi semana": mover cualquier día y acomodar lo demás por recuperación (2026-10-19)

**Problema (reportado con captura, lunes 19 oct).**

- **Sin cambio directo:** querías cambiar el básquet de mañana a hoy y entrenar mañana, y la app no tenía forma.
- **Los demás días quedaban mal acomodados:** terminaste con torso el miércoles y el jueves seguidos.

**Causas.**

1. "Descansar aquí" solo intercambiaba con *el* día de descanso, que buscaba por nombre ("descanso"). Tu semana no tiene descanso: son 5 días de gym y 2 de básquet. Así que caía al valor por defecto, la sesión 4, que era el básquet del jueves. Cada toque intercambiaba con donde estuviera ese básquet, y tres toques dejaron básquet lunes y martes, Torso A el miércoles y Torso C el jueves.
2. No había ninguna regla de recuperación, y los días de deporte no se podían mover a propósito.

**Cambio.**

- **"Mover" en cualquier día de hoy en adelante**, incluidos básquet y descanso: tocas "Mover" y luego "Aquí" en el destino. Hoy tiene además "⇄ Con mañana". Los días pasados no se mueven.
- **Lo demás se acomoda solo** (`semana-plan.ts`):
  - Cada sesión tiene su carga por músculo: series del ejercicio, el músculo principal ×1 y los secundarios ×0.5 (`musculosDe`). El básquet cuenta como gemelos 4, cuádriceps 3 y glúteos 2, igual que el mapa de recuperación.
  - Dos sesiones "chocan" si repiten un músculo antes de que se recupere: 72 h los grandes (pecho, dorsales, cuádriceps, isquios, glúteos, lumbar) y 48 h los demás, con caída lineal. Repetir al día siguiente pesa el doble.
  - Se prueban **todos** los órdenes posibles de los días de gym que siguen (como mucho 5! = 120) y se queda el que menos choca.
  - **Qué no se toca:** días pasados, hoy (salvo que lo muevas tú), lo que ya moviste a mano y el deporte (salvo que lo muevas tú).
  - Mover una sesión "cuesta" 2, para que solo cambie lo que de verdad ayuda. El lunes siguiente cuenta a la mitad.
- **⚠️ por día** cuando un músculo se repite con menos de 48 h, por ejemplo "Dorsales y Hombros sin 48 h de descanso". Lo que tú eliges manda, pero el mensaje lo avisa.
- **"Restaurar"** vuelve al plan del motor.

**Tu caso** (semana real del 19 oct). "⇄ Con mañana" el lunes deja la semana así:

| Lun | Mar | Mié | Jue | Vie | Sáb | Dom |
|---|---|---|---|---|---|---|
| Básquet | Torso A | Pierna Bombeo | Básquet | Torso Bombeo | Pierna A | Torso C |

Sin torso ni pierna dos días seguidos. El choque baja de 50.7 (solo intercambiar) a 28.8.

**Ajustes encontrados al probar.**

- **El aviso salía a 48–72 h:** con 3 días de torso en 7 días a veces no se puede dar más. Ahora el aviso sale solo con menos de 48 h; el acomodo igual prefiere 72 h cuando se puede.
- **"No mover" pesaba demasiado poco** (0.3): movía cosas por detalles (intercambiaba Pierna A y Pierna Bombeo por las pantorrillas después del básquet, una mejora de 3).
- **"No mover" también llegó a pesar demasiado** (1.0 sin el doble del día siguiente): prefería dejar torso viernes y sábado seguidos con tal de mover menos.

Con "repetir al día siguiente ×2" y "mover = 2" quedan bien los tres casos: el plan del motor no se toca, tu caso se arregla y la semana rota de la captura también.

**Verificación.**

- `app/tests/semana-plan.test.ts` (18 pruebas, en el CI después de compilar):
  - tu caso: no toca lo que pediste ni el básquet del jueves, sin torso ni pierna seguidos, sin pecho ni dorsales con menos de 48 h, misma semana reordenada;
  - la semana de la captura avisa el jueves y se arregla;
  - el plan del motor no se mueve;
  - nunca toca días pasados ni fijos.
- `npx ng build` compila. `test_funcional` sin selectores CSS duplicados.
- App en demo a 375 px:
  - "⇄ Con mañana" pone básquet hoy y Torso A mañana, y acomoda Pierna A al miércoles y Torso Bombeo al viernes;
  - mover a mano Torso Bombeo al miércoles muestra "⚠️ Dorsales y Hombros sin 48 h" y el mensaje lo avisa;
  - "Restaurar" vuelve al plan;
  - la rutina de hoy, la barra `.seg` (18) y Guardar siguen funcionando;
  - sin scroll horizontal.

## CH. Actualizar la app instalada en inicio (2026-10-19)

**Problema.** La app abierta desde el ícono de inicio (iPhone) no tiene barra ni botón de recargar. iOS no la vuelve a cargar al regresar a ella: la *reanuda*. Por eso, después de un despliegue seguías viendo la versión vieja, con "Descansar aquí" cuando ya estaba "Mover".

**Cambio** (`app.component`):

- **Jalar hacia abajo para actualizar.** Solo cuando la app está instalada; en Safari ya existe el de Safari.
  - Solo se activa si empiezas arriba del todo (scroll en 0), jalando recto hacia abajo, y no en campos, sliders ni ventanas (encuesta, resumen).
  - Hace falta un jalón largo (~140 px de dedo; el indicador baja con resistencia) para que no pase por accidente. Un jalón corto solo muestra "Jala para actualizar" y se suelta sin hacer nada.
  - Antes de recargar guarda el entreno en curso, que se restaura solo.
- **Aviso "✨ Versión nueva · Actualizar".** Al abrir la app y al volver a ella (máx. 1 vez por minuto) compara el `main-*.js` cargado con el de `index.html` del servidor. Si son distintos, sale una pastilla chica arriba que recarga al tocarla. Si InfinityFree contesta con su página antibot, no hay `main-*.js` y no avisa.
- No ocupa lugar fijo: los dos solo aparecen cuando hacen falta.

**Verificación** (demo a 375 px, simulando el modo instalado y el dedo con eventos táctiles):

- Jalón de 60 px: indicador "Jala para actualizar" y no recarga al soltar.
- A media página (scroll 400): no se activa.
- Jalón de 200 px: "Suelta para actualizar" y al soltar recarga.
- La pastilla de versión nueva cabe en una línea (30 px, centrada) y recarga al tocarla.
- La rutina, la barra `.seg` (18) y Guardar siguen funcionando.
- `test_funcional` sin selectores CSS duplicados; `npx ng build` compila.

## CI. Panel Comida oculto en la app (2026-10-19)

**Pedido.** Esconder la parte de Comida de la app mientras la terminas; quizá pase a ser una app aparte.

**Cambio.**

- `comidaVisible = false` en `app.component.ts` quita el botón "Comida" de la barra de abajo y el panel (proteína, peso de hoy, menú).
- Nada se borra: el código, los datos en MySQL, el dashboard (pestañas Peso corporal y Menú) y el motor siguen igual. Para volver a mostrarlo basta poner `true`.
- Ojo: "⚖️ Peso de hoy" vivía dentro de ese panel. Mientras esté oculto, el peso se anota en el dashboard.

**Verificación.** `npx ng build` compila y `test_funcional` pasa. Demo a 375 px:

- la barra queda con Historial, Semana, Tema y Guardar;
- "Mi semana" y la rutina, con la barra `.seg` (18), siguen funcionando;
- no hay scroll horizontal.

## CJ. Auditoría científica del plan y correcciones del motor (2026-10-19)

**Pedido.** Revisar si la rutina no solo *funciona*, sino si está en su máximo rendimiento según la ciencia del deporte.

**Cómo se revisó.** Se tomó el plan real de la semana del 19 de octubre (subido a MySQL) y se midió con el propio modelo de volumen del motor (`volumen.py`):

- **Volumen:** series fraccionales de Pelland et al. 2024 contra los landmarks MEV/MAV/MRV.
- **Prescripción:** reps, RPE/RIR, descansos y selección de ejercicios.
- **Historial real:** 189 series desde junio.

**Lo que ya estaba bien:**

- conteo fraccional del volumen;
- RPE 8 en volumen y Top Set de 8 a 9; fallo total solo en máquina o polea (Refalo 2023);
- descansos de 2 a 3 min en compuestos;
- rangos de 6 a 20 reps;
- descarga cada 5 semanas: mismo peso, 50 % del volumen, sin fallo (Bell 2023);
- curl femoral sentado (Maeo 2021) y extensión de tríceps sobre la cabeza (Maeo 2023);
- frecuencia de 2 a 3 veces por semana por músculo;
- acomodo de la semana por recuperación.

**Lo que estaba mal y se corrigió:**

| # | Hallazgo | Corrección |
|---|---|---|
| 1 | El ciclo avanzaba por **calendario**. Con 1, 1 y 0 sesiones en 3 semanas (exámenes), el plan pedía la "S4 pico: supera tus Top Sets". | `semana_por_entrenos`: una semana solo avanza el ciclo si hiciste al menos la mitad de tus sesiones de gym (mínimo 2). La descarga avanza siempre. Aviso "CICLO EN PAUSA". Sin historial manda el calendario (usuario nuevo). Para ti esta semana pasa de **S4 a S1**. |
| 2 | Con 75 min el recorte quitaba el Bloque C **desde el final de la lista**, con un tope de 6 ejercicios. Las laterales extra de la prioridad "hombros" se cortaban siempre. **Deltoide lateral: 6.5 series (bajo el MEV 8) siendo tu prioridad**, mientras glúteo iba a 17.2 (sobre su MRV 16). | Recorte por **tiempo estimado** (series × (descanso + 45 s) + 10 min + 1 min por cambio de máquina), con tope duro de 8 ejercicios a 75 min. Se quita primero lo que menos aporta **por minuto**: el valor de cada serie depende de cuánto volumen lleva ese grupo frente a sus landmarks, y vale doble si es prioridad. La superserie de brazos no se toca. Además, un aislamiento que solo suma a grupos que ya pasan su MRV no se programa. |
| 3 | Mancuernas redondeadas **siempre hacia abajo**: laterales de 5 kg × 12 @9 pasaban a 2 kg (−60 %). | Entre la mancuerna de abajo y la de arriba gana la que deja las reps dentro del rango (`reps_con`, inversa del modelo). La de arriba nunca pasa el límite de subida. |
| 4 | El escalón de subida partía de la mancuerna **más cercana** al peso registrado: con 12 kg registrados pasaba a 15 (+25 %). | `paso_carga` parte del peso que de verdad usaste: la siguiente es 12.5 (+4 %). |
| 5 | Back-off igual al Top Set (remo 15 kg en 6-8 y en 8-12). | El back-off nunca pesa más que el Top Set del día. La nota "80 % del Top Set" estaba desactualizada: ahora dice que sale de la fuerza estimada. |
| 6 | Curl nórdico como aislamiento de 12-15 con rest-pause. | 3-6 reps excéntricas, siempre "Tradicional", 120 s (Petersen 2011). |

**Tu semana** (simulación con tu config y tu historial, S1):

| Grupo | Antes | Ahora |
|---|---|---|
| Hombro lateral (prioridad) | 6.5 (bajo) | **14.5** |
| Pecho | 10.8 | 14.8 |
| Glúteo | 17.2 (sobre MRV) | 14.8 |
| Abdomen | 0.8 | 2.8 |
| Dorsal (prioridad) | 15.8 | 15.8 |

**Queda pendiente (sin cambiar):**

- **Deltoide frontal** en 14.5 (MRV 12): lo cargan 3 press verticales más 3 horizontales. Los landmarks de RP para el frontal son conservadores porque cualquier press lo trabaja.
- **Deltoide posterior** en 5.5 (MEV 6).
- **Pantorrilla** en 4.5: el básquet compensa en parte.
- **Remo a 1 mano:** el historial tiene 27 kg (junio) y 12 kg (julio); uno de los dos está mal anotado.

**Hallazgo de software (no se tocó):** la VM se apaga a veces (11 al 15 y 18 al 19 de octubre). El usuario lo hace a propósito para ahorrar recursos. El timer del motor es `Persistent`, así que la semana se genera al encenderla.

**Verificación.**

- `test_motor` §55 (8 pruebas) cubre el ciclo por semanas entrenadas: exámenes, semana floja en medio, descarga, plan de 3 días, usuario nuevo, aviso, y que el básquet o el descanso no cuentan.
- `test_motor` §56 (18 pruebas) evalúa **el plan que sale, no solo las reglas**, con tu config (recomposición, upper/lower 5, prioridades hombros y dorsales, 75 min, básquet):
  - S1 a S4: las prioridades llegan al MEV, ningún grupo pasa su MRV salvo el frontal, y cada día entra en 75 min;
  - laterales 3 días o más;
  - laterales siguen en 5 kg;
  - el escalón de 12 a 12.5;
  - el back-off no pasa al Top Set;
  - el nórdico va a 3-6.
- Se corrigió la prueba del deload por bienestar: suponía la S4 por calendario sin haber entrenado.
- Las 6 suites pasan. El barrido de 13 440 semanas no reporta sesiones que excedan la duración pedida.

## CK. "¿Terminar ya?" al guardar y actualizar sin duplicar (2026-11-02)

**Problema (reportado con capturas).** Un toque sin querer en "Guardar entreno" a las 5 de 20 series:

1. **Se subieron las 20 series**, incluidas las 15 que faltaban, con los valores sugeridos del plan como si se hubieran hecho (banca 32.5 × 12 cuando fue 30 × 12/12/9; cruce de poleas a 0 kg).
2. **El botón quedó en "Guardado ✓"**: lo que se entrenó después no se subió, y la foto del entreno en curso dejó de guardarse, así que si la app se cerraba se perdía.

Volver a guardar duplicaba series, porque el servidor solo insertaba.

**Cambio.**

- **API:** `guardar_entreno.php` acepta `reemplazar: true`. En la misma transacción borra las series de esa fecha y guarda las nuevas; también valida la fecha. La app siempre lo manda, así que volver a guardar o reenviar desde la cola sin conexión **actualiza, no duplica**.
- **App: ventana de confirmación** al tocar el botón:
  - "¿Terminar ya? Llevas X de Y series. Te faltan Z; solo se guardan las que marcaste con ✓", con "Seguir entrenando" como botón principal;
  - con todo marcado: "¿Guardar el entreno?";
  - sin nada marcado: "Aún no marcas ninguna serie".
- **Solo se mandan las series marcadas.**
- **Guardado a la mitad:**
  - el entreno sigue (reloj, pantalla fija, foto en curso);
  - si marcas más, el botón pasa a **"Actualizar (+N)"** y reemplaza lo guardado;
  - el resumen y el fin de sesión solo llegan al guardar completo.

**Datos del 2 de noviembre:** se corrigieron con las capturas del usuario (ver el mensaje de esa fecha).

**Verificación** (demo a 375 px):

- 3 series y Guardar: sale "¿Terminar ya? Llevas 3 de 20"; "Seguir entrenando" cierra sin guardar.
- "Guardar así" sube solo las 3 marcadas.
- Con 2 series más, el botón dice "ACTUALIZAR (+2)" y actualiza a 5 sin duplicar.
- `php -l`, `test_funcional` y `ng build` pasan.

## CL. App hermana de nutrición: crisrodrigo.infinityfree.io (2026-11-02)

**Pedido.** Una app solo de nutrición en otro dominio, con una imagen distinta a GymTracker y que se publique sola en cada cambio. Decisiones del usuario: datos **compartidos** con GymTracker, **solo para él** y estilo **fresco y claro**.

**Fase 1 (esta).**

- **App** (`app/nutri/`): segundo proyecto del workspace de Angular, no una copia.
  - Reutiliza la lógica ya probada: proteína por porciones, creatina, peso con cola sin conexión, menú, "Cambiar", lista del súper y demo.
  - `ProteinaComponent` acepta `fija="prot" | "menu"` para que cada vista vaya en su pestaña; sin ese valor, GymTracker no cambia.
  - Diseño propio en `nutri/styles.css`: crema, verde nopal y naranja, Fraunces + Nunito, tarjetas suaves, barra inferior flotante y un anillo de proteína en el encabezado. Icono y manifiesto propios (PWA "Nutri").
  - Pestaña nueva **Progreso**: pesajes de 60 días con su media de 7 días, la tendencia, la proteína de 14 días contra la meta y la meta del motor.
- **API y base:** el antibot de InfinityFree pone una cookie por dominio, así que la app no puede llamar a la API de GymTracker desde otro dominio. El sitio tiene su propia API y MySQL (`if0_43338891_nutri`). `servidor/armar_deploy_nutri.sh` copia **solo** los 14 archivos de nutrición, menú, "no me gusta" y peso de `infinityfree/api` (una sola copia del código) y genera `config.php` con los secretos. Las cadenas PHP se escapan.
- **CI:** trabajo `desplegar-nutri`, que pone el token en la app, compila `ng build nutri` y sube por FTPS. Sin los secretos `NUTRI_PASSWORD` y `NUTRI_TOKEN` compila y avisa, pero no sube.

**Fase 2:** ver CM (al final se eligió que la app de nutrición sea la fuente única, sin sincronizar dos bases).

**Verificación.**

- `test_funcional`: la hoja de Nutri no repite selectores (ya encontró `button` definido dos veces). Cada endpoint que usa `nutricion.ts` y sus `require_once` se copian al sitio.
- `config.php` generado con una contraseña que tiene comilla y barra: `php -l` lo acepta y los valores salen idénticos.
- Navegador a 375 px, demo de Nutri: Hoy (sumar huevo: el anillo pasa a 12 g), Menú (sin las pestañas internas) y Progreso (17 pesajes, 14 barras), sin scroll horizontal.
- GymTracker (demo a 375 px): rutina, barra `.seg`, Guardar, Historial y Semana siguen igual; `ng build` sin nombre sigue compilando GymTracker.

## CM. Nutri, fase 2: la app de nutrición es la fuente única (2026-11-02)

**Decisión del usuario: opción A.** GymTracker ya tiene oculto el panel Comida, así que todo lo de comida vive en la app de nutrición. Sincronizar dos bases (opción B) habría traído conflictos y más puntos de falla.

- `planificar.nutri_api_config()`: la API de nutrición, si `NUTRI_API_BASE_URL` y `NUTRI_API_TOKEN` están en el `.env`. Si no, la de GymTracker, así que las copias de otras personas no cambian.
- Usan esa API:
  - la meta (`nutricion.subir_meta`);
  - el menú (`menu.subir_menu`) y los "no me gusta" (`menu._api`);
  - el peso del dashboard (`subir_peso_en_segundo_plano`);
  - `exportar_local`, que baja la proteína y sincroniza el peso con su propia sesión del antibot.
- El historial, la encuesta, las preferencias y los avisos siguen en GymTracker.
- `migrar_a_nutri.py`: copia **una vez** de GymTracker lo que le falte a nutrición (proteína con sus porciones, peso con cintura, meta, menú y "no me gusta"). Nunca pisa lo que ya está en nutrición, y correrlo otra vez no copia nada. `--probar` muestra qué copiaría sin escribir.
- Corrida real: proteína 1 día, meta 1 y menú 1. No había pesajes ni "no me gusta". La segunda pasada copió 0.

**Verificación.**

- `test_motor` §57 (7 pruebas) con dos servidores simulados (GymTracker y nutrición):
  - `--probar` no escribe;
  - solo copia lo que falta y nunca pisa;
  - porciones, creatina y cintura viajan completas;
  - la segunda corrida copia 0;
  - sin las variables, todo sigue en GymTracker.
- Las 5 suites pasan.

## CN. Nutri, fase 3: diseño nuevo y calorías y macros por comida (2026-11-02)

**Pedido.** Un diseño "muy nuevo" como las referencias que mandó el usuario (FitBite y Calorie Tracker de Dribbble) y una app que se sienta completa. De la investigación (MacroFactor, Cronometer, MyFitnessPal, Yazio, Lifesum y Fitia, la más usada en México) eligió: **calorías y macros por comida** y **check-in semanal** (este va en la fase 4).

**Diseño** (`app/nutri/styles.css`, reescrita):

- fondo gris claro, tarjetas blancas muy redondeadas y Plus Jakarta Sans;
- un pastel por macro: naranja carbohidratos, celeste grasa, verde proteína y lila calorías;
- lima de acento y negro para lo principal;
- barra inferior negra flotante con el **+** lima al centro;
- **bienvenida** la primera vez ("Tu guía diaria para comer mejor", con alimentos y etiquetas de kcal). No usa fotos de internet, por derechos y por peso de la página: los alimentos son emoji.

**Hoy** (`hoy.component.ts`):

- tira de la semana: un punto en los días con registro, y tocar un día pasado lo muestra en solo lectura;
- doble anillo: kcal por fuera y proteína por dentro, contra la meta **del día** (`kcal_meta` del menú: más kcal los días de pesas o deporte);
- tarjetas de carbohidratos, grasa y proteína;
- las 4 comidas, con sus kcal contra la parte del día y lo anotado (tocar un elemento lo quita);
- hábitos: creatina y peso con cintura.

**Agregar** (`agregar.component.ts`), hoja de abajo:

- elegir la comida (el **+** central abre la que toca por la hora);
- buscador sin acentos;
- "Del menú de hoy" con sus kcal y macros;
- porciones de casa y "Comí fuera" con − / +.

**Datos.**

- Las 37 porciones y platillos tienen kcal, carbohidratos y grasa aproximados (USDA / SMAE).
- Las porciones se guardan por comida (`de_/co_/cl_/ce_<id>`). "Lo comí" del menú guarda además `mk_/mc_/mg_<tiempo>` (kcal, carbohidratos y grasa).
- `guardar_proteina.php` acepta `mk_` hasta 3000, `mc_/mg_` hasta 300 y hasta 80 entradas por día.
- La proteína del día se calcula igual que antes, así que el motor y la revisión del domingo no cambian.
- `NutricionService` agrega `desglose`, `metaHoy`, `sumarEn`, `quitarAnotado` y `porcionesDe`. GymTracker solo usa lo de antes.

**Verificación** (demo a 375 px):

- 2 huevos y 2 tortillas en Desayuno dan 464 kcal. "Lo comí" en la comida del menú suma 937 kcal. Total: 1,401 kcal, 62 g de proteína, 259 g de carbohidratos y 19 g de grasa, que es la suma exacta.
- Buscar "taco" deja solo los 3 tacos. El **+** central abrió Colación a las 17 h.
- Menú muestra "✓ Comido" en la comida marcada desde Hoy.
- Sin scroll horizontal.

## CO. Nutri, fase 4: check-in semanal con "Aplicar" desde la app (2026-11-02)

**Como MacroFactor**, la app muestra cada semana cómo va tu peso contra el objetivo de tu enfoque y qué hacer con las calorías, y el ajuste se acepta con un botón. Antes eso solo se podía en el dashboard.

- **Motor:**
  - `nutricion.checkin()` arma la evaluación: estado, kcal sugeridas, tendencia, objetivo, cintura, adherencia de proteína y creatina, y el consejo;
  - `sincronizar_checkin()` la corre `exportar_local` cada 3 h. Si en la app tocaste "Aplicar" y la sugerencia sigue siendo la misma, pasa el ajuste a tu config (`aplicar_ajuste_kcal`, la misma función que usa ahora el dashboard), resube la meta y deja la evaluación en "esperando". Un pedido viejo, cuya sugerencia ya cambió, se descarta.
- **API** (sitio de nutrición):
  - tabla `nutricion_checkin`, autocreada y en `schema.sql`;
  - `get_checkin.php`;
  - `guardar_checkin.php` (el motor);
  - `aplicar_ajuste.php` (la app), que solo acepta **el ajuste que sugirió el motor**: la app no puede inventar otro (409 si ya no coincide), y `{cancelar: true}` retira el pedido.
- **App, pestaña Check-in:**
  - estado en grande;
  - barra con tu tendencia contra el rango objetivo;
  - tu semana: proteína promedio, kcal anotadas, días en meta y creatina;
  - ajuste sugerido con su equivalencia en tortillas o arroz y "Aplicar" / "Cancelar";
  - cómo funciona.
- El aviso del domingo ahora dice "aplícalo en el check-in de Nutri".

**Verificación.**

- `test_motor` §58 (6 pruebas) con un servidor simulado:
  - peso plano en volumen → subir, con la adherencia correcta;
  - sin pedido, tu config no cambia;
  - con "Aplicar", el ajuste pasa a la config, la meta se resube y queda "esperando";
  - un pedido viejo se descarta;
  - servidor caído: nada cambia.
- Demo a 375 px: "Aplicar +150 kcal" muestra el pedido y "Cancelar"; la barra inferior tiene 5 botones.

## CP. Nutri: lista del súper con productos reales, comida para 2 días y 70+ colaciones (2026-11-02)

**Lo pediste así:** la lista tenía que ser real (3B, Walmart, Chedraui, Sam's o mercado), con comida normal de casa que se cocina de más y sobra para el día siguiente, y muchas colaciones sencillas.

- **Productos reales** (`python-engine/productos_mx.py`): presentación, tienda y precio de cada alimento.
  - Chedraui: catálogo público de chedraui.com.mx. Walmart y Sam's: sus páginas. Todo del 2 de noviembre de 2026.
  - Tiendas 3B: no publica precios en línea; hay unos del folleto de agosto 2026 y de prensa, y el resto sale como "busca esta marca".
  - Mercado: precio de mayoreo de la Central de Abasto de la CDMX (SNIIM, 29 de octubre de 2026) más 30 %. Tortillería: promedio nacional del SNIIM (abril de 2026).
  - Cada producto trae lo que se come (`rinde`: hueso, cáscara, líquido) y cuánto dura lo que sobra.
- **Lista del súper:**
  - paquetes enteros de la tienda que sale más a cuenta (cuenta lo que sobra y si rinde para otras semanas o se echa a perder);
  - por tienda, con lo que cuesta en las otras;
  - "lo que pagas" separado de "lo que comes" y de lo que queda en despensa;
  - en la app eliges dónde compras; en el dashboard, `menu_tiendas`.
  - El precio para planear el menú es el del producto real más barato por kg de lo que se come.
- **Comida para 2 días** (`menu_sobras`, prendido de fábrica):
  - lunes, miércoles y viernes se cocina una comida que aguanta (etiqueta `olla`); martes, jueves y sábado se comen las sobras, con la misma porción;
  - "Cambiar" en las sobras cambia también el día en que se cocinó;
  - la cocina dice qué hacer cada día ("× 2 porciones" con los gramos totales).
- **Comida de casa:**
  - en la semana, pollo como mucho 2 veces y al menos una comida de res o cerdo; pescado y "sin carne" una vez;
  - "Cambiar" en la comida ofrece otras carnes;
  - el menú mexicano ya no pone tofu, pudín de chía ni hummus;
  - topes por semana para soya, sardina y lentejas.
- **Recetas nuevas:** 24 comidas de casa (pechugas asadas, pollo rostizado, mole, milanesas, bistec encebollado, boloñesa, chile con carne…), 13 desayunos, 13 cenas y 44 colaciones. Quedan 73 colaciones, 32 con 17 g o más de proteína; cada día muestra 20 opciones.
- **Service worker** (Nutri y GymTracker): ya no guarda la página del antibot de InfinityFree como si fuera la app. Una copia vieja ponía una cookie vencida y la API dejaba de contestar ("Todavía no hay menú").

**Verificación.**

- `test_menu`, 21 pruebas nuevas:
  - todos los alimentos con productos con precio;
  - huevo: la caja de 30, no la de 90;
  - frijol: la bolsa grande;
  - la lista va por tienda y respeta tus tiendas;
  - sobras con la misma porción y las mismas opciones;
  - variedad de carnes;
  - 10 o más opciones de colación al día, todas con tu proteína.
- Pasan `test_motor`, `test_funcional`, `test_plan_qa`, el barrido y la simulación.
- El menú real se generó en la VM y quedó en el servidor (lista con 6 tiendas). En la demo a 375 px se ven las sobras del martes.

## CQ. Dashboard: "¿Grasa o músculo?" cruza Nutri con GymTracker (2026-11-02)

**Para la definición:** al bajar de peso lo que importa es que se vaya grasa y no músculo. La señal práctica es la fuerza: si bajas de peso y la fuerza se mantiene, se está yendo grasa; si la fuerza cae mientras bajas, probablemente el déficit es muy grande o falta proteína.

- `nutricion.grasa_o_musculo()` cruza tres cosas:
  - la tendencia del peso (`tendencia_pct_sem`, 21 días) y la de la cintura, de Nutri;
  - la fuerza (`cambio_fuerza`, de GymTracker): el mejor e1RM (Epley) de cada ejercicio principal (Top Set y back-off del Bloque A), comparando el mejor de las últimas 3 semanas con el de las 3 anteriores, y la mediana de los ejercicios;
  - la proteína de 14 días contra tu meta.
- Por bloques de 3 semanas, la semana de descarga del mesociclo no cuenta como caída.
- Qué dice:
  - "pierdes grasa": bajas ≥ 0.2 %/sem y la fuerza no baja más de 2 %;
  - "atención": la fuerza baja de 2 a 5 %;
  - "puede ser músculo": la fuerza baja más de 5 % mientras bajas de peso, y pide +150-200 kcal y llegar a la proteína;
  - "cansancio": la fuerza baja sin bajar de peso;
  - también "recomposición", "peso estable" y "subiendo";
  - sin datos suficientes, no inventa.
- En el dashboard, pestaña Peso corporal: una tarjeta con el veredicto, peso, cintura, fuerza y proteína, y una gráfica semanal del peso contra el índice de fuerza (`indice_fuerza`, 100 = tus primeras semanas).

**Verificación.** `test_motor` §59, 10 pruebas con datos sintéticos:
- grasa: fuerza igual y −0.5 %/sem;
- músculo: −8 % de fuerza;
- falta de proteína;
- cansancio;
- atención;
- solo fuerza;
- sin datos;
- descarga ignorada;
- índice 100 → 105.

`test_funcional`: la tarjeta se dibuja con y sin datos.

## CR. Paso a paso, 65 recetas nuevas y 4 dietas más (2026-11-02)

**Lo pediste así:** mucha más variedad realista (comida normal, barata y fácil, como la de los videos de cocina económica de TikTok), recetas explicadas paso a paso y más tipos de dieta para otros objetivos.

- **Paso a paso** (`pasos_mx.py`):
  - las 266 recetas de desayuno, comida y cena traen sus pasos (2 a 5, cortos);
  - el menú los manda con cada comida y sus opciones;
  - en Nutri se abren con "👩‍🍳 Paso a paso" y en el dashboard también.
- **Recetas nuevas** (336 en total: 111 comidas, 78 desayunos, 77 cenas y 73 colaciones), pensadas en comida de casa barata:
  - tinga con zanahoria;
  - tortitas de atún en caldillo;
  - arroz con atún;
  - ensalada de coditos;
  - espagueti verde;
  - pollo encacahuatado y en pipián;
  - mole de olla, carne en su jugo y puerco en chile colorado;
  - enchiladas, enmoladas y flautas al horno;
  - burritos y bowls para congelar o para la semana;
  - pozole rojo;
  - salchichas a la mexicana;
  - avena horneada, muffins de huevo y el sándwich de huevo viral;
  - pizza de tortilla, nachos y wraps.
  - Ideas tomadas de creadores de cocina económica (videos de comida con 50 y 100 pesos); los pasos los escribí yo.
- **Ingredientes nuevos** con productos reales de Chedraui: salchicha de pavo, media crema, verduras congeladas y coliflor.
- **Dietas nuevas** (dashboard, pestaña Menú), cada una con su para qué (`PARA_QUE`) y sus reglas, que el menú cumple o avisa:
  - **Vegetariana** (con huevo y lácteos): sin carne ni pescado.
  - **Flexitariana**: carne en comida o cena hasta 5 veces por semana, roja 1 y pescado 1 (EAT-Lancet 2019).
  - **Baja en carbohidratos moderada**: ≤ 30 % de las kcal. No es keto; con las mismas kcal y proteína pierde grasa igual que una baja en grasa (DIETFITS, Gardner 2018), y sirve si así te llenas más. Sin el tope de grasa de la estrategia de saciedad.
  - **Control de glucosa** (diabetes o prediabetes): carbohidratos ≤ 45 %, fibra ≥ 14 g por 1,000 kcal e integrales en lugar de arroz blanco, pasta, bolillo y cereal (ADA Standards of Care).
- Las 3 vegetarianas con mucha proteína (frijoles con huevo y queso, lentejas con huevo y panela, soya al pastor) hacen posible la vegetariana aun en definición.

**Verificación.**

- `test_menu`, pruebas nuevas:
  - 75+ opciones por tiempo;
  - pasos en cada receta y en el menú;
  - cada dieta nueva cumple sus reglas o avisa;
  - vegetariana sin carne ni pescado (tampoco en Cambiar);
  - flexitariana con 5 comidas con carne o menos;
  - baja en carbos con ≤ 30 % de las kcal;
  - glucosa con integrales y fibra.
- El barrido corre ahora las 7 dietas.

## CS. PPL de 6 días sin básquet, sesiones de 80 min y reingreso con todas las series (2026-11-25)

**Lo pediste así:** reiniciar el mesociclo de recomposición (bajar grasa sin perder músculo), sesiones de ~1 h 20, sin básquet, 6 días (Push/Piernas/Pull si es lo óptimo). Y al volver tras unos días sin ir, no tener tan pocas series.

- **Config** (VM y PC): `ppl`, sin deporte, 80 min, recomposición; `MES_INICIO=2026-11-23`.
  - PPL da a cada músculo 2 sesiones por semana (la frecuencia que mejor reparte el volumen; con volumen igualado la frecuencia importa poco, Schoenfeld 2016, 2019).
  - Con 6 días cada sesión es más corta y se llega más fresco a cada grupo.
  - Recomposición sí cumple "bajar grasa sin perder músculo": déficit moderado (200–400 kcal), proteína 1.8–2.2 g/kg y fuerza pesada. Es más lenta en la báscula que definición, pero en alguien que vuelve de pausas y no está muy entrenado se puede ganar músculo a la vez (Barakat et al. 2020).
- **Reingreso con todas las series** (`planificar.py`):
  - Antes, la 1a semana de vuelta era una descarga: 1 serie por ejercicio y sin Bloque C (~30 series a la semana en vez de ~108).
  - Ahora las series no se tocan. Tras 1–3 semanas sin entrenar la fuerza y el músculo apenas se pierden (Bosquet et al. 2013: la fuerza se mantiene hasta ~3 semanas). Lo que se readapta es el tejido conectivo, y eso se cuida con la carga y el esfuerzo:
    - semana 1: el peso que te tocaría (con tu fuerza estimada de todo tu historial reciente) −10 % y sin series al fallo;
    - semana 2: −5 % y sin fallo;
    - luego, normal.
  - La nota ya no dice "Supera el Top Set" cuando la carga baja a propósito (pasaba también en la descarga).
  - La bajada se redondea HACIA ABAJO a lo que se puede cargar: con "la mancuerna más cercana", 40 kg −10 % = 36 volvía a 40 (de 15 a 20 por mano) y la bajada se perdía.
- **Tras una pausa el ciclo vuelve a S1** (`inicio_tras_pausa`):
  - Antes, la pausa forzaba una descarga y después se seguía en la semana donde ibas: se podía volver directo a la S4 pico ("supera tus Top Sets").
  - Ahora la semana en que regresas es una S1 nueva y el ciclo cuenta desde ahí. Si `MES_INICIO` es posterior, manda `MES_INICIO`.
  - En el reingreso ya no salta el "deload reactivo" por RPE: esas dos semanas con datos son de antes de la pausa, que ya fue el descanso.
- **El tiempo que sobra se usa** (`_rellenar_duracion`, el espejo de `_recortar_duracion`):
  - Con PPL de recomposición la sesión salía de ~61–70 min y, sin el básquet, la pantorrilla quedaba en **4 series por semana**, debajo de su MEV (8).
  - Ahora los minutos libres van a series de aislamiento (Bloque C, tradicionales) de lo que más vale por minuto (`volumen.valor_marginal`, Pelland et al. 2024): solo grupos que van cortos (debajo del inicio de su MAV) o tus prioridades.
  - Topes:
    - nunca por encima del MAV alto de un grupo;
    - +3 series por sesión (lo mismo que la encuesta), +2 por ejercicio y 4 series como máximo;
    - nada a un músculo que en la encuesta dijiste que no recuperas, ni a un ejercicio que te dolió;
    - ni en la descarga ni en la 1a semana de vuelta;
    - ni si tu RPE no informa (siempre el mismo número): sin esa señal no se sabe si te recuperas del extra. En el simulador, con RPE fijo en 8, las series imposibles subían de 6 % a 10 %.
  - Resultado con tu historial (S1, 80 min):
    - 19–23 series y 65–76 min por sesión;
    - pantorrilla de 4 a 9 series, hombro posterior de 7 a 12, isquios de 9 a 10;
    - ningún grupo pasa de su MAV alto.
  - Cada serie extra lo explica en su nota ("te sobra tiempo y la pantorrilla va corta de volumen").
- **80 min** como opción en el dashboard y la demo (tope de 9 ejercicios).
- **Peso de partida desde el mismo ejercicio** (`estimar_peso`): si un ejercicio nunca se hizo como Top Set pero sí como serie normal (la prensa), se estima con su propio 1RM. Antes se saltaba y la prensa del Top Set salía sin peso teniendo historial.
- **"Usar siempre" cambiaba solo el Top Set** (`feedback.aplicar_preferencias`): el Back-off "chocaba" con el Top Set ya cambiado y se quedaba con el ejercicio viejo (Top Set en máquina y Back-off con mancuernas). Ahora las filas del mismo ejercicio original cambian juntas.

**Verificación.**

- `test_motor` §22 y §29 reescritas:
  - el reingreso conserva las series del plan y el Bloque C;
  - Top Set ~10 % debajo del de una semana normal y la nota no pide superarlo;
  - sin fallo en las dos fases;
  - la pausa lleva a S1 y la semana siguiente a S2;
  - una preferencia cambia el Top Set y su Back-off juntos.
- `test_motor` §60, nueva:
  - pantorrilla ≥ MEV;
  - ninguna sesión pasa de 80 min;
  - solo crecen aislamientos del Bloque C, con sus topes;
  - ningún grupo pasa de su MAV alto;
  - sin relleno en descarga, en la 1a semana de vuelta, a 60 min ni en un músculo que no recuperas.
- `test_barrido`: ahora 19 200 semanas, con 80 min y el reingreso en S1 y S3.

## CT. El reloj entra al motor y la barra de abajo deja de trabarse (2026-11-25)

**Lo pediste así:** conectar el Amazfit (Zepp → Apple Salud) al motor, sin mover tu entreno mientras entrenabas: el sueño y el pulso para la recuperación, los entrenos del reloj para la duración real y los entrenos sin anotar, y los pasos para nutrición. Y arreglar la barra inferior, que se quedaba a media pantalla después de escribir una nota.

- **Barra trabada en iPhone** (`app.component.ts`, `styles.css`):
  - En tus capturas la barra no estaba "encogida": se movía junto con el contenido, anclada donde estaba el teclado al cerrarse. Es la regresión de WebKit en iOS 26 con `position: fixed` tras el teclado.
  - El reparador anterior (ocultar y mostrar la app) se saltaba justo ese caso: al bajar el teclado las medidas del viewport ya decían que todo estaba bien.
  - Arreglo de fondo: con la app instalada, el que se desplaza es el `body` y no la página (`html.app-inicio`). La página nunca se mueve, así que iOS no tiene un viewport "corrido" con el que descolocar la barra. Es el remedio que reportan como estable en PWAs con iOS 26.
  - Red de seguridad: el reparador ahora también actúa si la barra quedó despegada del borde inferior, hace una segunda pasada cuando el teclado terminó de bajar, y revisa al terminar cada desplazamiento (como mucho una vez cada 1.5 s).
  - Un selector de archivo o un slider ya no cuentan como "teclado abierto" (escondían la barra sin motivo).
- **El reloj, leído en el teléfono** (`salud.ts`):
  - Historial → ⌚ Tu reloj → "Importar de Salud (.zip)". El .zip de "Exportar todos los datos de salud" (cientos de MB) se lee en streaming en el teléfono: tu export real, de 200 MB, tarda ~1 s en la PC.
  - Al servidor solo suben los totales por día: horas dormidas, pulso nocturno, pulso en reposo, HRV, pasos, peso y los entrenos (inicio, fin, tipo, minutos y pulso promedio). El pulso minuto a minuto nunca sale del teléfono.
  - Sueño:
    - se unen las etapas (ligero, profundo y REM); "en cama" y "despierto" no cuentan;
    - la noche cuenta para el día en que despiertas;
    - si reloj y teléfono registran la misma noche, gana el que tiene más minutos (sumarlos la contaría doble).
  - Pulso nocturno: percentil 10 del pulso mientras dormías, solo dentro de los tramos dormido. El mínimo suelto es ruido del sensor.
  - Pasos: de la fuente con más pasos, no la suma de teléfono + reloj (son los mismos pasos).
  - Nuevas tablas `reloj_dias` y `reloj_entrenos` (`guardar_reloj.php`, `get_reloj.php`). Se crean solas, y reimportar es seguro.
- **Recuperación** (`reloj.py` + `decidir_semana`):
  - Cuentan como "día malo", igual que contestar "dormí mal":
    - una noche completa de menos de 5 h;
    - o el pulso nocturno 5+ lpm por encima de tu base (mediana de las 4 semanas previas, con al menos 7 noches). El pulso en reposo que sube sobre tu propia base es la señal clásica de fatiga acumulada o de una enfermedad que empieza (Buchheit 2014; Radin et al. 2020).
  - Encuesta y reloj se suman, y un mismo día cuenta una vez. Con 3 en la semana se adelanta la descarga (la regla de siempre, Saw et al. 2016).
  - Las noches de menos de 3 h no cuentan, ni su pulso: casi siempre es el reloj sin usar toda la noche.
  - El umbral de "noche mala" es 5 h y no 6: quien duerme habitualmente entre 5.5 y 6.5 h adelantaría la descarga casi todas las semanas, y lo que hace falta ahí es dormir más, no descansar del gym cada semana.
  - En vez de eso, un aviso de sueño si el promedio de la semana baja de 7 h (consenso AASM/SRS, Watson et al. 2015). En déficit, dormir 5.5 h en vez de 8.5 h hizo perder 55 % menos grasa y 60 % más masa magra con la misma dieta (Nedeltcheva et al. 2010).
- **Duración real** (`ritmo_sesiones` → `_recortar_duracion` / `_rellenar_duracion`):
  - Si inicias un entreno de Fuerza en el reloj, el motor compara lo que duró contra lo que estima para las series que anotaste ese día. La cuenta es la misma del recorte: 45 s de trabajo + descanso por serie, 10 min de calentamiento y 1 min por cambio de ejercicio.
  - Con 3+ sesiones válidas en 6 semanas, el recorte y el relleno usan tu ritmo real. Por ejemplo, si tardas 25 % más, una sesión de 80 min se arma como si cupieran 64 estimados.
  - Tope de −20 % / +30 %, en pasos de 5 %. Se ignoran sesiones absurdas (reloj olvidado prendido) y las de menos de 6 series anotadas. El básquet y el cardio no calibran las pesas.
- **Entrenos sin anotar:** fuerza de 20+ min en el reloj un día sin series en la app genera un aviso.
- **Te llega al teléfono:** los avisos del motor salían solo en la consola. Ahora, después de subir la semana, una notificación "⌚ Lo que vio tu reloj" resume sueño, noches malas, ritmo y entrenos sin anotar. Si no hay nada que decir, no llega.
- **Pasos → check-in de nutrición** (`nutricion.evaluar`):
  - Si la báscula se frena (tocaría bajar calorías) y tus pasos de la semana cayeron 15 %+ contra las 3 previas, el check-in dice "recupera tus pasos antes de bajar calorías" (estado `pasos`) y no recorta kcal.
  - En déficit, lo que más cae sin que te des cuenta es la actividad fuera del gym (NEAT; Rosenbaum & Leibel 2010). 3-4 mil pasos valen lo mismo que el ajuste mínimo de 100–150 kcal.
  - Si toca subir calorías, los pasos no frenan nada.
  - Nutri muestra una tarjeta "👟 Tus pasos". El dashboard y el aviso del domingo usan la misma evaluación.
- **Peso del reloj → Nutri:** los pesajes de Zepp pasan a Nutri solo los días sin pesaje tuyo (el que anotas siempre manda) y de los últimos 30 días.
- **Lo que no se usa:**
  - las calorías del reloj (error de 20–40 % en gasto energético, Shcherbina et al. 2017);
  - el SpO₂ y la respiración.

**Verificación.**

- `test_motor` §61, nueva:
  - noche corta, noche incompleta y pulso alto contra la base;
  - encuesta y reloj suman sin contar doble;
  - aviso de sueño;
  - ritmo real 1.25 → cada sesión cabe en 80 min reales y con menos series, con tope, sesiones absurdas ignoradas y el básquet fuera;
  - entrenos sin anotar y la notificación;
  - pasos → estado `pasos` sin recortar kcal;
  - peso del reloj solo en días sin pesaje;
  - copia local de ida y vuelta.
  - La prueba atrapó un error antes de subirlo: el pulso de una noche de 1.7 h contaba como "pulso alto".
- `app/tests/salud.test.ts`, nueva y en el CI. Con un .zip sintético armado en la prueba (cabeceras locales con campo extra y descriptor de datos, como los de iOS) prueba:
  - etapas unidas sin contar doble, reloj contra teléfono y percentil del pulso con lecturas basura;
  - pasos sin sumar fuentes y libras a kg;
  - entrenos de varias líneas y de una;
  - que no se lea `export_cda.xml`, el .xml suelto y los errores claros.
- La barra, probada en el navegador a 375 px:
  - en modo instalada la página se queda en 0 y el `body` se desplaza; la cabecera queda fija arriba y la barra pegada abajo;
  - con la barra despegada a propósito, el reparador la corrige dos veces y conserva la posición del scroll;
  - en modo navegador todo sigue igual.
  - En el iPhone real no se puede probar desde aquí.
- El importador, probado en modo demo (no escribe nada en tu cuenta) con un .zip sintético.

## CU. El motor en GitHub Actions mientras no hay VM (2026-12-07)

**Lo pediste así:** la suscripción de Azure se quedó sin créditos hasta febrero. Buscabas una alternativa gratis, y sin pagar los MXN 600 de prepago que pedía Google Cloud.

- **Sin VM se perdía:**
  - la rutina puntual del domingo (la laptop la generó tarde: lunes 15:57 y lunes 10:12);
  - el refresco cada 3 h: el "Aplicar" del check-in de Nutri y los datos del reloj se procesaban solo cuando corría la laptop;
  - el recordatorio de las 18:00.
- **GitHub Actions** (`.github/workflows/motor-nube.yml` + `nube.py`), gratis e ilimitado porque el repo es público:
  - `semanal`: domingo 22:00 y lunes 6:00 (segundo intento). Usa `respaldo_semanal.py`, que genera la rutina solo si falta, así que nube y laptop nunca se pisan.
  - `datos`: cada 3 h (`exportar_local.py`).
  - `recordatorio`: 18:05 de México.
  - Corre en hora de México (`TZ`). Si falta el secreto `MOTOR_ENV` (el contenido de `.env`), solo corre la prueba de conexión.
- **El repo es público, y los registros de Actions también.** `nube.py` manda la salida del motor a un archivo del runner que se borra al terminar. Solo muestra "OK" o el tipo de error con archivo y línea, nunca su mensaje (podría traer un peso o una hora de sueño).
- **La config vive también en MySQL** (`config_nube.py`, `get/guardar_config_motor.php`):
  - Actions arranca cada vez en una máquina nueva, pero la config cambia sola: el ajuste de kcal al tocar "Aplicar" y tu último pesaje.
  - Se baja antes de correr el motor y se sube si cambió.
  - La laptop usa la misma regla: si editaste la config en el dashboard local desde la última sincronización, gana la tuya; si no, gana la del servidor. Si MySQL no responde, la intenta traer de la VM y, si tampoco, usa la local.
- **El programador no se apaga solo:** GitHub desactiva los programados de un repo público tras 60 días sin cambios. La corrida del domingo lo vuelve a activar.
- **Prueba de conexión:** InfinityFree tiene un antibot. `nube.py prueba` comprueba desde GitHub que la API contesta en JSON, que el token es válido y que la config está en MySQL, sin mostrar ningún dato.

**Verificación.**

- `test_motor` §62, nueva:
  - máquina nueva: baja la config;
  - el cambio de kcal se sube y sin cambios no se resube;
  - sin cambios locales gana el servidor; editada en el dashboard gana la local;
  - servidor caído: no se toca el disco;
  - primera vez sube la local; sin config en ningún lado no corre;
  - el error de `nube.py` no lleva el mensaje;
  - cada horario del flujo tiene su tarea.
- `test_motor` §60: la prueba de "RPE siempre igual" usaba fechas relativas a hoy contra una semana fija (2026-11-23). Con el tiempo esas fechas cayeron después de esa semana y fallaba. Ahora usa fechas fijas.

## CV. La nube se pone al corriente aunque GitHub llegue tarde (2026-12-14)

**Lo notaste así:** prendiste la laptop el lunes y corrió el motor, cuando se suponía que GitHub ya lo hacía.

- **Qué pasó:** el programador de GitHub no es puntual. En la primera semana lanzó 18 corridas de ~65:
  - la rutina del domingo 22:00 y del lunes 6:00, ninguna vez; la generó la laptop el lunes a las 11:39;
  - el recordatorio de las 18:05, entre 10 y 14.5 h tarde, de madrugada. Como solo actuaba a las 18:00, no avisó nunca;
  - los datos, unas 2 veces al día en vez de 8.
- **Antes** cada horario tenía su tarea, así que una corrida atrasada hacía lo que ya no tocaba. La guía decía que los atrasos eran de 5–30 min: era falso.
- **Ahora** (`nube.py auto`) cada corrida hace todo lo pendiente, según la hora real de México:
  - la rutina, desde el domingo 22:00, si falta. El domingo en la tarde no, porque faltarían los entrenos de ese día;
  - los datos, siempre;
  - el recordatorio, entre `recordatorio_hora` y 4 h después, una vez al día. La marca va también en la config, porque Actions no guarda archivos.
- Si una tarea falla, las demás corren igual. El error dice cuál falló, sin datos.
- Horarios en minutos raros (9, 41, 37, 13 y 43), porque GitHub se satura al inicio de cada hora.
- **Reloj externo** (`servidor/reloj_google.gs`): un script en la cuenta de Google del usuario pide una corrida `auto` cada hora por la API, que arranca al momento. El token solo puede lanzar corridas de este repo y vive en las propiedades del script, nunca en el repo. La primera corrida, a mano a las 12:42, arrancó en GitHub ese mismo minuto. Ver [`MOTOR_EN_LA_NUBE.md`](MOTOR_EN_LA_NUBE.md), sección 4.

**Verificación:** `test_motor` §62 (cuándo toca la rutina, ventana del recordatorio, sin repetir en el día, un fallo no detiene lo demás, el error no lleva datos).

## CW. La laptop y la nube comparten la config, y limpieza de la documentación (2026-12-14)

- **Lo que editas en el dashboard de la laptop llega a la nube** (`config_nube.py`, `dashboard.py`, `respaldo_semanal.py`):
  - Antes, la laptop solo subía la config si le tocaba generar la rutina. Desde que la nube la genera, ese momento ya no llegaba: un cambio de enfoque o de duración se quedaba en la laptop.
  - Ahora se sincroniza al abrir el dashboard, después de cada cambio y cada vez que corre el respaldo, haya o no que generar.
- **Si los dos lados cambiaron algo, se mezcla campo por campo.** Antes ganaba una config completa: cambiar la duración podía borrar el ajuste de calorías que acababa de aplicar la nube.
- **La laptop ya no trae la config de la VM.** Al volver a prenderla tendría una config de noviembre, que habría pisado la actual.
- **Documentación:** reescrita para describir cómo funciona hoy. La VM, en su propia guía ([`VM_AZURE.md`](VM_AZURE.md)). El programa que genera el PDF de los motores ya está en el repo (`docs/fuente/`).
- **Se quitó lo que ya no se usaba:** la guía de Power BI (la reemplazó el dashboard), el plan de sprints de julio y `migrar_a_nutri.py` (la copia de datos a Nutri se hizo una vez, en noviembre). Siguen en el historial de git.

**Verificación:** `test_motor` §62: la mezcla con cambios en los dos lados, que las dos configs queden iguales, que importar el dashboard no toque la config real y que la laptop sincronice aunque la rutina ya esté.

## CX. El motor más preciso, y la sesión y el menú se ajustan a tu día (2026-12-14)

Bitácora con hora y archivos: [`actualizaciones_2026-12-14.md`](../actualizaciones_2026-12-14.md).

**Motor:**

- **Un solo reloj del ciclo** (`planificar.estado_ciclo`). La semana contaba lo entrenado, pero la rotación de ejercicios y las series ganadas en la encuesta contaban el calendario: faltar una semana podía cambiarte los ejercicios a medio ciclo y borrar series justo antes del pico.
- **Lastre:** en fondos y dominadas la carga es tu cuerpo más el disco. Antes, "−10 %" se le quitaba solo al disco.
- **RPE que no informa:** el 8 que la app manda solo en abdomen ya no hace creer que no registras. Clavar el RPE 8 casi siempre tampoco, si de vez en cuando hay otros valores.
- **Rest-Pause y Drop Set:** sumar los tramos como una sola serie inflaba el 1RM estimado; ahora se descarta. Para el volumen, esa serie cuenta 1.5: a igual volumen, Rest-Pause y Drop Set hacen crecer parecido a las series normales (Prestes et al. 2019; Enes et al. 2021), así que los tramos extra son trabajo que cuenta. El 1.5 es un valor prudente elegido aquí, no una cifra de esos estudios.
- **Rotar no es desentrenar:** si seguiste el mismo movimiento con otra variante, se descuenta como máximo 2.5 %.
- **Prioridades:** bíceps, tríceps, pecho, dorsales, cuádriceps, glúteos e isquios ya suman trabajo de verdad, no solo hombros. Y el tiempo que sobra va primero a lo que no llega a su MEV. En 72 combinaciones, lo que falta para llegar al mínimo bajó 25 %.

**Nutrición:**

- **Gasto real (TDEE):** lo que comes menos lo que cambia tu peso en energía (7,700 kcal por kg), como hace MacroFactor. Solo cuenta días terminados con 3 o más comidas.
- **Adherencia antes que recorte:** si comes 300 kcal o más fuera de tu meta, cambiar la meta no arregla nada; primero se pide cumplirla.
- **Peso suavizado (EWMA):** un pico de agua de dos días ya no dispara un ajuste.
- **Menú:** vaciar el refri, comidas libres y conservar recetas si cambian las calorías a media semana.

**Reloj:** HRV contra tu propia banda de 28 días (Plews et al. 2013: lo que informa es salirte de tu variación normal, no un valor fijo), pulso en reposo como respaldo y deporte. Límite: Salud da la HRV como SDNN y aquí se promedia el día entero, menos fino que la medición en ayunas de ese estudio; por eso solo cuenta una caída clara.

**App:** sesión de 45 o 30 min, día suave que de verdad baja la carga, back-off con la misma curva que el motor, tramos extra, aproximación con un toque, y los días que mueves llegan a Nutri y al recordatorio.

**Verificación:** `test_motor` §63–67, `test_menu` (refri, comidas libres, menú rehecho), `app/tests/sesion-hoy.test.ts`, y las pantallas en el navegador a 375 px en modo demo. No se pudo probar con datos reales del reloj ni de Nutri: todavía no hay.

## CY. El motor aprende cuántas series te funcionan, y el mesociclo se reinicia desde el dashboard (2026-12-14)

**Problema.** Los rangos de volumen (MEV, MAV, MRV) son de población, y la respuesta es muy individual. La encuesta ya movía series dentro del ciclo, pero todo se borraba al empezar el siguiente.

**Evidencia.** En gente entrenada, ajustar el volumen al que cada quien ya hacía dio más músculo que un volumen estándar (Scarpelli et al. 2022). Pero subirlo 30 o 60 % no fue mejor que mantenerlo (seguimiento de 2025). La conclusión práctica: cambios chicos, comparados contra ti mismo, y deshacer lo que no ayuda.

**Lo que se probó primero y no funcionó.** Decidir por la fuerza de cada músculo dentro del ciclo. En el simulador, con atletas que necesitan 9, 14 o 22 series, acertaba como un volado: en 4 semanas la fatiga baja la fuerza de todos a la vez, y el ruido (~0.3 %/semana) tapa el efecto de 2 series. La encuesta sí los separaba: −0.6, +1.6 y +3.2 de media.

**Arreglo** (`aprendizaje.py`):
- **Decide la encuesta:** te recuperas de sobra → +2 series; no te recuperas → −2. Hasta ±4, sin bajar del MEV ni pasar del MRV, y nunca suma en definición.
- **La fuerza solo frena:** si tras subir, ese músculo se queda atrás de los demás (así se descuenta la fatiga general), se deshace y no se repite en 2 ciclos.
- **No guarda nada:** repasa todos tus ciclos cada vez. `get_feedback.php` ahora da hasta 730 días para eso.

**Reiniciar el mesociclo:** botón en el dashboard. Queda en la config (`mes_inicio`), que también lee la nube.

**Verificación:** `test_motor` §68 y `test_simulacion`. En 25 semanas, a quien necesita poco le quitó series (17 bajas y 3 subidas) y a quien necesita mucho le sumó (+3.2 de media). La fuerza mejoró un poco en los tres: +0.10, +0.14 y +0.25 puntos. Es poco, pero va en la dirección correcta.

## CZ. Máquinas de tríceps y el lastre, sin confusiones (2026-12-14)

Un entreno real quedó mal leído: el usuario hizo fondos sentado en una máquina ("triceps press") y, como el catálogo no la tenía, lo anotó como **Fondos en Banco**. Ese ejercicio es de peso corporal: el motor lee el número como lastre y le suma el cuerpo, así que la semana siguiente habría planeado un peso imposible.

- **Nuevo ejercicio `Press Triceps en Maquina`** (aislamiento de tríceps, máquina, bloque C, preferencia 7, así que el motor no lo elige solo). Sale en "Máquina ocupada" junto a los demás de tríceps. En una máquina sentado el peso es el de la pila y el cuerpo no cuenta.
- **En los ejercicios de peso corporal el campo dice "Lastre (kg)"**, no "Peso". Al cambiar a uno de ellos desde otro ejercicio, las series que faltan empiezan en 0: el peso del original no sirve como lastre.
- **El entreno se corrigió** reenviándolo igual que la app al tocar "Actualizar": las mismas series y la misma nota, solo con el nombre correcto. Se comparó antes y después: sin otras diferencias.

## DA. Entreno en casa con ligas, cardio de carrera y cambios programados por fecha (2026-12-21)

Plan del usuario: del sábado 26-dic, un mesociclo en casa solo con ligas (tubos de 10-50 lb) y peso corporal, con más cardio para bajar grasa sin frenar el músculo. Detalle en [PLAN_SPRINTS_LIGAS_CARDIO.md](PLAN_SPRINTS_LIGAS_CARDIO.md).

- **Enfoque `cardio_recomposicion`:** reps de 8-20 (las ligas rinden mejor en rangos medios y altos), proteína de 2.0-2.4 g/kg, déficit de unos 300 kcal y tendencia de −0.15 a −0.65 %/sem.
- **Ligas:** 53 ejercicios en todos los patrones. El peso sale en una combinación real de tubos (10 lb = 4.5 kg; hasta 150 lb = 67.5 kg). Entre 10 y 20 lb hay +100 %, así que con ligas el tope de subida permite al menos un tubo más. Solo con ligas: en mancuernas chicas ese cambio movía planes que ya funcionaban (la simulación de principiante lo detectó). **Corregido en la tanda DB: ese tope subía de tubo demasiado pronto.**
- **En casa:** fuera dominadas, paralelas y todo lo que pide una estación de gym. El peso corporal no lleva lastre (no hay discos): progresa con reps y bajando en 3 s.
- **Cardio polarizado:** HIIT de carrera + cuerda el martes, Zona 2 el jueves (víspera de pierna) y finisher de cuerda tras el segundo torso. El cardio no frena la hipertrofia ni la fuerza máxima; solo baja la fuerza explosiva, y sobre todo en la misma sesión (Schumann 2022). En fibras hay un efecto pequeño, mayor con carrera que con bici (Lundberg 2022). De ahí los días propios y el HIIT lejos de pierna; ese reparto es criterio práctico, no algo medido tal cual. Los días de carrera cuentan unos 7 MET (trote general en el Compendio de Ainsworth), no los 4 de la elíptica.
- **El gym queda intacto:** las ligas y lo de casa (`SOLO_CASA`) nunca entran a un plan de gym, ni a su rotación. Comparado contra la versión anterior: **0 de 1,000** combinaciones de enfoque, split, equipo y prioridades cambian, y el plan real del usuario sale idéntico en las 3 semanas siguientes. Sin esto, el cardio de los gyms sin máquinas pasaba a correr y la pantorrilla y el core rotaban distinto.
- **Cambios programados:** la config nueva entra el día indicado (`cambios_programados`) y se guarda en el disco ese día, en la corrida diaria, no al planear: un "Recalcular" el miércoles la activaba días antes. Si la marca de aplicado se pierde al mezclar laptop y nube, ya no pisa el respaldo. Al volver a la config anterior empieza una S1 nueva, no el ciclo viejo.
- **Semana partida:** si el cambio entra a media semana, solo se suben los días nuevos (`actualizar_plan.php` con `solo_dias`). Antes se borraba y recreaba la semana entera: las series ya registradas perdían su enlace al plan y un teléfono con la rutina abierta no podía guardar. Además, `guardar_entreno.php` guarda sin enlace un `plan_id` que ya no existe en vez de fallar.
- **App:** chip de tubos, + de tubo en tubo, nota propia para el HIIT, peso en el core con liga y músculos para los 7 ejercicios con liga que salían sin ninguno.
- **Volver de una pausa con ligas:** el −10 % de carga se redondeaba al tubo de abajo, y de 20 lb pasaba a 10 lb (−50 %). Ahora va a la combinación más cercana. Si es la misma, la nota dice "mismos tubos" y el esfuerzo baja con las reps en reserva. Barra, mancuernas y máquinas siguen redondeando hacia abajo.
- **Corregir un nombre ya registrado:** `renombrar_ejercicio.php` cambia solo el nombre de las series de un día. Reenviar el día entero borraría las notas viejas, que la API no devuelve.
- **Correcciones del catálogo:** fuera la "elevación frontal con liga", que estaba en el patrón del deltoides lateral (le quitaba el hueco a las laterales con el frontal ya al tope por los press).

## DB. Ligas que progresan de verdad, cardio por semanas y cronómetro (2026-12-21)

**Error de la tanda DA, corregido.** Con el rango completo, la regla de siempre subía "al menos un escalón". Con discos de 1.25 kg no importa; con tubos, 10 → 20 lb es el doble. Tras 20 laterales con 10 lb pedía 15-20 con 20 lb, por encima del 1RM estimado. Simulado 8 sesiones: rebotaba entre 10 lb fáciles y 20 lb con 0-2 reps.

- **Progresión con ligas (`carga_liga`):** se cambia de tubo solo si el siguiente deja las reps mínimas del rango (o 8+ cuando ya haces 25). Si no, mismo tubo y más reps, hasta 30. A las 30, si el siguiente aún queda lejos, la nota pide tensar más la liga. Progresar por reps o por carga dio las mismas ganancias (Chaves 2024: 39 principiantes, extensión de pierna, 10 semanas), y la hipertrofia no dependió de la carga en series al fallo (Lopez 2021; la fuerza máxima sí sube más con cargas altas). En la simulación ya no pide nada con lo que salgan menos de 8 reps. La app usa la misma regla dentro de la sesión (`ajusteLiga`).
- **Cardio que progresa (`cardio.py`):** antes eran 35-45 min iguales las 5 semanas. Ahora parte de tu nivel (`cardio_nivel`, por defecto el más conservador) y después de los minutos que registras. El trote sube como mucho 10 % sobre la sesión más larga de los últimos 30 días: pasarse de ahí en una sesión se asoció con más lesiones por sobreuso en 5,205 corredores (Schuster Brandt Frandsen 2025; midió distancia, aquí se usan minutos). Intervalos y cuerda suben una ronda por semana, por criterio práctico. En la descarga todo baja a cerca del 60 %.
- **Prueba S1 contra S4 (`prueba_ligas.py`):** los kg de una liga no se comparan con los del gym. En la S4 vuelve el tubo de la S1 y el dashboard compara las reps (más las que quedaban según el RPE). Hasta 2 reps de diferencia se toma como ruido.
- **Cronómetro de cardio:** pantalla completa, con rondas, avisos sonoros y color por fase. Cuenta con la hora real: si el teléfono se duerme, al volver está en la fase correcta. Al terminar anota los minutos.
- **Anclaje:** sale del título como etiqueta, y los aislamientos se ordenan para mover menos la liga en la puerta. Los Bloques A y B no se tocan.
- **Colores del kit:** cada quien elige el color de sus tubos; cambian por marca, así que no se adivinan.
- **En casa solo se ofrece lo que se puede hacer en casa:** "Cambiar ejercicio" muestra ligas y peso corporal (antes salían barra y máquinas). El calentamiento usa tubos que existen (antes pedía 12.5, 15 y 20 kg). El cambio por dolor y "usar siempre" respetan el equipo: un dolor repetido en casa cambiaba una liga por press de banca con barra.
- **El gym sigue intacto:** 0 de 1,000 combinaciones cambian.

Contexto del plan: las ligas dan ganancias de fuerza similares a pesas y máquinas (Lopes 2019, 8 estudios); un déficit de unas 500 kcal/día frenó la ganancia de masa magra (Murphy y Koehler 2022; el plan usa unas 300); y el HIIT y el cardio continuo reducen grasa por igual, y poco por sí solos (Keating 2017).

## DC. Velocidad punta y resistencia (2026-12-21)

Objetivo del usuario: correr más rápido, aguantar más tiempo y bajar de peso. El plan de cardio entrenaba lo segundo y lo tercero, pero no la velocidad punta: los intervalos con descanso corto se hacen por debajo de la velocidad máxima.

- **`cardio_objetivo: "velocidad_resistencia"`:** el martes empieza con **sprints** y sigue con 4-6 rondas de intervalos. Ese día no hay cuerda, por el impacto. El jueves sigue el trote continuo que crece.
- **Sprints cortos con descanso casi completo.** La revisión de Haugen 2019 recoge 10-30 m a tope con 4-15 min de descanso, y para poco entrenados 20 m de impulso y 10 m lanzados con unos 4 min. Es sobre todo práctica de entrenadores: los autores avisan que faltan estudios.
- **Entrada por etapas:** progresivos al 75 %, 85 %, 90-95 % y a tope. Avanza por sesión hecha, no por calendario. En velocistas, dos de cada tres lesiones de isquios cayeron en la fase en que sube la intensidad y baja el volumen (Haugen 2019).
- **Piernas frescas:** los sprints van primero y sin pierna el día anterior ni el siguiente. La misma revisión pide 48-72 h entre sesiones intensas.
- **Curl nórdico todas las semanas:** incluirlo en la prevención redujo a la mitad las lesiones de isquios (van Dyk 2019, 8,459 atletas). La rotación por ciclo podía dejarlo fuera.
- **Por qué mezclar las dos cosas:** en 25 adultos sanos, 8 semanas de sprints de 30 s o de trote continuo mejoraron parecido el VO2máx y los 60 m; los sprints ayudaron más a repetir la velocidad, y solo el trote bajó el pulso a ritmo cómodo (Litleskare 2020). Las tres lesiones menores fueron en el grupo de sprints (una, ajena al entrenamiento).
- **Peso:** lo mueve sobre todo la dieta (ver la tanda DB). El déficit no cambia.
- **Medir:** el dashboard muestra tu trote más largo por semana ("Cuánto aguantas corriendo", pestaña Volumen). La velocidad punta aún no se registra en la app.
- **Calentamiento:** uno propio para sprints, y versiones para casa. Antes pedían barra vacía, polea o elíptica.

## DD. Mover un día también acomoda los accesorios (2026-12-22)

**Problema (reportado con captura).** El usuario pasó el descanso al lunes y cuatro días salieron en rojo: "Hombros sin 48 h de descanso" tres veces y "Core" una. Pecho, espalda y pierna sí descansaban. Lo que chocaba eran aislamientos: el motor los reparte contando con el orden original, y al mover un día quedan pegados.

**Cambio.**

- **Los accesorios siguen al día** (`accesorios.ts`). Después de acomodar los días, se prueba pasar cada aislamiento a otra sesión, solo o intercambiado con otro, y se hace si un músculo deja de repetirse.
  - No se quita ninguna serie. No se tocan los básicos (bloques A y B), el cardio, las superseries, lo ya entrenado ni la sesión que llevas a medias.
  - Cada quien con su equipo: una polea no se va a un día de casa, ni una liga a uno de gym.
  - Un día no recibe más de 3 series extra. Tampoco se amontona un músculo que ya pasa de 11 series en la sesión: de ahí en adelante, sumar no mejora de forma clara (Remmert 2026).
  - Siempre se parte del plan del motor, así que mover dos veces no acumula cambios. Con el orden original, el plan queda como lo hizo el motor.
- **Rojo solo para músculos grandes** (pecho, espalda, pierna). Si se repite uno chico (hombro, brazo, core) sale en gris: "Repite hombros · sin problema". En dos ensayos, entrenar tres días seguidos o alternos dio la misma fuerza y composición corporal (Yang 2018, 30 hombres, 12 semanas; Carvalho 2018, 21 hombres, 7 semanas). Son estudios chicos y con todo el cuerpo por sesión, así que el rojo se queda, por precaución, para los grandes.
- **Los sprints cuentan como pierna** (isquios 4; cuádriceps, glúteos y gemelos 3). Antes valían cero: se podía dejar pierna el día anterior sin aviso.
- **Semana partida entre gym y casa:** una sesión de gym ya no se acomoda sola en un día de casa. Si la pones tú, el mensaje lo dice.

**En el servidor.** La fila del plan se mueve, no se recrea: conserva su id y las series no pierden el enlace. El original se guarda en `plan_ajuste` para "Restaurar". Una fila con series registradas no se toca.

**Tu caso:** de 4 días con aviso a 1 en gris, moviendo dos accesorios y sin perder series.

**Se descartó** recortar series para quitar el aviso, que fue la primera versión: si repetir un músculo chico no perjudica, quitarle volumen no se justifica.

**Verificación.**

- `accesorios.test.ts`: el caso real y las 112 formas de mover un día en dos semanas distintas (mismas series, nunca queda peor, equipo correcto, siempre reversible).
- `ajustes_plan.test.php`: el endpoint contra una base temporal en memoria.
- App compilada con la API de PHP real y una base de prueba, a 375 px: mover, mover otra vez, Restaurar sin conexión y reabrir, y mover con el entreno de hoy empezado.

## DE. Más de 1,000 platillos, favoritos y un menú que no se repite (2026-12-28)

**El problema no era solo cuántas recetas había.** Con 339, una simulación de 12 semanas servía 19 desayunos, 18 comidas, 26 cenas y 11 colaciones distintas: el 62 % de los desayunos y el 72 % de las colaciones se repetían de una semana a la siguiente. El generador escogía siempre las más baratas y no recordaba nada, así que agregar recetas sin cambiarlo no habría servido.

| | Antes | Ahora (5 semanas simuladas) |
|---|---|---|
| Recetas (desayuno, comida y cena) | 266 | 1,265 |
| Colaciones | 73 | 173 |
| Platillos repetidos de una semana a otra | 30 a 72 % | 0 (salvo favoritos) |
| Opciones para "Cambiar" una comida | 3 o 4 | 6, distintas cada día |

- **Recetario por piezas.** Un platillo de casa casi siempre es el mismo con cambios: la salsa, la carne, la verdura y con qué se sirve. Cada pieza está escrita una vez con sus gramos y sus pasos, y las combinaciones que existen de verdad se eligieron a mano. Cada receta se revisa sola: kcal, proteína y costo dentro de rango, ingredientes que existen, pasos completos y ninguna igual a otra.
- **Porciones parejas.** El menú sirve las tres comidas del día con la misma escala, así que las porciones base se emparejan por tiempo de comida.
- **Memoria de 8 semanas**, rotación por platillo dentro de la semana y tope a las carnes procesadas (salchicha 1, chorizo 2 y jamón 4 veces por semana): 50 g **al día** se asocian con 18 % más riesgo de cáncer colorrectal (IARC/OMS 2015).
- **Favoritos.** Se repiten con un tope semanal para que no llenen el menú, y lo parecido (mismo platillo, misma proteína, ingredientes en común) sale más.
- **Precios locales.** Se cambiaron por los que Profeco observó en la Ciudad de México del 17 al 23 de diciembre de 2026 (10,848 registros; mediana por cadena) y el mayoreo de la Central de Abasto del 28 de diciembre (SNIIM). Al comparar 36 productos que están en las dos fuentes, el mercado público cobra **1.9 veces** el mayoreo (mediana), no 1.3 como se suponía: los costos de antes estaban por debajo de lo real.
- **Presupuesto sobre el gasto real.** Se compara con lo que pagas en la caja (paquetes enteros) menos lo que te queda en la despensa. Al elegir recetas también cuenta lo que se echaría a perder de cada paquete. Si no cabe, el menú cambia comidas por otras de sus propias opciones, buscando la que más baja ese gasto: casi siempre la que aprovecha algo ya comprado. Si ni así, primero puede volver algo que comiste hace un mes y repetir dentro de la semana es lo último. Con tope de $600, 48 semanas simuladas (tres tramos de 16) cupieron todas: 25 platillos distintos por semana (en una fueron 18), 0 de la semana anterior, más de 200 distintos en 4 meses y $595 de gasto medio. En la caja no es parejo: la primera semana se compra la despensa ($830 a $885) y desde la quinta promedia ~$625, porque lo que sobra ya viene palomeado en la lista siguiente y el menú lo prefiere.
- **Lo abierto cuenta como abierto.** La lista decía que media pechuga o una lata de sardina abierta alcanzaban "para otras semanas". El pollo crudo dura 1 o 2 días en el refri y una lata abierta, 3 o 4 (FoodSafety.gov). Ahora manda al congelador lo que solo aguanta congelado, la leche abierta cuenta una semana y la lista recuerda congelar la carne cruda que no se use en 2 días. También decía "congélalo" de la lechuga o el pepino; ya no.
- **Claras de huevo fresco.** El recetario pedía "50 g de claras" y la lista, un envase de un litro que abierto dura 3 días y no se congela (USDA). Ahora la receta dice "2 claras" y la lista pide huevo para apartarlas; el envase solo sale si son muchas.
- **Topes con sobras.** Los topes semanales (sardina 2, salchicha 1, chorizo 2...) contaban las sobras un día tarde y la sardina podía salir 3 veces. Un guiso para dos días cuenta dos desde que se cocina.
- **La demo leía la configuración real.** Al armar el escenario del atleta virtual, el motor releía por dentro `config_usuario.json`: el ejemplo público cambiaba según lo que tuviera la laptop. Ahora ve solo la suya, y una prueba lo vigila.
- **Recetario sin abrir al cambiar de red.** InfinityFree contesta 200 con una página de verificación; el service worker la guardaba como si fuera `recetario.json`. Ya no guarda páginas HTML como archivos, y "Reintentar" recarga la app si hace falta.
- **Pruebas largas en varios procesos.** `test_barrido` (ya son 23 040 semanas: con el enfoque de cardio son 6) y `test_simulacion` se reparten en 4 procesos con la misma salida: de 327 a 131 s y de 282 a 151 s.
- **Temporada.** Las frutas con temporada marcada solo salen en sus meses (calendario del IMSS).

Límites: los precios son una foto de una semana; las tiendas 3B no publican los suyos; los nutrimentos son aproximados (USDA y tablas mexicanas), y las porciones de lo que se compra por manojo o pieza son estimadas. La dieta baja en carbohidratos no siempre llega a su regla, sobre todo con muchas kcal (con 90 kg, la mitad de los días): el recetario es de comida de casa, con pocas recetas altas en grasa buena. El menú avisa qué días no pudo.

Fuentes: [Profeco, Quién es Quién en los Precios](https://qqp.profeco.gob.mx/) · [SNIIM, Secretaría de Economía](http://www.economia-sniim.gob.mx/) · [OMS, carcinogenicidad de la carne procesada](https://www.who.int/news-room/questions-and-answers/item/cancer-carcinogenicity-of-the-consumption-of-red-meat-and-processed-meat) · [FoodSafety.gov, tiempos de refrigerador y congelador](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts) · [USDA FSIS, productos de huevo](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/eggs/egg-products-and-food-safety) · [USDA FSIS, latas y alimentos de alacena](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/shelf-stable-food).

## DF. Perfiles con cuidados y copias independientes en Cloudflare (2026-12-30)

Para personas que necesitan ir con más cuidado (nunca han entrenado, presión alta controlada, molestias de espalda baja o ciática, o poco apetito por un tratamiento), todo se activa de forma opcional desde `config_usuario.json` (`cuidados`, `sexo`, `edad`, `estatura_cm`, `actividad`, `kcal_deficit`). Sin esas claves el motor funciona exactamente igual que antes.

- **Por qué no servían las fórmulas estándar:** multiplicar `g/kg × peso total` sobreestima el gasto y la proteína en personas con IMC alto (en los ensayos iniciales superaba por más de 1,000 kcal y daba más de 200 g de proteína al día). Con `sexo`, `edad` y `estatura_cm`, el gasto en reposo se estima con **Mifflin-St Jeor**, la ecuación con mejor desempeño en obesidad (Frankenfield 2005; [PubMed 23631843](https://pubmed.ncbi.nlm.nih.gov/23631843/)). El objetivo nunca baja del metabolismo basal ni del piso por sexo (1,200 kcal mujeres / 1,500 hombres). La proteína (1.2–1.6 g/kg) se calcula sobre **peso ajustado** arriba de IMC 25 (`peso_IMC25 + 0.25 × excedente`) de manera continua, sin saltos bruscos al bajar de peso.
- **Entrenamiento con cuidados (`principiante`, `presion`, `espalda`, `apetito`):** 3 días de cuerpo completo en máquinas y poleas con respaldo o pecho apoyado (sin barra, peso muerto, carga axial ni fallo; [NICE NG59](https://www.nice.org.uk/guidance/ng59/chapter/Recommendations) para lumbalgia/ciática) + 2 días de cardio suave conversacional. Semana 1 con 1 serie por ejercicio; semanas 2–4 con 2 series (`Tradicional Suave`, RIR ~4) y tope de progresión de +2.5 kg/semana solo con RPE ≤ 7. En la app se muestran avisos de no entrenar con presión ≥180/110 mmHg en reposo, no aguantar el aire (evitar maniobra de Valsalva) y señales de alarma ([ACSM FITT para hipertensión](https://acsm.org/wp-content/uploads/2025/01/fitt-recommendations-for-hypertension_update.pdf), [American Heart Association](https://www.heart.org/en/health-topics/high-blood-pressure/changes-you-can-make-to-manage-high-blood-pressure/getting-active-to-control-high-blood-pressure), [Rev Port Cardiol 2024](https://revportcardiol.org/en-cardiovascular-benefits-resistance-exercise-it-s-articulo-S0870255124001173), [evaluación previa al ejercicio](https://pmc.ncbi.nlm.nih.gov/articles/PMC4926293/)).
- **Poco apetito / tratamiento GLP-1 y presión en Nutri:** prioridad a la proteína, alerta en el check-in si la pérdida supera el 1 % del peso por semana ([consenso nutricional GLP-1 2025, PMC12304835](https://pmc.ncbi.nlm.nih.gov/articles/PMC12304835/)), menú mexicano bajo en sodio sin embutidos y con sodio diario estimado ([guía DASH, NHLBI](https://www.nhlbi.nih.gov/education/dash/following-dash)), valores de referencia de calcio y hierro por sexo y edad ([NIH calcio](https://ods.od.nih.gov/factsheets/Calcium-HealthProfessional/), [NIH hierro](https://ods.od.nih.gov/factsheets/Iron-HealthProfessional/)) y sin sugerir creatina.
- **Copias aisladas en Cloudflare y seguridad:** API y 17 tablas reescritas en Cloudflare Workers + D1 (`cloudflare/worker.mjs` y `cloudflare/esquema.sql`), verificadas con 344 comprobaciones de contrato frente a PHP + MySQL (`cloudflare/tests/contrato.mjs`). El motor principal y las copias envían el token en la cabecera `X-API-Token` (no en la URL), las copias no incluyen el token en el bundle (`acceso.ts` lo solicita en pantalla y vuelve a pedirlo ante `401`), y cada app limpia solo las cachés de su propio service worker.

## Referencias principales
- Yang Y et al. (2018). *Effects of Consecutive Versus Non-consecutive Days of Resistance Training on Strength, Body Composition, and Red Blood Cells.* Front Physiol 9:725. doi:10.3389/fphys.2018.00725
- da Silva Carvalho AD, Rodrigues Santos JA (2018). *Nonconsecutive versus consecutive-day resistance training in recreationally trained subjects.* J Sports Med Phys Fitness 58(3). doi:10.23736/S0022-4707.16.06660-3
- Remmert JF et al. (2026). *Is There Too Much of a Good Thing? Meta-regressions of the Effect of Per-Session Volume on Hypertrophy and Strength: A Systematic Review.* Sports Med. doi:10.1007/s40279-026-02590-6
- Haugen T, Seiler S, Sandbakk Ø, Tønnessen E (2019). *The Training and Development of Elite Sprint Performance: an Integration of Scientific and Best Practice Literature.* Sports Med Open. doi:10.1186/s40798-019-0221-0
- van Dyk N, Behan FP, Whiteley R (2019). *Including the Nordic hamstring exercise in injury prevention programmes halves the rate of hamstring injuries: a systematic review and meta-analysis of 8459 athletes.* Br J Sports Med. doi:10.1136/bjsports-2018-100045
- Litleskare S et al. (2020). *Sprint Interval Running and Continuous Running Produce Training Specific Adaptations, Despite a Similar Improvement of Aerobic Endurance Capacity.* Int J Environ Res Public Health 17(11). doi:10.3390/ijerph17113865
- Chaves TS et al. (2024). *Effects of Resistance Training Overload Progression Protocols on Strength and Muscle Mass.* Int J Sports Med 45(7). doi:10.1055/a-2256-5857
- Lopez P et al. (2021). *Resistance Training Load Effects on Muscle Hypertrophy and Strength Gain: Systematic Review and Network Meta-analysis.* Med Sci Sports Exerc 53(6). doi:10.1249/MSS.0000000000002585
- Lopes JSS et al. (2019). *Effects of training with elastic resistance versus conventional resistance on muscular strength: A systematic review and meta-analysis.* SAGE Open Med 7. doi:10.1177/2050312119831116
- Schuster Brandt Frandsen J et al. (2025). *How much running is too much? Identifying high-risk running sessions in a 5200-person cohort study.* Br J Sports Med 59(17). doi:10.1136/bjsports-2024-109380
- Murphy C, Koehler K (2022). *Energy deficiency impairs resistance training gains in lean mass but not strength: A meta-analysis and meta-regression.* Scand J Med Sci Sports. doi:10.1111/sms.14075
- Keating SE et al. (2017). *A systematic review and meta-analysis of interval training versus moderate-intensity continuous training on body adiposity.* Obes Rev 18(8). doi:10.1111/obr.12536
- Schumann M, Feuerbacher JF, Sünkeler M, et al. (2022). *Compatibility of Concurrent Aerobic and Strength Training for Skeletal Muscle Size and Function: An Updated Systematic Review and Meta-Analysis.* Sports Med 52. doi:10.1007/s40279-021-01587-7
- Lundberg TR, Feuerbacher JF, Sünkeler M, Schumann M (2022). *The Effects of Concurrent Aerobic and Strength Training on Muscle Fiber Hypertrophy: A Systematic Review and Meta-Analysis.* Sports Med 52(10). doi:10.1007/s40279-022-01688-x

- Refalo MC et al. (2023). *Influence of resistance training proximity-to-failure on skeletal muscle hypertrophy: systematic review with meta-analysis.* Sports Med.
- Robinson ZP et al. (2024). *Exploring the dose-response relationship between estimated resistance training proximity to failure, strength gain, and muscle hypertrophy.* Meta-analysis.
- Grgic J et al. (2022). *Effects of resistance training performed to repetition failure or non-failure on muscular strength and hypertrophy.* J Sport Health Sci.
- Schoenfeld BJ et al. (2016). *Longer interset rest periods enhance muscle strength and hypertrophy in resistance-trained men.* J Strength Cond Res.
- Schoenfeld BJ, Ogborn D, Krieger JW (2017). *Dose-response relationship between weekly resistance training volume and increases in muscle mass.* J Sports Sci.
- Pelland J et al. (2024). *The resistance training dose-response: meta-regressions of volume and hypertrophy/strength.*
- Iraki J, Fitschen P, Espinar S, Helms E (2019). *Nutrition recommendations for bodybuilders in the off-season.* Sports (Basel).
- Helms ER et al. (2014). *Evidence-based recommendations for natural bodybuilding contest preparation: nutrition and supplementation.* JISSN.
- Bosquet L et al. (2013). *Effect of training cessation on muscular performance: a meta-analysis.* Scand J Med Sci Sports (la fuerza se mantiene ~3 semanas sin entrenar).
- Barakat C et al. (2020). *Body recomposition: can trained individuals build muscle and lose fat at the same time?* Strength Cond J.
- Buchheit M (2014). *Monitoring training status with HR measures: do all roads lead to Rome?* Front Physiol (pulso en reposo sobre la base individual).
- Scarpelli MC et al. (2022). *Muscle hypertrophy response is affected by previous resistance training volume in trained individuals.* J Strength Cond Res.
- Prestes J et al. (2019). *Strength and muscular adaptations after 6 weeks of rest-pause vs. traditional multiple-sets resistance training in trained subjects.* J Strength Cond Res.
- Enes A et al. (2021). *Rest-pause and drop-set training elicit similar strength and hypertrophy adaptations compared with traditional sets in resistance-trained males.* Appl Physiol Nutr Metab.
- Plews DJ et al. (2013). *Training adaptation and heart rate variability in elite endurance athletes: opening the door to effective monitoring.* Sports Med.
- Radin JM et al. (2020). *Harnessing wearable device data to improve state-level real-time surveillance of influenza-like illness in the USA.* Lancet Digit Health (pulso en reposo elevado de los relojes).
- Saw AE, Main LC, Gastin PB (2016). *Monitoring the athlete training response: subjective self-reported measures trump commonly used objective measures.* Br J Sports Med.
- Watson NF et al. (2015). *Recommended amount of sleep for a healthy adult: a joint consensus statement of the AASM and SRS.* Sleep (7 h o más).
- Nedeltcheva AV et al. (2010). *Insufficient sleep undermines dietary efforts to reduce adiposity.* Ann Intern Med.
- Rosenbaum M, Leibel RL (2010). *Adaptive thermogenesis in humans.* Int J Obes (la actividad espontánea cae en déficit).
- Shcherbina A et al. (2017). *Accuracy in wrist-worn, sensor-based measurements of heart rate and energy expenditure in a diverse cohort.* J Pers Med.
- Schoenfeld BJ, Aragon AA (2018). *How much protein can the body use in a single meal for muscle-building?* JISSN (distribución de proteína por comida).
- Maeo S et al. (2021). *Greater hamstrings muscle hypertrophy but similar damage protection after training at long versus short muscle lengths.* Med Sci Sports Exerc (curl sentado > tumbado).
- Maeo S et al. (2023). *Greater triceps brachii hypertrophy after overhead versus lying triceps extension training.* Eur J Sport Sci (cabeza larga en posición elongada).
- Sato S et al. (2021). *Elbow joint angles in elbow flexor unilateral resistance exercise training determine its effects on muscle strength and thickness.* Eur J Appl Physiol (mitad baja/estirada del curl).
- Pedrosa GF et al. (2022). *Partial range of motion training at long muscle length elicits favourable adaptations.* Eur J Sport Sci.
- Kassiano W et al. (2023). *Marching to the beat of the muscle: stretch-mediated hypertrophy — a review of training at long muscle lengths.* J Strength Cond Res.
- Tyler TF, Thomas GC, Nicholas SJ, McHugh MP (2010). *Addition of isolated wrist extensor eccentric exercise to standard treatment for chronic lateral epicondylosis: a prospective randomized trial.* J Shoulder Elbow Surg (excéntrico de extensores de muñeca).
- Cullinane FL, Boocock MG, Trevelyan FC (2014). *Is eccentric exercise an effective treatment for lateral epicondylitis? A systematic review.* Clin Rehabil.
- Coombes BK, Bisset L, Vicenzino B (2015). *Management of lateral elbow tendinopathy: one size does not fit all.* J Orthop Sports Phys Ther.
