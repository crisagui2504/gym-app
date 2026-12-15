# Actualizaciones — 2026-12-14

Bitácora detallada en tiempo real de todas las correcciones profundas del motor y las nuevas funcionalidades implementadas en **GymTracker**, **Nutri**, **API PHP** y **Dashboard**.

---

## Plan de ejecución (2026-12-14)

### Bloque I — Correcciones de precisión al 100 % en el motor actual
1. **Sincronización única del reloj del mesociclo** (`planificar.py`, `generador.py`, `feedback.py`, `dashboard.py`): unificar ciclo de rotación, semana entrenada y ventana de encuesta (`ajustes_para`), y alinear la pestaña *Mesociclo* del dashboard con preferencias, encuesta, dolor y ritmo.
2. **Física real de peso corporal con lastre** (`entrenador.py`, `planificar.py`): modelar masa total (`peso_corporal + lastre`) en ejercicios `peso_corporal` cuando hay carga externa (`peso_kg > 0`), devolviendo el lastre exacto en Top Set, Back-off y reingreso.
3. **Saneamiento de RPE oculto y paradoja de `_rpe_informativo()`** (`entrenador.py`, `app.component.ts`, `guardar_entreno.php`): permitir RPE nulo en ejercicios sin RPE (core, carries, isométricos) y evitar que clavar el RPE 8 objetivo apague falsamente `ModeloFuerza`.
4. **Protección de `e1RM` en series extendidas (`Rest-Pause` / `Drop Set`) y transferencia entre variantes** (`entrenador.py`, `volumen.py`): solo `AMRAP` estima 1RM al fallo continuo; `Rest-Pause` y `Drop Set` usan solo tramos limpios y cuentan `1.5×` series efectivas en `volumen.py`; el desentrenamiento verifica si el patrón biomecánico siguió activo.
5. **Prioridades reales (`Bíceps`, `Tríceps` y todos los grupos) y cobertura de MEV en `Full Body` / `Upper/Lower`** (`generador.py`, `enfoques.py`, `planificar.py`): frecuencia extra para músculos prioritarios, soporte en `_rellenar_duracion` para superseries y semanas S3–S4, y huecos de aislamiento/series para evitar déficits bajo MEV.
6. **Regeneración automática del menú al aplicar ajustes calóricos** (`nutricion.py`, `dashboard.py`): que aceptar un ajuste en el check-in de Nutri o en el dashboard regenere y publique el menú semanal con las nuevas calorías.

### Bloque II — Nuevas funcionalidades de alto valor real
7. **Motor TDEE Real Híbrido + Tendencia de Peso EWMA** (`nutricion.py`, `checkin.component.ts`, `dashboard.py`): suavizado exponencial del peso resistente a picos de agua/sodio y cruce con las kcal realmente registradas en Nutri para distinguir *adherencia* vs. *adaptación metabólica*.
8. **Aprovechamiento 100 % del Reloj: HRV, Pulso en Reposo y Deporte Real** (`reloj.py`, `dashboard.py`): detección autonómica por caída de HRV bajo banda personal de 28 días, fallback a `pulso_reposo`, lectura de sesiones deportivas (`Basketball`, `Soccer`, etc.) y panel visual de recuperación del reloj en el dashboard.
9. **Optimizador de Menú: "Vaciar mi Refri" (Despensa Prioritaria) y "Comida Libre Planificada"** (`menu.py`, `config_usuario.py`, `dashboard.py`, `proteina.component.ts` / `nutricion.ts`): costo virtual `$0`/premio a ingredientes ya abiertos en casa y reserva de comidas libres ajustando el resto de la semana y la lista del súper.
10. **Sincronización en la Nube del Reacomodo Semanal (`horario_semana`)** (`infinityfree/api/`, `rutina-api.service.ts`, `app.component.ts`, `nutricion.py`, `nutricion.ts`, `recordatorio.py`): al mover días en GymTracker, Nutri ajusta automáticamente las calorías del día (pesas vs. descanso) y el recordatorio push respeta el nuevo día.
11. **"Modo Emergencia: Hoy tengo 30 / 45 min" en el Gym** (`entreno-data.ts`, `app.component.ts/.html`): recorte inteligente en vivo que protege el Bloque A, fusiona antagonistas compatibles en superserie y recorta accesorios de menor valor marginal.
12. **Modulador Real de Readiness Pre-Sesión ("Día Suave Activo") + Back-off con Curva RTS** (`entreno-data.ts`, `app.component.ts/.html`): al marcar energía baja o mal sueño, ajusta cargas (`-5 %` cargable), convierte técnicas al fallo en tradicionales y calcula los Back-off en vivo con la curva RTS según el rango de repeticiones real.
13. **Registro Estructurado de Mini-series (`Rest-Pause` / `Drop Set`) y Checks de Calentamiento** (`app.component.ts/.html`): captura de tramos extra sin inflar el `e1RM` de la serie base y marcado rápido de series de aproximación.

---

## Registro cronológico de implementación

### [2026-12-14 13:59] Inicio de auditoría de pruebas y preparación
- Creado `actualizaciones_2026-12-14.md`.
- Revisando contratos de las 8 suites de pruebas (`test_motor.py`, `test_menu.py`, `test_funcional.py`, `test_plan_qa.py`, `test_barrido.py`, `test_simulacion.py`, `salud.test.ts` y `semana-plan.test.ts`) antes de editar el motor.


### [2026-12-14 14:06] Correcciones profundas en el núcleo del motor (Items 1, 2, 3 y 4)
- **Reloj único del mesociclo entrenado** (`python-engine/planificar.py`, `python-engine/generador.py`, `python-engine/feedback.py`):
  - Añadidos `_recorrer_ciclo()` y `estado_ciclo()` en `planificar.py` para calcular desde una sola fuente `(semana, ciclo_entrenado, inicio_meso_actual, no_contaron)` respetando `inicio_tras_pausa`.
  - `generador.ciclo_mesociclo()` y `generador.obtener_plan()` reciben `historial` e `inicio` para rotar ejercicios cada 5 semanas **realmente entrenadas** y no por calendario crudo.
  - `feedback.ajustes_para()` usa `inicio_meso_actual` de `estado_ciclo()` cuando hay historial, evitando que faltar una semana borre las series acumuladas justo antes de la semana pico (`S4`).
- **Física real de peso corporal con lastre (`cuerpo + lastre`)** (`python-engine/entrenador.py`, `python-engine/planificar.py`):
  - En ejercicios `peso_corporal` no asistidos con `peso_kg > 0` (`_es_lastre`), `ModeloFuerza` modela la masa total del sistema (`peso_corporal + lastre`) para `e1RM` y devuelve el lastre externo exacto (`carga_para - peso_corporal`), prescribiendo peso corporal libre (`None`) cuando la carga objetivo para series de altas repeticiones (Back-off) cae a nivel del peso corporal.
  - En `reingreso` (`-10 %` / `-5 %`) y `Back-off`, el descuento ahora se calcula sobre la masa total del sistema y no solo sobre el disco colgado.
- **Saneamiento de RPE oculto y paradoja de `_rpe_informativo()`** (`python-engine/entrenador.py`, `python-engine/planificar.py`):
  - Añadido `ejercicios_sin_rpe()` para excluir `CORE`, `CARDIO` y `ANTEBRAZO_SIN_REPS` (donde la app oculta el RPE y persiste `8` por restricción `NOT NULL` de MySQL) tanto de `_rpe_informativo()` como de `fatiga_global()`, y excluir ejercicios medidos en metros/segundos/rondas del cálculo de `1RM`.
  - Ajustado `_rpe_informativo()` para distinguir entre el `8` por defecto sin tocar y un registro real con múltiples valores (`>= 3` niveles o `>= 4` series distintas de la moda) cuando el usuario clava con frecuencia el RPE 8 objetivo.
- **Series extendidas (`Rest-Pause` / `Drop Set`) y transferencia entre variantes** (`python-engine/entrenador.py`, `python-engine/volumen.py`):
  - En `ModeloFuerza._estado()`, solo `AMRAP` trata cualquier conteo de repeticiones como una sola serie continua a RPE 10; en `Rest-Pause` y `Drop Set`, si las repeticiones superan a las series rectas (`> max_reps_rectas + 2`), se detecta suma de mini-series y no se contamina el `e1RM` continuo.
  - En `volumen.series_por_grupo()`, las series finales con técnica `Rest-Pause` o `Drop Set` aportan `+0.5` series efectivas adicionales (`1.5×`).
  - Desentrenamiento inteligente: si un ejercicio lleva `> 4` semanas sin hacerse pero otro ejercicio del **mismo patrón biomecánico** sí se entrenó recientemente (rotación de mesociclo), la penalización se limita a oxidación técnica leve (`máx. -2.5 %`) en lugar de pérdida fisiológica de hasta `-15 %`.


### [2026-12-14 14:10] Prioridades musculares reales, cobertura MEV en Full Body y auto-regeneración del menú (Items 5 y 6)
- **Prioridades musculares efectivas en todos los grupos** (`python-engine/generador.py`):
  - Ampliado `_dia_pesas()` para otorgar frecuencia adicional real en Bloque C no solo a `hombros`, sino también a `biceps`, `triceps`, `brazos`, `pecho`, `dorsales`/`espalda`, `cuadriceps`, `gluteos` e `isquios`, cuidando que no se repitan ejercicios en la semana (`_queda_aisl`) y manteniendo adyacentes las parejas `AISL_BICEPS + AISL_TRICEPS` cuando forman superserie.
  - Los patrones del músculo prioritario quedan exentos del recorte temprano por `n_ejercicios_c`.
- **Cobertura de MEV en `Full Body` y relleno de volumen en `S3–S4` / Superseries** (`python-engine/enfoques.py`, `python-engine/planificar.py`):
  - En `SPLITS["full_body"]`, añadidos `EMPUJE_HORIZONTAL` en `Full Body A` y `DOMINANTE_RODILLA` + `AISL_HOMBRO` en `Full Body C` (Bloque C) para alcanzar MEV semanal en pecho, cuádriceps y deltoide lateral cuando hay tiempo disponible, recortándose limpiamente en sesiones de 60 min.
  - En `planificar._rellenar_duracion()`, habilitado el relleno de series sobre aislamientos del Bloque C en semanas pico (`S3–S4` con `Rest-Pause`/`Drop Set`) y sobre parejas de `Superserie` (subiendo +1 ronda a ambos miembros de la pareja).
- **Alineación de `Mesociclo` en Dashboard y auto-regeneración del menú tras ajuste calórico** (`python-engine/nutricion.py`, `python-engine/exportar_local.py`, `python-engine/dashboard.py`):
  - Añadido `nutricion.regenerar_menu_activo()` e integrado en `sincronizar_checkin(..., regenerar_menu=True)` (llamado por `exportar_local.py`) y en `_aplicar_kcal()` del dashboard para republicar el menú semanal con las nuevas calorías al instante.
  - `_tabla_plan()` y `_tabla_mesociclo()` en `dashboard.py` usan `estado_ciclo()` y aplican las mismas preferencias, ajustes de encuesta, sustituciones por dolor y ritmo del reloj que el motor sube al teléfono.


### [2026-12-14 14:14] TDEE Real Híbrido + EWMA, Reloj 100 % (HRV + Pulso Reposo + Deporte) y Menú con Refri + Comida Libre (Items 7, 8 y 9)
- **Motor TDEE Real Híbrido y Tendencia EWMA** (`python-engine/nutricion.py`):
  - Añadidas `serie_peso_ewma()` y `tendencia_ewma_pct_sem()` para suavizar exponencialmente la báscula (con decaimiento por días entre pesajes), filtrando picos aislados de agua/sodio.
  - Añadidos `KCAL_PORCIONES` (espejo de las porciones y comidas de calle de Nutri) y `kcal_de_porciones()`, guardando `kcal_anotadas` y `comidas_anotadas` en `nutricion.csv`.
  - Añadido `estimar_tdee()` e integrado en `evaluar()`, `checkin()` y `resumen_semanal()`: cuando hay `>= 5` días con registro completo (`>= 1,000 kcal`), calcula el gasto energético real (`TDEE`) y distingue **adherencia** (comer `±300+ kcal` fuera de la meta) frente a **adaptación metabólica**, evitando recortar la meta de entre semana cuando el freno fue comer fuera el fin de semana.
- **Aprovechamiento al 100 % del Reloj** (`python-engine/reloj.py`, `python-engine/planificar.py`):
  - Añadidas `base_hrv()` (banda personal de 28 días con umbral por rango intercuartílico SWC, Plews et al. 2013) y `base_pulso_reposo()` (respaldo cuando el reloj reporta `pulso_reposo` sin `pulso_noche`), integradas en `dias_malos()`.
  - Añadidas `TIPOS_DEPORTE`, `deportes_reloj()` y `resumen_reloj()` para detectar partidos y sesiones cardio/deportivas reales (`Basketball`, `Soccer`, `Running`, `HIIT`, etc.) y enviarlas en el resumen push y al dashboard.
- **"Vaciar mi Refri" y "Comida Libre Planificada"** (`python-engine/config_usuario.py`, `python-engine/menu.py`):
  - Nuevas llaves de configuración `menu_refrigerador` y `menu_comidas_libres`.
  - En `menu._generar()`, los ingredientes en `menu_refrigerador` entran sin penalización de nuevo ingrediente (`NUEVO_INGREDIENTE`) y reciben un premio virtual (`PREMIO_REFRI = $14`) para agotar lo que ya está abierto en casa.
  - Las `menu_comidas_libres` reservan el tiempo indicado (`🎉 Comida libre planificada`), ajustan automáticamente las calorías y proteína de las demás comidas de ese día, evitan cocinar sobras innecesarias y no agregan ingredientes extra a la lista del súper.


### [2026-12-14 14:15] Sincronización en la Nube del Reacomodo Semanal (`horario_semana`) y Recordatorios Inteligentes (Item 10 — Backend & Motor)
- **Nuevos endpoints PHP auto-migrables y esquema** (`infinityfree/api/horario_tabla.php`, `get_horario.php`, `guardar_horario.php`, `infinityfree/schema.sql`, `servidor/armar_deploy_nutri.sh`):
  - Tabla `horario_semana` (`semana_inicio` PK, `orden` JSON `[s1..s7]` permutación validada de `1..7`) que se crea automáticamente y se borra limpia al restaurar el orden original `[1..7]`.
  - Incluidos los 3 archivos en `servidor/armar_deploy_nutri.sh` para mantener paridad de endpoints entre GymTracker y Nutri.
- **Espejo entre dominios y recordatorio diario consciente del cambio** (`python-engine/exportar_local.py`, `python-engine/nutricion.py`, `python-engine/recordatorio.py`):
  - `exportar_local.sincronizar_horario()` descarga el horario activo de GymTracker, lo guarda localmente (`horario_semana.json`) y, cuando Nutri vive en otra base MySQL, lo espeja automáticamente.
  - `nutricion.kcal_por_dia(cfg, orden)` permite permutar el reparto calórico diario según el nuevo orden de la semana.
  - `recordatorio.fecha_sesion_de_hoy()` consulta `get_horario.php` antes de pedir la rutina del día, eliminando el límite histórico donde mover el descanso en el teléfono seguía disparando avisos push del plan original.

### [2026-12-14 15:36] Retomado: revisión de los puntos 1 a 10 antes de seguir
Corrí las suites sobre lo que ya estaba escrito y revisé el código línea por línea. Fallaban 4 comprobaciones. Lo que se corrigió:

- **El relleno dejaba corta la pantorrilla** (`planificar.py`, punto 5): el tiempo que sobra se iba a tus prioridades aunque otro músculo siguiera bajo su mínimo. Ahora va primero lo que está bajo su MEV y después tus prioridades. Comparando 72 combinaciones antes y después de todo el punto 5, las series que faltan para llegar al mínimo bajan 25 %, y en PPL de 80 min ningún músculo queda peor.
- **Días "completos" mal contados** (`nutricion.py`, punto 7): "huevo en el desayuno" más "Lo comí el desayuno" contaban como dos comidas; hoy contaba aunque fuera a la mitad; y un día con una sola comida de 1,000 kcal parecía completo. Ahora un día cuenta si ya terminó y tiene 3 o más comidas. Sin esto, el motor podía creer que comes de menos.
- **Aceptar un ajuste de calorías cambiaba la mitad del menú** (`menu.py`, `nutricion.py`, punto 6): de 28 comidas solo 15 quedaban iguales, con el súper ya comprado. Ahora conserva tus recetas y cambia las porciones: quedan iguales 24 o más de 28.
- **Horario hacia Nutri** (`exportar_local.py`, punto 10): en domingo copiaba solo la semana siguiente; ahora copia la que está en curso y también la que empieza. Se quitó un JSON local que nadie leía y el parámetro `orden` de `kcal_por_dia`: la permutación la hace Nutri sobre el menú.
- **Dashboard y Nutri podían decir cosas distintas** (`dashboard.py`): la tarjeta de calorías no usaba lo anotado en Nutri. Ya usa el mismo cálculo, y entiende el estado "adherencia" (antes habría mostrado un botón de "+0 kcal").
- **Comida libre con dieta DASH** (`menu.py`, punto 9): ahora avisa que el sodio de esa comida no entra en la cuenta.
- **Pruebas** (`test_barrido.py`, `test_motor.py`): se adaptaron dos pruebas que medían otra cosa (el sustituto del modelo no aceptaba el peso corporal, y la prueba de la encuesta medía también el relleno).

### [2026-12-14 15:36] Dashboard: reloj, gasto real, refri y comidas libres (puntos 7, 8 y 9)
- **Pestaña Fatiga:** tarjeta "Recuperación según tu reloj" con sueño, pulso, HRV y pasos contra tu propia base, las noches malas que cuentan para la descarga y tu deporte. Avisa si la última importación ya es vieja.
- **Pestaña Peso corporal:** tu gasto real, lo que anotas contra tu meta y el peso sin el ruido del agua.
- **Pestaña Menú:** "Vaciar mi refri" (el menú usa eso primero) y "Comidas libres" (una por día). Cada receta dice qué usa de tu refri.

### [2026-12-14 16:04] Pruebas de los puntos 1 a 10 (motor)
- `test_motor.py`, secciones 63 a 67: un solo reloj del ciclo, lastre, RPE que no informa, Rest-Pause sin inflar el 1RM, prioridades, MEV en Full Body, gasto real, adherencia, HRV, deporte, recordatorio y copia del horario a Nutri. Una de ellas compara las calorías por porción del motor con las de la app, para que nunca se separen.
- `test_menu.py`: refri, comidas libres y menú rehecho a media semana.

### [2026-12-14 16:04] Lógica de la app para los puntos 10 a 13
- `app/src/app/sesion-hoy.ts` (nuevo): sesión de 30 o 45 min, día suave, tramos extra y ejercicios con lastre. `horario.ts` (nuevo): días movidos y qué toca comer ese día.
- **30 / 45 min:** misma cuenta de minutos que el motor. Primero quita el cardio; luego junta músculos contrarios en superserie; luego quita el accesorio que menos aporta por minuto (vale menos si ese músculo ya trabaja en otro ejercicio de hoy). El Top Set y lo que ya empezaste no se tocan.
- **Día suave:** ~5 % menos de peso, en saltos que se puedan cargar. En mancuernas ligeras el salto más chico ya sería 20 %, así que el peso se queda y solo se dejan más reps en reserva.
- **Back-off:** usa la curva de fuerza del motor con el Top Set que de verdad hiciste, en vez de un 80 % fijo. En dominadas y fondos no se recalcula, porque ahí el peso anotado es solo el lastre.
- Pruebas en `app/tests/sesion-hoy.test.ts`, con una semana real del motor y 7 casos calculados por `entrenador.py`.

### [2026-12-14 16:17] Pantallas de los puntos 10 a 13, probadas en el navegador a 375 px
- **GymTracker** (`app.component.ts/.html`, `styles.css`):
  - **"¿Cuánto tiempo tienes?"** Completo, 45 o 30 min, junto a "¿Cómo te sientes hoy?". Dice qué quitó, qué va en superserie y cuántos minutos quedan. Se puede cambiar o deshacer en cualquier momento, y lo que ya marcaste se respeta.
  - **En superserie**, la primera pasa directo a la segunda sin cronómetro; se descansa al terminar las dos.
  - **Día suave:** baja los pesos y quita el fallo de verdad (antes solo era un aviso). Al volver a "Bien" regresa todo a como estaba.
  - **Back-off en vivo:** al marcar el Top Set, los back-off se calculan con las reps y el RPE que hiciste.
  - **Tramos extra** en la última serie de Rest-Pause o Drop Set. Se guardan en la nota de esa serie ("Tramos: 15+7+2") y no inflan tu 1RM; `get_notas.php` no los confunde con tus notas.
  - **Aproximación:** se marca cada serie con un toque. Además, ahora la rampa es la del Top Set del día (antes podía salir la de una polea, por ser el número más alto).
- **Mi semana:** al mover un día se guarda en el servidor. Sin internet queda pendiente y se manda después.
- **Nutri:**
  - si moviste la semana, la meta de hoy es la de lo que de verdad te toca y lo explica ("hoy toca descanso, por eso tu meta baja 330 kcal");
  - check-in con "Tu gasto real" y el estado "Primero cumple tu meta actual";
  - en el menú, "De tu refri" y la comida libre; lo del refri ya viene palomeado en la lista del súper;
  - si el motor rehace el menú, tus cambios de receta se conservan.
- **Punto 3, RPE vacío:** se resolvió en el motor, que ignora el RPE de los ejercicios donde la app no lo pregunta. No se cambió la tabla de producción (`rpe` sigue siendo obligatorio) porque el resultado es el mismo sin ese riesgo.
- **Tu plan, antes y después** (cálculo local, sin subir nada): entra un pullover en polea por tu prioridad de dorsales y salen dos elevaciones laterales que se repetían en la semana. Lo demás queda igual. La semana en curso no se toca: se aplica en la próxima que se genere.

### [2026-12-14 16:22] Verificación antes de subir
- Las 6 suites de Python pasan: `test_motor` (67 secciones), `test_menu`, `test_funcional`, `test_plan_qa` (35/35), `test_barrido` (19,200 semanas) y `test_simulacion` (9 atletas).
- Pasan las 3 pruebas de la app, compilan las dos apps y no hay errores de sintaxis en PHP.
- Probado en el navegador en modo demo, incluido cerrar la app a medio entreno con el día suave activado: recupera las series, los pesos y los tramos.
- Documentación al día: README, documentación técnica, guías, PDF de los motores e historial con evidencia (tanda CX). Las tres citas nuevas se comprobaron.
- **Sin probar con datos reales:** el reloj (aún no se importa nada) y el gasto real (aún no hay comidas anotadas en Nutri). Se probaron con datos sintéticos.

### [2026-12-14 16:28] Subido a git (`69d510f`) y despliegue con reintentos
- Las pruebas pasaron en GitHub y Nutri se publicó. La subida de GymTracker la cortó InfinityFree, como otras tres veces hoy.
- Primer intento de arreglo: repetir la subida hasta 3 veces. No bastó: las tres se cortaron.
- **Causa:** la acción que subía los archivos no aguanta los cortes del servidor. Dejaba el archivo más grande (`main-….js`, 395 KB) en 0 bytes. La app en vivo no se rompió, porque `index.html` no llegó a cambiar.
- **Arreglo** (`servidor/subir_ftp.sh`, nuevo): sube archivo por archivo con `curl`, comprueba que cada uno llegó completo y lo reintenta si no; `index.html` va al final. Si algo se corta, la app sigue completa en la versión anterior. También valida el certificado del servidor, cosa que la acción no hacía por defecto. La primera versión usaba `lftp` y falló en GitHub al instante; con `curl` se pudo ensayar aquí contra un servidor FTP de mentira que corta la conexión igual que InfinityFree.

### [2026-12-14 17:10] Publicado y verificado en vivo
- El despliegue terminó bien en las dos apps. En el registro se ve al servidor cortar 4 archivos y a la subida recuperarse sola.
- Comprobado en vivo a 375 px: GymTracker con "¿Cuánto tiempo tienes?" y la barra de abajo en su lugar; Nutri abre con la versión nueva.
- Los puntos nuevos de la API responden en los dos sitios, y la nube ya corrió con el motor nuevo (16:48, "auto: OK").

---

## Estado final del plan

| # | Punto | Estado |
|---|---|---|
| 1 | Reloj único del mesociclo | ✅ |
| 2 | Lastre = cuerpo + disco | ✅ |
| 3 | RPE que no informa | ✅ Resuelto en el motor, sin cambiar la tabla |
| 4 | Rest-Pause, Drop Set y variantes | ✅ |
| 5 | Prioridades reales y mínimos en Full Body | ✅ |
| 6 | Menú al aceptar un ajuste | ✅ Además conserva tus recetas |
| 7 | Gasto real y peso suavizado | ✅ Falta verlo con datos reales |
| 8 | HRV, pulso en reposo y deporte | ✅ Falta verlo con datos reales |
| 9 | Vaciar el refri y comidas libres | ✅ |
| 10 | Días movidos en la nube | ✅ |
| 11 | Sesión de 30 / 45 min | ✅ |
| 12 | Día suave y back-off en vivo | ✅ |
| 13 | Tramos extra y aproximación | ✅ |

**Para que el motor lo aproveche:** anotar tus series y tus comidas completas, e importar el reloj cada 1–2 semanas.

### [2026-12-14 18:18] El motor aprende cuántas series te funcionan, y mesociclo reiniciado
- **Mesociclo reiniciado** (pedido hoy): la S1 empieza el lunes 14 de diciembre. Queda en tu config (`mes_inicio`), que también lee la nube; desde ahora se puede repetir con el botón **🔄 Reiniciar mesociclo** (dashboard → Plan semana). El plan de la semana se volvió a subir: tu sesión de hoy quedó idéntica, el menú no cambió y no había series guardadas. Como llevabas 19 días sin entrenar, esta semana va con 10 % menos de carga y la siguiente con 5 % menos.
- **`aprendizaje.py`** (nuevo): al cerrar cada ciclo mira tu encuesta de cada músculo. Si te recuperas de sobra, +2 series; si no te recuperas, −2 (hasta ±4). La fuerza, comparada con tus demás músculos, deshace una subida que no te sirvió. Lo ves en el dashboard, pestaña Volumen.
- **Lo que se probó primero y no funcionó:** decidir por la fuerza de cada músculo. En el simulador acertaba como un volado, porque la fatiga del ciclo tapa el efecto de 2 series. Se rediseñó y se volvió a medir: a quien necesita poco le quita series, a quien necesita mucho le suma, y la fuerza mejora un poco en los tres.
- **Necesita:** un ciclo completo (5 semanas) y contestar la encuesta al menos 3 semanas de ese ciclo. Con tu historial actual todavía no hay ninguno: empezará a ajustar hacia el 18 de enero.
- **Otros:** `get_feedback.php` da hasta 730 días; `test_plan_qa` ya no lee tu configuración real; rehacer el plan a media semana no te cambia el menú.

### [2026-12-14 19:00] GymTracker más corta y más clara en el teléfono
Medido a 375 px con un día de 8 ejercicios: la página medía **9,047 px (11 pantallas)** y el primer ejercicio empezaba debajo de la primera pantalla.
- **Un ejercicio a la vez:** solo está abierto el que toca (y su pareja si es superserie). Lo hecho queda en una línea ("✓ 3 series · 37.5 kg") y lo que viene también ("3 × 8-12 reps · 35 kg total"). Al terminar uno se cierra solo y la pantalla baja al siguiente. Cualquiera se abre con un toque.
- **"¿Cómo te sientes hoy?" se cierra** al contestarlo, o con **Saltar**, y queda en una línea ("😃 Bien · dormiste bien · sin dolor · Cambiar").
- **Sin el número grande repetido:** la serie actual es la grande, en el degradado, y se edita ahí mismo. Peso y reps van uno arriba del otro, para que el número quepa entero (en una primera versión "37.5" se cortaba).
- **Sin el mapa de músculos chico** de cada tarjeta, que casi no se veía; quedan las etiquetas. El mapa grande sigue en los días de descanso.
- **Resultado:** la página baja a 2,413 px con todo abierto y a 1,941 px tras contestar. El primer ejercicio empieza en 494 px, dentro de la primera pantalla. Revisado en tema oscuro y claro, y con la superserie del plan.
- Solo cambia la presentación: no se tocó el motor, tus datos ni lo que se guarda.

### [2026-12-14 20:59] Una máquina de tríceps que el motor iba a leer mal
Al revisar el entreno de hoy, unas series quedaron como **Fondos en Banco** (peso corporal), pero eran fondos sentado en una máquina de tríceps. El motor habría tomado ese peso como lastre más el cuerpo.
- Nuevo ejercicio **Press Triceps en Maquina** en el catálogo (motor y app); sale en "Máquina ocupada" con los demás de tríceps.
- En los ejercicios de peso corporal, el campo ahora dice **"Lastre (kg)"** y, al cambiar a uno de ellos, las series que faltan empiezan en 0.
- Las series de hoy se renombraron reenviando el día como lo hace la app al tocar "Actualizar". Comparado antes y después: mismas series, misma nota, solo cambia el nombre.
- Pruebas: las 6 suites del motor, las de la app y las dos compilaciones pasan. Revisado en la app de prueba a 375 px.
