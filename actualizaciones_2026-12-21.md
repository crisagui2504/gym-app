# Actualizaciones del 2026-12-21 — Ligas de resistencia + cardio para bajar grasa

Bitácora de la tanda que sigue el plan [docs/PLAN_SPRINTS_LIGAS_CARDIO.md](docs/PLAN_SPRINTS_LIGAS_CARDIO.md). Cada entrada lleva la hora en que se hizo.

### [2026-12-21 17:26] Revisión del plan antes de seguir
Se comprobó cada dato del plan contra el código, la configuración y los estudios citados.

**Correcto:** fechas (sáb 26-dic, lun 28-dic, 5 semanas hasta el dom 31-ene, revisión el lun 1-feb), peso corporal y duración de la config, PPL actual, semana tipo Torso/Pierna (Lun/Mié torso, Vie/Dom pierna, Mar HIIT, Jue Zona 2, Sáb descanso), metas de nutrición (déficit de ~300 kcal y proteína de 2.0-2.4 g/kg), MET de cardio 4.0 → 7.0, tubos de 10-50 lb (hasta 150 lb = 67.5 kg), etiquetas S1-S5 y los 8 archivos editados sin probar.

**Se corrigió en el plan:**
1. **Citas.** Schumann 2022 encontró que el cardio no frena la hipertrofia ni la fuerza máxima; solo baja la fuerza explosiva, sobre todo si van en la misma sesión (con 3 h o más de separación, no). Lundberg 2022 vio un efecto negativo pequeño en las fibras, mayor con carrera que con bici. Ninguno probó "HIIT lejos de pierna y Zona 2 la víspera": eso es criterio práctico apoyado en esos datos, no un resultado de los estudios.
2. **La bitácora** va en la raíz del repo, como la del 14-dic, no en docs/.
3. **Subir la semana del 21-dic** con `actualizar_plan.php` borra y vuelve a crear la semana entera. Las filas de Lun-Vie cambian de id: las series ya registradas pierden su enlace al plan, y un teléfono con la rutina vieja abierta no podría guardar. Se resuelve subiendo solo Sáb y Dom.
4. **"Buenos días con liga"** no está en el catálogo nuevo: se quitó de la lista del Sprint 3.
5. **El despliegue** de la app es automático al subir a GitHub; no hay procedimiento manual.
6. **GitHub Actions no es puntual:** la S1 del 28-dic se genera en la primera corrida después del domingo 22:00, no a las 22:00 exactas. La laptop sigue de respaldo.

**Decisiones del usuario:**
- 1-feb: **sin fecha de fin** (`hasta: null`). Se decide con los resultados en mano. Así tampoco aplica el regreso automático, que habría devuelto la fecha de inicio del ciclo viejo.
- Duración: hasta el 25-ene hay horario libre; se elige la que dé mejores resultados de recomposición.
- **Sin músculos prioritarios** durante la prueba.

**Estado de la semana del 21-dic en el servidor:** PPL S2 (Sáb 26 = Legs B, Dom 27 = Pull B). Aún no hay series registradas esta semana.

### [2026-12-21 18:10] Sprint 1 — El motor verificado y el gym intacto
- Las 6 suites corrieron sobre lo ya editado. Fallaron 4 cosas, todas corregidas:
  - el catálogo y la demo de la app estaban sin regenerar;
  - la prueba de antebrazo exigía que las ligas salieran en el gym;
  - la simulación de principiante empeoró por el tope de "+1 escalón": ahora aplica **solo a ligas**.
- **Regresión encontrada y corregida:** los planes de gym cambiaban. Los ejercicios nuevos de casa que no son con liga (pantorrilla a 1 pierna, dead bug, carrera, cuerda) entraban a la rotación del gym, y en gyms sin máquinas las ligas se colaban y el cardio pasaba a correr. Se creó `SOLO_CASA` y una sola regla de cardio de carrera (`cardio_de_carrera`) para el generador y nutrición. Resultado: **0 de 1,000** combinaciones de gym cambian y tu plan real sale idéntico en las próximas 3 semanas.
- **Revisado el plan de casa con tu historial real:**
  - fuera la "elevación frontal con liga", mal clasificada como deltoides lateral;
  - en casa los fondos en banco ya no piden 25 kg de lastre;
  - duración elegida: **90 min**. Con 90 cabe todo el volumen que receta el motor (sesiones de 74 a 84 min); con 60 o 70, hombro posterior, pantorrilla y pecho quedan bajo su mínimo útil.
- Pruebas nuevas: sección 69 de `test_motor.py` (tubos, modo casa, cardio polarizado, sin lastre, el gym sin ligas y las metas de proteína y kcal del enfoque nuevo).

### [2026-12-21 18:10] Sprint 2 — Transición programada y semana partida
- En tu config quedó el cambio del **26-dic**, sin fecha de fin: Cardio + Recomposición, Upper/Lower con ligas, carrera y cuerda, **90 min**, sin prioridades y S1 el 28-dic. Antes del 26 no hace nada.
- **Problema encontrado y corregido:** `planificar.main()` guardaba el cambio en tu config en cuanto planeaba la semana del 28. Un "Recalcular" el miércoles lo habría activado días antes, con la meta de nutrición nueva incluida. Ahora cada semana se planea con su config solo en memoria (`vista`), y el cambio se guarda el día que entra.
- Si la marca de "aplicado" se pierde al mezclar laptop y nube, ya no pisa el respaldo. Volver a la config anterior empieza una S1 nueva.
- Semana partida: `tramo_cambio_media_semana` genera solo Sáb (Pierna con ligas) y Dom (Zona 2 + core). `actualizar_plan.php` acepta `solo_dias`. `guardar_entreno.php` ya no falla con un `plan_id` viejo.
- Pruebas en seco: la semana del 21 sube solo los días 6 y 7 (14 filas), y la del 28 sale completa con ligas (52 filas). Tu config no se modificó en ninguna de las dos.
- Pruebas nuevas: sección 70 (fechas del cambio, una sola activación, respaldo a salvo, mezcla laptop-nube y Lun-Vie exactos a lo subido).

### [2026-12-21 18:10] Sprint 3 — App y dashboard
- App: chip **🪢 Tubos** con la misma regla que el motor, + de tubo en tubo, "Peso (kg · tubos)", nota propia para HIIT y cuerda, peso en el core con liga y músculos para los 7 ejercicios con liga que salían sin ninguno. Nuevo `app/tests/ligas.test.ts` (18 pruebas), también en CI. Revisado a 375 px: 22.5 kg + un tubo = 50 + 10 lb (27 kg).
- Dashboard: aviso del cambio programado con "Posponer 1 semana" y "Cancelar cambio" (probados sobre una copia de tu config), más los controles de cardio e "Incluir ligas".

### [2026-12-21 18:42] Sprint 4 — Publicado y verificado en vivo
- Después de la limpieza de datos personales, pasan las **6 suites** del motor, las **4 pruebas de la app** (incluida `ligas.test.ts`), las dos compilaciones y `php -l`. `test_funcional` tuvo que mandar los dos campos nuevos del dashboard.
- Se quitaron de lo publicado el peso, las kcal y las fechas personales; el repo es público. Las pruebas usan 80 kg sintéticos.
- 5 commits por bloques (motor, servidor, app, dashboard y docs), una sola subida: **despliegue #54 en verde**.
- Antes de subir se comprobó que el servidor ya tenía el PHP nuevo, con una petición de prueba que no toca datos (la rechaza con "solo_dias: dias de 1 a 7"). Así no había riesgo de borrar la semana entera.
- **Semana del 21-dic:** se subieron solo los días 6 y 7 (14 filas). Lunes a viernes quedaron **idénticos, con los mismos id**. Sáb 26 = Pierna con Ligas (Inicio); Dom 27 = Cardio Zona 2 + Core.
- **Config en la nube:** `config_nube.alinear()` → "local". La nube ya tiene el cambio del 26-dic, pendiente y sin fecha de fin.
- **App en vivo:** `main-HDPKMXIJ.js`, con el chip de tubos, la nota del HIIT y el enfoque nuevo en la demo.
- **Pendiente sin intervención:** el 26 la corrida diaria activa el cambio y sube la meta de nutrición nueva. Tras el domingo 27 a las 22:00, la nube arma la S1 del 28-dic con ligas y su menú. GitHub no es puntual; la laptop sigue de respaldo.

### [2026-12-21 18:48] Las series de julio de la máquina de tríceps
El usuario confirmó que los "Fondos en Banco" del 20-jul también fueron en la máquina de tríceps. No se reenvió el día completo, como el 14-dic: la API no devuelve las notas viejas y se habrían perdido. Nuevo `api/renombrar_ejercicio.php`, que cambia solo el nombre (un UPDATE por fecha y ejercicio) y deja peso, reps, RPE, notas y enlace al plan como estaban.

### [2026-12-21 21:18] Series de julio renombradas, y volver de una pausa con ligas
- `renombrar_ejercicio.php` en vivo (**despliegue #55 en verde**). Se renombraron las 2 series del 20-jul a **Press Triceps en Maquina**. Comparado antes y después: todo el historial idéntico salvo ese nombre, y ya no queda ningún "Fondos en Banco".
- **Error encontrado al revisar la semana del 28 en seco:** al volver de una pausa, el −10 % se redondeaba al tubo de abajo y de 20 lb pasaba a 10 lb (**−50 %**). Ahora va a la combinación más cercana y, si es la misma, la nota dice "mismos tubos". El gym no cambia. Dos pruebas nuevas en la sección 69; una de ellas atrapó que algunos back-off seguían bajando 25 %, también corregido.
- La app no tenía ese problema: en día suave deja el mismo tubo.
- Pruebas: las 6 suites del motor (en paralelo, 5 min) y las 4 de la app pasan.

### [2026-12-21 22:04] Empieza la tanda de mejoras para ligas y cardio
El usuario aprobó todo lo propuesto, en este orden:
1. **Urgente** (antes del dom 27-dic a las 22:00): el motor sube de tubo demasiado pronto; "Máquina ocupada" ofrece barra y máquinas en casa; el calentamiento pide pesos que no existen en tubos.
2. **Motor:** cardio que progresa por semana y baja en la descarga; prueba de reps con el mismo tubo en la S1 y la S4.
3. **Diseño:** cronómetro de HIIT, anclaje como etiqueta y menos cambios de anclaje, y los colores del kit.

### [2026-12-21 22:28] 1. Urgente: ligas que no piden imposibles
- **Subida de tubo:** tras 20 laterales con 10 lb el motor pedía 15-20 con 20 lb (el doble, 109 % del 1RM estimado). Simulado: rebotaba entre 10 lb fáciles y 20 lb con 0-2 reps. Venía del parche de "+1 escalón" que yo di por bueno en el Sprint 1; se quitó. Ahora `carga_liga` cambia de tubo solo si el siguiente deja reps suficientes; mientras, sube reps hasta 30 y después pide tensar más la liga. En la misma simulación: 0 pedidos imposibles. La app usa la misma regla dentro de la sesión.
- **"Máquina ocupada" en casa** ahora es "Cambiar ejercicio · opciones en casa" y solo ofrece ligas y peso corporal. En el gym ya no salen ligas.
- **Calentamiento** con tubos que existen (22.5 kg → 20, 30 y 40 lb; antes 12.5, 15 y 20 kg).
- **Extra encontrado:** un dolor repetido en casa cambiaba una liga por press de banca con barra, y un "usar siempre" del gym podía meter una polea. Los dos respetan ya el equipo.

### [2026-12-21 22:28] 2. Motor: cardio por semanas y prueba S1 contra S4
- `cardio.py`: el cardio era igual las 5 semanas. Ahora parte del nivel más conservador (trote de 15-20 min y 5 rondas) y crece con los minutos registrados: trote +10 % como mucho, intervalos y cuerda una ronda más. En la descarga baja a cerca del 60 %. El nivel de partida se cambia en el dashboard, en "¿Cuánto corres hoy?".
- `prueba_ligas.py`: en la S4 vuelve el tubo de la S1 y el dashboard (pestaña Volumen) dice si avanzaste.
- Los aislamientos se ordenan para mover menos el anclaje de la puerta.

### [2026-12-21 22:28] 3. Diseño
- **Cronómetro de cardio** a pantalla completa. Probado en la app: fases, pausa, cerrar y retomar, terminar antes, y al final anota los minutos y marca la serie. Ya no arranca un descanso de 90 s después de correr.
- **Anclaje como etiqueta** y títulos cortos; lo que se guarda sigue siendo el nombre completo.
- **Colores del kit:** "🎨 Mis colores" en la tarjeta. Se guardan en el teléfono.
- Corregido al revisarlo en pantalla: el panel de colores salía sin fondo, el acento de RÁPIDO tocaba la línea de arriba, el HIIT decía "Sesión continua" y el tubo negro no se veía en tema oscuro.

### [2026-12-21 22:49] Objetivo nuevo: velocidad punta, aguantar más y bajar de peso
- El usuario definió su objetivo. El cardio no entrenaba velocidad punta, así que el **martes pasa a ser día de velocidad**: sprints por etapas (progresivos → 85 % → 90-95 % → a tope), con descanso casi completo, y después 4-6 intervalos. Sin cuerda ese día. El jueves sigue el trote que crece.
- Las etapas avanzan por sesión hecha: saltarse semanas no lleva de golpe a un sprint a tope. En la descarga vuelven los progresivos.
- El curl nórdico queda fijo cada semana mientras haya sprints.
- Cronómetro adaptado (Sprint / Camina), calentamiento para sprints y calentamientos de casa sin barra, polea ni elíptica.
- Dashboard: "Objetivo del cardio" en Configuración y la tabla "Cuánto aguantas corriendo" en Volumen.
- El objetivo se agregó al cambio programado del 26-dic. Falta saber cuánto corre: sigue en el nivel más conservador.
- El despliegue #57 (mejoras anteriores) terminó en verde.
- [2026-12-21 23:02] Verificado: 6 suites del motor, 5 de la app y las dos compilaciones. El gym sigue intacto (0 de 1,000 combinaciones cambian). El objetivo ya está en la config de la nube.
