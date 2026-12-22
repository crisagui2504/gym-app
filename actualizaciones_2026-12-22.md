# Actualizaciones 2026-12-22

### [2026-12-22 00:27] La semana del 21 adaptada al descanso que movió el usuario
El usuario descansó el lunes y la app reacomodó lo demás (Push A mar, Pull A mié, Legs A jue, Push B vie, cardio sáb, pierna con ligas dom). Cuatro días quedaron con aviso rojo de "sin 48 h".

**Causa:** los músculos grandes sí descansaban. Chocaban accesorios: laterales en el día de espalda y en el de pierna, face pull, y abdomen viernes y sábado.

**Cambio (solo en el plan del servidor, con `solo_dias`; sin tocar código):**
- Mié: face pull de 4 a 2 series y sin laterales en máquina.
- Jue: entra el crunch del viernes y el curl nórdico del domingo; salen los laterales y el curl de isquios sentado.
- Vie: laterales de 4 a 5, face pull 2 en lugar de cubanos, sin crunch.
- Dom: curl femoral con liga en lugar del nórdico, que quedaba a 48 h de los sprints del martes.
- Mar y sáb: sin cambios.

**Verificado:** 0 avisos con el código de la app y en la app en vivo a 375 px; el choque total baja de 15 a 2. Los días no tocados conservan sus id y no había series registradas esta semana.

**Pendiente detectado (sin hacer):**
- Al mover un día, la app reordena sesiones pero no los accesorios, así que los avisos volverán a salir con otro cambio.
- La columna `notas` corta a 255 caracteres; 3 notas del motor de esta semana llegan cortadas.

### [2026-12-22 00:33] Que la app acomode también los accesorios (aprobado por el usuario)
**Qué se va a hacer:**
1. `accesorios.ts`: al mover un día, mover o recortar aislamientos que queden pegados. Básicos, cardio y superseries no se tocan.
2. API: `guardar_horario` recibe los cambios y los aplica **en la misma fila** del plan (mismo id, así las series no pierden el enlace). El original se guarda en `plan_ajuste` para que "Restaurar" lo devuelva.
3. Rojo solo si repite un músculo grande; los chicos llevan una línea gris.
4. Los sprints cuentan como carga de pierna: hoy valen cero, así que la app no avisaría de pierna el día anterior.

### [2026-12-22 00:52] Hecho: los accesorios siguen al día movido
- **Primera versión descartada:** recortaba series para quitar el aviso. Si repetir un músculo chico no perjudica (Yang 2018, Carvalho 2018), quitar volumen no se justifica. La final solo **mueve** aislamientos.
- **Resultado en el caso real:** de 4 días con aviso a 1 en gris, sin perder series.
- **Error encontrado al probar, de antes:** en la semana partida (gym hasta el viernes, casa desde el sábado) la app podía mandar una sesión de gym al domingo. Ya no, y si la pone el usuario lo avisa.
- **Otro:** el panel guardaba la semana en memoria sin caducar, y había que cerrar la app para ver un cambio del plan. Ahora se vuelve a leer a los 10 min o si cambia la semana, y reintenta si el hosting falla.
- `test_funcional` atrapó que Nutri usa el mismo `guardar_horario.php` y le faltaba el archivo nuevo: agregado a su despliegue.
- Un descuido mío: la primera vez que abrí la app de prueba apuntaba a la API real. Solo leyó; se confirmó que el horario del usuario no cambió y se corrigió la copia.
- **Pruebas:** 20+ de accesorios con 112 formas de mover un día, 18 del endpoint en una base temporal, y el recorrido completo en la app a 375 px (mover, volver a mover, Restaurar sin conexión, y con el entreno de hoy empezado).
- **En vivo** (01:09): despliegue #59 en verde y revisado a 375 px: 0 avisos, el plan y el orden del usuario sin cambios, la tabla `plan_ajuste` creada y Nutri respondiendo igual.
- El "No se pudo cargar la semana" que vi dos veces era de mi prueba: cambiar el navegador a modo celular **sin recargar** invalida la cookie del antibot de InfinityFree. Hay que recargar después de cambiar el tamaño.
