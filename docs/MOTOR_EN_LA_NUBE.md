# El motor en la nube (GitHub Actions)

Desde el **7 de diciembre de 2026** el motor ya no corre en la VM de Azure: la suscripción se quedó sin créditos hasta febrero de 2027. Lo reemplaza **GitHub Actions**, gratis y sin límite de minutos porque el repo es público. Tu laptop sigue de respaldo.

Este documento explica qué corre, cuándo, cómo se resolvió cada obstáculo, cómo operarlo y qué hacer si algo falla.

Archivos clave:

| Archivo | Para qué |
|---|---|
| [`.github/workflows/motor-nube.yml`](../.github/workflows/motor-nube.yml) | El flujo: horarios, secreto, elección de tarea y autorreactivación |
| [`python-engine/nube.py`](../python-engine/nube.py) | Corre cada tarea sin imprimir tus datos y hace la prueba de conexión |
| [`python-engine/config_nube.py`](../python-engine/config_nube.py) | Sincroniza tu `config_usuario.json` con MySQL |
| [`infinityfree/api/config_motor_tabla.php`](../infinityfree/api/config_motor_tabla.php), [`get_config_motor.php`](../infinityfree/api/get_config_motor.php), [`guardar_config_motor.php`](../infinityfree/api/guardar_config_motor.php) | Dónde vive tu config en MySQL |
| [`python-engine/respaldo_semanal.py`](../python-engine/respaldo_semanal.py) | Genera la rutina solo si falta; la usan la nube y la laptop |

---

## 1. Qué hacía la VM y qué la reemplaza

| Tarea | Antes (VM) | Ahora (GitHub Actions) | Qué hace |
|---|---|---|---|
| Rutina semanal | Domingo 22:00 | Domingo 22:00 y lunes 6:00 (segundo intento) | Genera la rutina de la semana si falta, sube la meta de nutrición y el menú, y manda los avisos "rutina lista", "tu semana de nutrición" y "lo que vio tu reloj" |
| Datos | Cada 3 h | Cada 3 h (al minuto 20) | Baja historial, encuesta, preferencias, nutrición y reloj; aplica el "Aplicar" del check-in de Nutri; pasa el peso del reloj a Nutri; alinea tu peso en la config |
| Recordatorio | Cada hora (actuaba a las 18:00) | 18:05 | Si hoy toca gym y no has guardado ninguna serie, te avisa |
| Dashboard | Siempre (gunicorn + Caddy) | **No se reemplaza** | Ábrelo en tu laptop con `GymTracker.bat` |
| Respaldo | Laptop: domingo 23:30 o al encender | Igual | Si la nube no subió la rutina, la genera la laptop |

Todos los horarios son de la Ciudad de México.

---

## 2. Cómo es una ejecución

1. GitHub prende una máquina Linux (Ubuntu) y descarga el repo.
2. Instala Python 3.12 y `python-engine/requirements.txt`, con caché: tarda segundos.
3. **Elige la tarea** según el horario que la disparó (paso "Que tarea toca"). Si la lanzaste a mano, usa la que escogiste.
4. Escribe `python-engine/.env` a partir del secreto `MOTOR_ENV`.
5. Corre `python nube.py <tarea>`, que:
   1. carga el `.env` y se conecta a la API pasando el antibot de InfinityFree;
   2. **baja tu config de MySQL** (`config_nube.sincronizar`). Si no está disponible, se detiene: no corre con los valores por defecto;
   3. corre el mismo código que corría la VM:
      - `semanal` → `respaldo_semanal.main()`;
      - `datos` → `exportar_local.main()`;
      - `recordatorio` → `recordatorio.main()`;
   4. **sube la config si cambió** (`config_nube.subir_si_cambio`);
   5. escribe en el registro "OK (N s)" o el tipo de error.
6. Los domingos, el último paso reactiva el programador (sección 3.7).
7. La máquina se borra con todo lo que tenía, incluido tu `.env`.

---

## 3. Los obstáculos y cómo se resolvieron

### 3.1 GitHub no guarda archivos entre una ejecución y otra

Cada ejecución arranca en una máquina nueva. El motor regenera casi todo lo que usa (los CSV del historial, la encuesta, el reloj y la nutrición se vuelven a bajar). La excepción es **`config_usuario.json`, que cambia sola**:

- cuando tocas **"Aplicar"** en el check-in de Nutri, `nutricion.aplicar_ajuste_kcal` guarda `kcal_ajuste` y `kcal_ajuste_fecha`;
- con cada pesaje nuevo, `nutricion.alinear_peso_config` guarda `peso_corporal`.

Si la nube arrancara siempre con la misma config, perdería esos cambios: tu ajuste de calorías se borraría y el check-in volvería a sugerir lo mismo. Por eso **la config vive también en MySQL**:

- tabla `config_motor`, una sola fila (`id = 1`) con la config en JSON;
- `GET get_config_motor.php` → `{ok, config | null, actualizado_en}`;
- `POST guardar_config_motor.php {config}` → reemplaza la config. Solo acepta un objeto JSON de hasta 60 KB.

`config_nube.py` decide qué versión manda. Guarda la **huella** (SHA-256) de lo último que se sincronizó en `python-engine/.config_sincronizada` (ignorado por git):

| Situación | Qué hace | Resultado |
|---|---|---|
| Máquina nueva (siempre en la nube) | Baja la del servidor | `servidor` |
| El servidor no tiene config (primera vez) | Sube la del disco | `local` |
| Las dos son iguales | Nada | `igual` |
| La editaste en el dashboard de la laptop después de la última sincronización (la del disco ya no coincide con la huella) | Gana la tuya y se sube | `local` |
| No la tocaste en la laptop (la del disco coincide con la huella) | Gana la del servidor, la que actualizó la nube | `servidor` |
| MySQL no responde | No toca el disco | `sin_servidor` |
| No hay config en ningún lado | Nada | `sin_config` |

En la nube, `sin_servidor` y `sin_config` detienen la ejecución: sin tu config el motor usaría valores por defecto.

La primera subida se hizo desde la laptop el 7 de diciembre, con su config (la más reciente; la VM ya no respondía).

### 3.2 El repo es público: sus registros también

Cualquiera puede abrir una ejecución de Actions y leer lo que imprimió. El motor imprime datos tuyos: pesos, horas de sueño, el costo del menú, los avisos del plan. Para que no salga nada de eso, `nube.py`:

- **manda toda la salida del motor** (stdout y stderr) a un archivo temporal de la máquina, que se borra al terminar;
- en el registro público solo escribe líneas `::notice::` o `::error::`:
  - si sale bien: `datos: OK (10 s)`;
  - si falla: **el tipo de error y dónde**, por ejemplo `ValueError en nutricion.py:212 evaluar <- ...`, **nunca el mensaje**, que podría traer un dato (`resumen_error`).

Regla para cambios futuros: **nada que corra en este flujo puede imprimir datos del usuario.** Hay una prueba que provoca un error con el texto "peso 77.1" y comprueba que el resumen no lo incluya.

### 3.3 Los secretos

El motor necesita los 7 valores de `python-engine/.env`: `API_BASE_URL`, `API_TOKEN`, `MES_INICIO`, `VAPID_PRIVADA`, `VAPID_PUBLICA`, `NUTRI_API_BASE_URL` y `NUTRI_API_TOKEN`.

- Están en **un solo secreto de GitHub, `MOTOR_ENV`**, con el contenido completo del `.env`. Lo pega el usuario; nunca pasa por nadie más.
- GitHub lo guarda cifrado, no lo muestra en los registros y no se lo pasa a las ejecuciones que vienen de una copia del repo (fork).
- El flujo lo escribe como `.env` con `tr -d '\r'`. Los `\r` que deja Windows al copiar harían que el token llegara con un carácter de más y la API lo rechazaría. El archivo queda con `chmod 600`.
- **Sin el secreto**, cualquier tarea se convierte en `prueba`, en vez de fallar y mandar correos de error.

### 3.4 El antibot de InfinityFree

InfinityFree no contesta directo a clientes automatizados: primero manda un reto en JavaScript que da una cookie `__test`. `planificar.sesion_infinityfree()` lo resuelve sin navegador: descifra el reto con AES (`pycryptodome`). Funcionaba desde Azure, pero no se sabía si InfinityFree bloquea las máquinas de GitHub.

La tarea **`prueba`** lo comprueba sin mostrar datos:

1. `get_rutina_hoy.php` **sin token** debe contestar 401 en JSON. JSON significa que el antibot dejó pasar; si responde HTML, distingue si fue el reto (`aes.js`) u otro error.
2. **Con tu token** debe contestar 200 y `ok`: el secreto es correcto.
3. `get_config_motor.php` responde y dice si tu config está en MySQL.

Resultado del 7 de diciembre, desde GitHub: las tres en verde.

### 3.5 La zona horaria

Las máquinas de GitHub están en UTC y los horarios (`cron`) se escriben en UTC. México está en **UTC−6 todo el año** (sin horario de verano desde 2022):

| Horario en el flujo (UTC) | En México | Tarea |
|---|---|---|
| `0 4 * * 1` (lunes 4:00) | Domingo 22:00 | `semanal` |
| `0 12 * * 1` (lunes 12:00) | Lunes 6:00 | `semanal` (segundo intento) |
| `20 */3 * * *` | Cada 3 h, al minuto 20 | `datos` |
| `5 0 * * *` (0:05) | 18:05 | `recordatorio` |

Además, la máquina corre con `TZ=America/Mexico_City`:
- `date.today()` da el día de México, así que el domingo a las 22:00 se genera la semana del lunes (`planificar.lunes_objetivo`);
- el recordatorio compara contra la hora de México: solo actúa si la hora es la de `recordatorio_hora` en tu config (18 por defecto).

### 3.6 La nube y la laptop no se pisan

La tarea `semanal` usa `respaldo_semanal.py`, que **primero pregunta a InfinityFree si la rutina de esa semana ya está subida** (compara el `semana_inicio` de las filas, no solo que haya filas). Solo si falta, la genera. Así:

- si la nube la sube el domingo, la laptop al prenderse ve que ya está y no hace nada;
- si la nube falla, la laptop la genera;
- el segundo intento del lunes no hace nada si la del domingo salió bien.

La laptop también se actualizó: antes traía la config de la VM por SSH, y ahora la sincroniza con MySQL con las mismas reglas de la sección 3.1 (`sincronizar_config`). Si MySQL no responde, intenta la VM y luego la config local. Después de generar, sube la config si cambió (`subir_config`).

### 3.7 GitHub apaga los programados inactivos

En un repo público, GitHub desactiva los flujos programados tras **60 días sin cambios en el repo**. Cada domingo, el último paso llama `PUT .../actions/workflows/motor-nube.yml/enable`, que lo mantiene activo. Para eso el flujo pide el permiso `actions: write`; el resto es de solo lectura (`contents: read`).

### 3.8 Otros detalles

- **Una ejecución a la vez:** `concurrency: motor-nube`. Si una sigue en marcha, la siguiente espera.
- **Tope de 20 minutos** por ejecución. Hoy tardan 20–40 s.
- **Acciones en su versión nueva** (`checkout@v5`, `setup-python@v6`, con Node 24). Las anteriores mostraban un aviso de que van a dejar de funcionar.

---

## 4. Cómo operarlo

### Ver qué pasó

GitHub → pestaña **Actions** → **Motor en la nube** → abre una ejecución. En **Annotations** ves "OK (N s)" o el tipo de error. Las ejecuciones que fallan también te llegan por correo.

### Correr una tarea a mano

**Actions → Motor en la nube → Run workflow →** en "Que correr" elige la tarea **→ Run workflow**.

| Tarea | Para qué usarla |
|---|---|
| `prueba` | Comprobar la conexión, el token y la config, sin tocar nada |
| `datos` | Aplicar ya un "Aplicar" de Nutri o procesar el reloj recién importado, sin esperar 3 h |
| `semanal` | Generar la rutina si falta. Si ya está, no hace nada |
| `recordatorio` | Solo actúa si es la hora del recordatorio (sección 3.5) |

Para **rehacer** una rutina que ya está subida, hazlo en la laptop: `python respaldo_semanal.py --forzar` en `python-engine/`. La nube nunca reescribe una rutina existente.

### Si cambias un token o una clave

Edita `python-engine/.env` en la laptop y actualiza también el secreto en GitHub: **Settings → Secrets and variables → Actions → `MOTOR_ENV` → Update**, pegando el `.env` completo.

### Si cambias la hora del recordatorio

`recordatorio_hora` vive en tu config, pero el flujo corre a las 18:05 fijas. Si la cambias, hay que cambiar también el horario `5 0 * * *` en `motor-nube.yml`.

---

## 5. Si algo falla

| Lo que ves en Annotations | Qué significa | Qué hacer |
|---|---|---|
| `Falta el secreto MOTOR_ENV` | El secreto no existe o está vacío | Créalo (sección 4) |
| `InfinityFree NO deja pasar a GitHub: su antibot no se resolvio` | InfinityFree cambió el reto o bloqueó a GitHub | Adaptar `sesion_infinityfree`. Mientras, la laptop sigue de respaldo |
| `token del secreto MOTOR_ENV: rechazado` | El token del secreto no coincide con el del servidor | Actualiza el secreto con el `.env` correcto |
| `get_config_motor.php no responde (HTTP 404)` | La API nueva aún no está desplegada | Espera a que termine "Probar y desplegar" |
| `<tarea>: RuntimeError en nube.py:... _correr` | No hay config en MySQL o el servidor no respondió | Corre `prueba`. Si dice "todavía no", súbela desde la laptop (ver abajo) |
| `<tarea>: termino con codigo 1` | El motor falló por dentro (el detalle quedó en `motor.log`, que no se publica) | Corre la misma tarea en la laptop para ver el error completo |
| `<Tipo> en archivo.py:línea ...` | Error con su ubicación (sin el mensaje) | Abre ese archivo y esa línea; repítelo en la laptop para ver el mensaje |

**Subir la config desde la laptop** (en `python-engine/`, con el `.venv`):

```bash
.venv/Scripts/python.exe -c "from dotenv import load_dotenv; load_dotenv('.env', override=True); import planificar as pl, config_nube as cn; b, t = pl.api_config(); print(cn.sincronizar(pl.sesion_infinityfree(b), b, t))"
```

Imprime `local` si la subió, `igual` si ya estaba o `servidor` si bajó la del servidor.

**Probar la conexión desde la laptop:** `python nube.py prueba` en `python-engine/`.

---

## 6. Límites conocidos

- **Sin dashboard en línea.** Se abre en la laptop con `GymTracker.bat`.
- **Retrasos de GitHub:** los programados pueden salir 5–30 min tarde, y en horas de mucha carga GitHub puede saltarse alguno. La rutina tiene el segundo intento del lunes y la laptop; el recordatorio puede llegar a las 18:20 en vez de 18:05.
- **El registro completo del motor no se ve en la nube** (privacidad). Para depurar, se corre en la laptop.
- **Cambios de config en la laptop** llegan a la nube cuando corre el respaldo semanal de la laptop (domingo o al encender), no al instante.
- **Mover el día de descanso desde la app** sigue siendo local del teléfono: el recordatorio sigue el plan original, igual que con la VM.

---

## 7. Cuando vuelva la VM (febrero de 2027)

Hay dos caminos:

1. **Quedarse en GitHub** (gratis): no hay que hacer nada. Solo se pierde el dashboard en línea.
2. **Volver a la VM:**
   1. prender la VM (`az vm start -g CRISLAPTOP_GROUP -n crislaptop`) y actualizarla: `cd ~/gym && git pull && bash servidor/instalar_vm.sh`;
   2. en la VM, sincronizar la config con MySQL antes de que corra el motor (el comando de la sección 5). Así recupera los ajustes que hizo la nube;
   3. desactivar el flujo: **Actions → Motor en la nube → ··· → Disable workflow**. Si no, la nube y la VM corren a la vez. No se pisan (la rutina se genera una sola vez), pero los avisos y el refresco se duplicarían.

---

## 8. Cómo se verificó

- `test_motor.py` §62:
  - las reglas de sincronización de la sección 3.1, con un servidor falso;
  - que el error de `nube.py` no lleve el mensaje;
  - que una tarea desconocida no corra nada;
  - que cada horario del flujo tenga su tarea;
  - que el domingo 22:00 sea lunes 04:00 UTC con `TZ` de México.
- Las 6 suites completas en verde, incluido el barrido de 19 200 semanas.
- Desde la laptop: `python nube.py prueba` en verde y la config subida a MySQL.
- Desde GitHub, el 7 de diciembre de 2026:

| Ejecución | Tarea | Resultado |
|---|---|---|
| #1 | prueba (push) | ❌ HTTP 404: GitHub la corrió antes de que terminara el despliegue de la API nueva. Con eso, la prueba se mejoró para distinguir antibot de endpoint aún no desplegado |
| #2 | prueba (push) | ✅ Antibot OK, token válido, config en MySQL |
| #3 | datos (a mano) | ✅ OK en 10 s |
| #4 | semanal (a mano) | ✅ OK en 2 s: la rutina de la semana ya estaba y no la tocó |

Historial de cambios: tanda **CU** de [`CAMBIOS_EVIDENCIA.md`](CAMBIOS_EVIDENCIA.md).
