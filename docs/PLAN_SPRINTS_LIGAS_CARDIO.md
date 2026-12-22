# Plan de acción en sprints — Ligas de resistencia + Cardio + Pérdida de grasa

> Creado: **2026-12-21** · Activación: **sábado 2026-12-26** · Mesociclo de prueba: **2026-12-28 → 2027-01-31** · Revisión de resultados: **lunes 2027-02-01**

---

## 1. Objetivo de la actualización

A partir del **26 de diciembre**, entrenar **en casa solo con ligas de resistencia + peso corporal**, con **más cardio** (carrera + cuerda/HIIT) para **bajar grasa sin dejar de progresar en músculo**. Es una prueba de **1 mesociclo (5 semanas)**; al terminar se evalúan los resultados y se decide si seguir o volver al gym.

### Decisiones ya confirmadas

| Tema | Decisión |
|---|---|
| Equipo | Kit clásico de 5 tubos (10, 20, 30, 40, 50 lb, apilables hasta 150 lb) + anclaje de puerta (alto/medio/bajo) + correas de tobillo. **Sin barra de dominadas y sin gym.** |
| Cardio | Correr/trotar (Zona 2 + intervalos) y cuerda para saltar / HIIT en casa |
| Estructura | 4 días de fuerza con ligas (Torso/Pierna) + 2 días de cardio + 1 de descanso |
| Meta | Bajar grasa (déficit moderado, proteína alta) sin perder la progresión muscular |
| Semana actual | **Lun 21 – Vie 25 no se tocan** (siguen con el plan PPL del gym) |

### Semana tipo desde el 28 de diciembre (`upper_lower`)

| Lun | Mar | Mié | Jue | Vie | Sáb | Dom |
|---|---|---|---|---|---|---|
| Torso A (ligas) | **Velocidad**: sprints por etapas + 4-6 intervalos + core | Torso Bombeo + *finisher* de cuerda (4 rondas al empezar) | **Zona 2**: trote continuo (empieza en 15-20 min y crece según lo que registres) + core | Pierna A (ligas) | Descanso | Pierna Bombeo (ligas) |

Lo que dicen los estudios: el cardio no frena la hipertrofia ni la fuerza máxima; solo baja la fuerza explosiva, y sobre todo cuando va en la misma sesión (con 3 h o más de separación, no) (Schumann 2022). A nivel de fibra hay un efecto negativo pequeño, mayor con carrera que con bici (Lundberg 2022). Por eso el cardio va en días propios, el HIIT lejos de pierna y la víspera de pierna toca Zona 2 suave. Ese reparto es criterio práctico apoyado en esos datos: ningún estudio lo probó tal cual.

### Arranque de fin de semana (transición)

| Sáb 26-dic | Dom 27-dic | Lun 28-dic |
|---|---|---|
| Pierna con ligas (inicio) | Cardio Zona 2 + core | S1 del mesociclo nuevo: Torso A |

---

## 2. Estado actual (al 2026-12-21, noche)

> [!NOTE]
> **Sprints 1-3 terminados y verificados.** Las 6 suites del motor, las 4 pruebas de la app y las dos compilaciones pasan. El gym quedó intacto: **0 de 1,000** combinaciones cambian y tu plan real sale idéntico. El cambio del 26-dic ya está en `config_usuario.json`. Detalle hora por hora en [actualizaciones_2026-12-21.md](../actualizaciones_2026-12-21.md).

| Pieza | Estado |
|---|---|
| Motor (`ejercicios_db`, `enfoques`, `generador`, `entrenador`, `nutricion`, `config_usuario`, `planificar`, `exportar_local`) | Verificado y corregido: 4 regresiones encontradas en la revisión |
| Servidor (`actualizar_plan.php` con `solo_dias`, `guardar_entreno.php` robusto) | Hecho; se publica con el despliegue |
| App GymTracker (tubos, HIIT, core con liga, músculos) | Hecho, con 18 pruebas nuevas |
| Dashboard (aviso, posponer o cancelar, cardio e "Incluir ligas") | Hecho |
| Subida de Sáb 26 y Dom 27, y config a la nube | Hecho y verificado. Pendiente solo lo que pasa sin intervención: el cambio se activa solo el 26 y la nube arma la S1 y el menú del 28 tras el domingo 27 a las 22:00 |

---

## 3. Sprints

### 🟦 Sprint 1 — Verificar y estabilizar el motor (Lun 21 – Mar 22)

**Meta:** que lo ya editado pase todas las pruebas sin cambiar el plan de un usuario de gym normal.

- [x] Correr `test_motor.py`, `test_plan_qa.py`, `test_barrido.py`, `test_funcional.py` y `test_menu.py`, y corregir lo que falle.
- [x] Revisar las regresiones posibles que ya se detectaron:
  - [x] **Plan de gym intacto**: con `equipo_excluido = []`, los planes por defecto (y `demo.generado.ts`) deben salir **idénticos** a HEAD `1353bc2`. Comparar el diff de `exportar_demo.py`.
  - [x] El cambio en `entrenador.py` (techo < 15 kg) también afecta a las **mancuernas chicas**. Revisar las pruebas de laterales de 2-5 kg.
  - [x] `test_barrido.py`: un salto de carga > +30 % sobre 20 kg nunca debe ocurrir en ejercicios con liga.
  - [x] Core y antebrazo ahora pasan `ej.peso_base` en lugar de `None`. Confirmar que los de gym siguen sin peso.
  - [x] GEN-04 (sin barra, mancuerna, polea ni máquina): ahora debe salir un plan completo de ligas y peso corporal, sin dominadas ni paralelas.
- [x] Regenerar los snapshots: `exportar_catalogo.py` y `exportar_demo.py`.
- [x] Pruebas nuevas en `test_motor.py`:
  - [x] Matemática de tubos: 10..150 lb ↔ 4.5..67.5 kg, `texto_tubos(27.0) == "50 + 10 lb (60 lb)"`, `paso_carga` = siguiente combinación.
  - [x] Modo casa: 0 ejercicios de barra, mancuerna, polea o máquina, y los 6 patrones 2x/semana.
  - [x] Cardio polarizado: martes HIIT, jueves Zona 2 y nunca HIIT la víspera de pierna.
  - [x] `cardio_recomposicion`: macros y kcal por tipo de día (la semana suma 7 × la meta).
- [x] Iniciar **`actualizaciones_2026-12-21.md`** en la raíz del repo (bitácora con fecha de cada cambio, igual que la del 14-dic).

**Listo cuando:** todas las suites salen en verde y el diff de `demo.generado.ts` no tiene cambios en el plan de gym.

---

### 🟩 Sprint 2 — Transición programada y semana partida (Mar 22 – Mié 23)

**Meta:** que el cambio entre solo el 26-dic sin tocar Lun 21 – Vie 25.

- [x] Definir en `config_usuario.json` el `cambios_programados` del 26-dic:
  ```json
  {"id": "ligas-cardio-2026-12", "nombre": "Ligas + Cardio (bajar grasa)",
   "desde": "2026-12-26", "hasta": null, "aplicado": false,
   "config": {"enfoque": "cardio_recomposicion", "split": "upper_lower",
              "equipo_excluido": ["barra", "mancuerna", "polea", "maquina"],
              "incluir_ligas": true, "sin_estacion_gym": true,
              "cardio_modo": "carrera_cuerda", "ligas_lb": [10, 20, 30, 40, 50],
              "mes_inicio": "2026-12-28", "asistidas": [], "prioridades": [],
              "duracion_min": 90}}
  ```
- [x] **Corregir un riesgo en `fusionar_cambio_media_semana`**: ahora regenera Lun–Vie con el historial actual, así que sus pesos pueden cambiar (el lunes 21 ya está entrenado). Además, si el cambio ya se aplicó en disco, Lun–Vie se regenerarían con la config **nueva**.
  → **Solución:** bajar de la API las filas ya subidas de Lun–Vie (`get_rutina_hoy.php` por día, como en `respaldo_semanal.plan_de_la_semana_subido`) y conservarlas **tal cual**. Solo se generan Sáb 26 y Dom 27.
- [x] `api/actualizar_plan.php` **sí** reemplaza la semana completa (borra e inserta por `semana_inicio`). Al recrear Lun–Vie cambian sus id: las series ya registradas pierden su enlace al plan (la llave es `ON DELETE SET NULL`) y un teléfono con la rutina vieja abierta no podría guardar. → Opción nueva `solo_dias: [6, 7]` para reemplazar solo Sáb y Dom, y `guardar_entreno.php` guarda sin enlace un `plan_id` que ya no existe en vez de fallar.
- [x] Revisar `config_nube.mezclar()`: `cambios_programados` es una lista, y si la nube marca `aplicado` mientras la laptop edita otra cosa, la mezcla campo por campo podría pisarlo. Probar ese caso.
- [x] Pruebas: `config_para_fecha` (25-dic → PPL, 26-dic → ligas), `aplicar_cambios_vencidos` idempotente, semana partida (Lun–Vie byte a byte iguales, Sáb = Pierna con ligas, Dom = Zona 2).
- [x] `DRY_RUN=1 SEMANA_SIGUIENTE=2026-12-21` y `DRY_RUN=1 SEMANA_SIGUIENTE=2026-12-28` para revisar los dos planes a mano.

**Listo cuando:** el dry-run de la semana 21-dic muestra Lun–Vie sin cambios y Sáb/Dom con ligas y cardio, y el de la semana 28-dic muestra la S1 completa de ligas.

---

### 🟨 Sprint 3 — App GymTracker y Dashboard (Mié 23 – Jue 24)

**Meta:** que en el teléfono se vea qué tubos poner y que cardio y core con liga se registren bien.

**GymTracker (`app/src/app/`)**
- [x] `entreno-data.ts`:
  - [x] `tubosDe(pesoKg, ligasLb)`: busca la combinación de tubos más cercana (misma regla que `texto_tubos` en Python).
  - [x] `pasoCarga` para liga = siguiente combinación (4.5 kg = 10 lb) y redondeo en autorregulación.
  - [x] `musculosDe()`: claves que hoy no se reconocen. Por ejemplo, "Press de **Pecho** con Liga" no casa con `'press pecho'`, y tampoco se reconocen *Spanish Squat*, *Flexiones*, *Pull-Through*, *Leñador* y *Dead Bug*.
  - [x] `medidaDe()`: nota distinta para **HIIT/intervalos** (hoy siempre dice "Zona 2 · ritmo conversacional") y minutos por defecto según el rango del plan (20-25 / 12-15 / 35-45).
  - [x] Core con liga (Pallof, crunch arrodillado, leñador) con campo de peso.
- [x] `app.component.html` / `.ts`: chip **🪢 Tubos: 30 + 20 lb (50 lb · 22.5 kg)** junto a `.discos`, el stepper avanza de 4.5 en 4.5 en ligas, y `unidadPeso` dice "kg (tubos)".
- [x] `styles.css`: colores por tubo (10/20/30/40/50 lb) **sin duplicar selectores** (lo revisa `test_funcional.py`).
- [x] Pruebas TS en `app/tests/` para `tubosDe`, `pasoCarga` con liga y `medidaDe` de HIIT.
- [x] `npx ng build` y `npx ng build nutri` sin errores.

**Dashboard (`python-engine/dashboard.py`)**
- [x] Aviso en Configuración: "📅 Cambio programado desde 2026-12-26: Cardio + Recomposición · Upper/Lower con ligas".
- [x] Selector de `cardio_modo` (Automático / Carrera + cuerda / Máquinas) y casilla "Incluir ligas".
- [x] Botón para **cancelar o posponer** el cambio programado.

**Listo cuando:** los builds pasan, las pruebas TS pasan y la tarjeta de un ejercicio con liga muestra los tubos correctos en la demo local.

---

### 🟧 Sprint 4 — Nutrición, despliegue y subida a la nube (Jue 24 – Vie 25)

**Meta:** dejar todo publicado **antes del sábado 26** sin tocar lo entrenado.

- [x] Nutrición: confirmar la meta nueva con tu peso de la config: déficit de **≈ −300 kcal/día** frente a la de ahora y proteína de **2.0-2.4 g/kg**. Las kcal por día se suben los días de HIIT y Zona 2 y se bajan el sábado de descanso, sin mover el promedio semanal.
- [ ] El menú de la semana 28-dic se regenera con la meta nueva (el de esta semana no cambia porque el súper ya está comprado).
- [x] Commit por bloques (motor / app / dashboard / docs) con mensajes en español.
- [x] Subir `config_usuario.json` con el cambio programado → `config_nube.alinear()`.
- [x] Subir la semana 21-dic **solo con Sáb/Dom nuevos** (Sprint 2) y verificar que el lunes 21 al viernes 25 siguen iguales: idénticos, con los mismos id (comparado contra lo que lee el teléfono).
- [x] Desplegar la app: es automático al subir a GitHub (`.github/workflows/desplegar.yml`); revisar que termine en verde.
- [ ] Revisar que GitHub Actions (`nube.py auto`) genere la S1 del 28-dic con la config nueva en la **primera corrida después del domingo 27 a las 22:00**. No es puntual: la laptop sigue de respaldo.
- [x] Cerrar la bitácora `actualizaciones_2026-12-21.md` con la verificación en vivo.

**Listo cuando:** el teléfono muestra Sáb 26 = Pierna con ligas y la nube tiene la config con `cambios_programados`.

---

### 🟥 Sprint 5 — Ejecutar el mesociclo y medir (Sáb 26-dic – Dom 31-ene)

| Semana | Fechas | Fase | Qué vigilar |
|---|---|---|---|
| Arranque | 26–27 dic | Inicio | Calibrar los tubos (serie `CALIBRAR:` en la última serie) |
| S1 | 28 dic – 3 ene | Base, RIR 2-3 | Que ningún ejercicio quede "muy fácil" (RPE ≤ 6) |
| S2 | 4 – 10 ene | Rotación del Bloque B | Peso EWMA: primera lectura de tendencia |
| S3 | 11 – 17 ene | Superar S1 (técnicas de intensidad) | Drop set real quitando un tubo |
| S4 | 18 – 24 ene | Pico | Records de tubos / reps |
| S5 | 25 – 31 ene | Descarga | Recuperación (sueño, reloj) |

**Rutina semanal de seguimiento**
- [ ] Pesarse 4+ días por semana en ayunas y medir la cintura 1 vez por semana.
- [ ] Anotar **RPE honesto** en cada serie (sin eso el motor progresa a ciegas).
- [ ] Anotar los minutos de cardio (el reloj Amazfit ayuda a confirmar el ritmo y la FC).
- [ ] Revisar el check-in de Nutri cada 2 semanas (no ajustar calorías antes).

**Métricas de éxito para el 1-feb**

| Métrica | Objetivo |
|---|---|
| Peso (tendencia EWMA) | −0.15 a −0.65 % del peso por semana (la del enfoque) |
| Cintura | Que baje (≥ 1-2 cm) |
| Fuerza | e1RM / tubos estables o subiendo en los básicos (press, remo, jalón, búlgara, RDL) |
| Cardio | ≥ 2 sesiones/sem cumplidas; mismo ritmo de Zona 2 con menos FC o más distancia |
| Adherencia | ≥ 80 % de las sesiones y la proteína en meta ≥ 5 días/sem |

---

### ⬜ Sprint 6 — Revisión y decisión (Lun 1-feb-2027)

- [ ] Reporte comparativo (peso, cintura, e1RM por patrón, volumen por músculo y minutos de cardio) contra las 5 semanas previas en el gym.
- [ ] Decidir: **(a)** seguir con otro mesociclo de ligas, **(b)** volver al gym (restaurar `config_anterior`) o **(c)** un híbrido (gym + cardio de carrera).
- [ ] Documentar la decisión en la bitácora.

---

## 4. Riesgos y cómo se cubren

| Riesgo | Mitigación |
|---|---|
| Regenerar la semana 21-dic cambia lo ya entrenado | Conservar las filas Lun–Vie bajadas de la API (Sprint 2) |
| Las ligas "aparecen" en los planes de gym normales | Solo entran con `incluir_ligas` o si se excluye el equipo del gym; hay una prueba que compara con HEAD |
| Pesos de partida absurdos en ligas | `peso_base` por ejercicio + proporción conservadora desde tu historial de gym + serie de calibración en la S1 |
| Ligas sin progresión entre 10→20 lb (+100 %) | Se cambia de tubo solo si el siguiente deja 8+ reps; mientras, se sube de reps (hasta 30) y luego se tensa más la liga. El tope de "+1 escalón" original pedía cargas imposibles (tanda DB) |
| El HIIT interfiere con la pierna | HIIT lejos de pierna, Zona 2 la víspera y el *finisher* solo en día de torso |
| El déficit se come el músculo | Proteína de 2.0-2.4 g/kg, déficit de ~300 kcal y ajuste solo cada 2 semanas según la tendencia |
| La nube y la laptop se pisan `cambios_programados` | Prueba específica de `config_nube.mezclar` (Sprint 2) |
| Restauración automática el 1-feb sin revisar resultados | **Decisión pendiente** (ver abajo) |

---

## 5. Decisiones pendientes del usuario

Respondidas el 2026-12-21:

1. **1-feb:** sin fecha de fin (`hasta: null`). Se sigue con ligas hasta decidir con los resultados en mano.
2. **Duración:** hasta el 25-ene hay horario libre, así que va la que da mejores resultados: **90 min**. Con 90 cabe todo el volumen que receta el motor (las sesiones salen de 74 a 84 min) y con más no cambia nada. Con 60 o 70 min el hombro posterior, la pantorrilla y el pecho quedan bajo su mínimo útil. Del 25-ene en adelante es la semana de descarga, que dura menos; si después hay menos tiempo, se cambia en el dashboard.
3. **Prioridades:** ninguna durante la prueba (volumen parejo).
