# El motor en la nube

El motor corre solo, cada hora, en **GitHub Actions**. Es gratis y no depende de que tu laptop esté prendida. Esta guía explica qué hace, cómo operarlo, qué hacer si falla y por qué está hecho así.

```mermaid
sequenceDiagram
    participant D as ⏰ Despertador<br/>(Google Apps Script)
    participant G as GitHub Actions<br/>(motor-nube.yml)
    participant I as InfinityFree<br/>(API y MySQL)
    participant T as 📱 Tu teléfono
    D->>G: cada hora: corre "auto"
    G->>I: baja tu config y tus datos
    Note over G: hace lo que esté pendiente
    G->>I: sube rutina, metas, menú y config
    G->>T: avisos push
```

---

## 1. Qué hace en cada corrida

| Tarea | Cuándo toca | Qué hace |
|---|---|---|
| **Rutina** | Desde el domingo a las 22:00, **solo si falta** | Genera la semana, sube las metas de nutrición y el menú, y manda los avisos "rutina lista", "tu semana de nutrición" y "lo que vio tu reloj" |
| **Datos** | Siempre | Refresca historial, encuesta, nutrición y reloj; aplica el ajuste que hayas aceptado en el check-in de Nutri; pasa el peso del reloj y los días que moviste a Nutri, y alinea tu peso en la config |
| **Recordatorio** | De 18:00 a 21:59, una vez al día | Si hoy toca gym (contando los días que moviste) y no has guardado ninguna serie, te avisa |

A esto se le llama tarea **`auto`**: cada corrida hace todo lo que falte, llegue a la hora que llegue. Si una tarea falla, las demás corren igual.

Como el despertador toca una vez por hora, la rutina sale el domingo entre las 22:00 y las 22:59, y el recordatorio entre las 18:00 y las 18:59. Los horarios son de la Ciudad de México.

**Quién cubre si algo falla:** si el despertador se detiene, GitHub tiene sus propios horarios, aunque llegan tarde (sección 5.1). Si la rutina no salió, la genera tu laptop el domingo a las 23:30 o al encenderse.

---

## 2. Cómo operarlo

### Ver si corrió bien

GitHub → **Actions** → **Motor en la nube**. Abre una corrida: en **Annotations** debe decir `auto: OK (N s)`. Si una corrida falla, GitHub también te manda un correo.

### Correrlo a mano

**Actions → Motor en la nube → Run workflow**, elige la tarea y confirma.

| Tarea | Para qué |
|---|---|
| `auto` | Todo lo pendiente; es lo que pide el despertador |
| `prueba` | Revisa la conexión, el token y la config, sin cambiar nada |
| `datos` · `semanal` · `recordatorio` | Una sola parte |

La nube **nunca reescribe** una rutina que ya está. Para rehacerla: dashboard → **Plan semana** → **Recalcular y subir plan**, o `generar_rutina_manual.bat` con la opción 2.

### Cambiar tu configuración

Desde el dashboard de la laptop. Al guardar se sube a MySQL, y la nube la usa en su siguiente corrida. Lo mismo con **🔄 Reiniciar mesociclo**: queda en la config (`mes_inicio`), así que no hace falta tocar el secreto `MOTOR_ENV`.

### El despertador

Es el proyecto **"Reloj GymTracker"** de [Google Apps Script](https://script.google.com), en tu cuenta de Google. Cada hora le pide a GitHub una corrida. Copia del código: [`servidor/despertador_google.gs`](../servidor/despertador_google.gs).

| Quiero… | Dónde |
|---|---|
| Ver si corrió | En el proyecto, menú **Ejecuciones** |
| Pausarlo | Menú **Activadores** → borra el de `pedirMotor` |
| Volver a prenderlo | **Activadores** → Agregar activador → `pedirMotor`, basado en el tiempo, cada 1 hora |

**Su token vence el 14 de diciembre de 2027.** Es un token de GitHub llamado `reloj-gymtracker`, que solo puede lanzar o cancelar corridas de este repo: no lee secretos ni cambia código. Para renovarlo: GitHub → Settings → Developer settings → Fine-grained tokens → `reloj-gymtracker` → **Regenerate token**. Pégalo en el proyecto, en Configuración del proyecto → Propiedades de las secuencias de comandos → `GITHUB_TOKEN`.

### Si cambias un token o una clave del motor

Edita `python-engine/.env` en la laptop y pega el archivo completo en GitHub → Settings → Secrets and variables → Actions → `MOTOR_ENV`.

### Cambiar la hora del recordatorio

Es `recordatorio_hora` en tu config (18 = 6 pm). El aviso sale en la primera corrida de las 4 horas siguientes.

---

## 3. Si algo falla

| Lo que ves | Qué pasa | Qué hacer |
|---|---|---|
| No hay corridas nuevas cada hora | El despertador se detuvo | Revisa **Ejecuciones** y **Activadores** en Apps Script |
| Correo de Google: `GitHub respondio 401` o `403` | El token del despertador venció o perdió el permiso | Renuévalo (sección 2) |
| Correo de Google: `Falta la propiedad GITHUB_TOKEN` | Se borró la propiedad | Pega el token de nuevo |
| `Falta el secreto MOTOR_ENV` | El secreto no existe o está vacío | Créalo con el contenido de `.env` |
| `token del secreto MOTOR_ENV: rechazado` | El token no es el del servidor | Actualiza `MOTOR_ENV` |
| `InfinityFree NO deja pasar a GitHub` | InfinityFree cambió su antibot o bloqueó a GitHub | Hay que adaptar `planificar.sesion_infinityfree`. Mientras, la laptop genera la rutina |
| `get_config_motor.php no responde (HTTP 404)` | La API nueva aún no se publica | Espera a que termine **Probar y desplegar** |
| `RuntimeError en nube.py` | No hay config en MySQL o el servidor no contestó | Corre `prueba`. Si dice "config en MySQL: todavia no", abre el dashboard en la laptop: la sube |
| `datos: ValueError en nutricion.py:212 …` | Un error del motor: dice qué tarea, qué archivo y qué línea | Corre lo mismo en la laptop para ver el mensaje completo |

Para probar desde la laptop, en `python-engine/`:

```powershell
python nube.py prueba     # conexión, token y config
python nube.py auto       # lo mismo que hace la nube
```

El detalle queda en un archivo `motor-auto.log` en la carpeta temporal de Windows (`%TEMP%`).

---

## 4. Cómo es una corrida por dentro

1. GitHub prende una máquina Linux nueva, descarga el repo e instala Python y las dependencias (con caché).
2. Elige la tarea: `auto` si viene del programador; la que escogiste si la lanzaste a mano; `prueba` si viene de un push.
3. Escribe el `.env` a partir del secreto `MOTOR_ENV`.
4. Corre `python nube.py <tarea>`:
   1. se conecta a la API pasando el antibot de InfinityFree;
   2. baja tu config de MySQL. Si no la consigue, se detiene: sin ella usaría valores por defecto;
   3. hace el trabajo con el mismo código que usa la laptop (`respaldo_semanal.py`, `exportar_local.py` y `recordatorio.py`);
   4. sube la config si cambió;
   5. publica "OK" o el tipo de error.
5. La máquina se borra con todo lo que tenía. Cada corrida tarda menos de un minuto.

---

## 5. Por qué está hecho así

### 5.1 El programador de GitHub no es puntual

Al principio la nube dependía de los horarios de GitHub, con una tarea por horario. La primera semana (7 al 14 de diciembre de 2026) lanzó 18 de unas 65 corridas:

| Tarea | Pedidas | Lanzadas | Resultado |
|---|---|---|---|
| Rutina (domingo 22:00 y lunes 6:00) | 2 | 0 | La generó la laptop el lunes a las 11:39 |
| Recordatorio (18:05) | 7 | 7, entre 10.5 y 14.5 h tarde | Llegaba de madrugada, fuera de hora: no avisó nunca |
| Datos (cada 3 h) | ~56 | 11 | Unas 2 al día |

Por eso hay dos cosas:
- **El despertador.** Las corridas que se piden por la API arrancan en segundos. La primera automática se pidió a las 12:48:48 y GitHub arrancó a las 12:48:50.
- **La tarea `auto`**, que decide por la hora real y no por el horario que la lanzó. Si una corrida llega tarde, igual se pone al corriente.

Los horarios de GitHub se quedaron como segundo respaldo, en minutos poco usados porque al inicio de cada hora GitHub se satura.

### 5.2 La nube no guarda archivos, pero tu config cambia sola

Cada corrida empieza en una máquina nueva. Casi todo se vuelve a bajar, menos `config_usuario.json`, que cambia cuando aceptas un ajuste de calorías, cuando te pesas o cuando sale el recordatorio. Por eso la config vive en MySQL (tabla `config_motor`) y todos la sincronizan con `config_nube.py`:

- la nube, al empezar y al terminar;
- el dashboard de la laptop, al abrirlo y después de cada cambio;
- el respaldo de la laptop, cada vez que corre.

Si los dos lados cambiaron algo desde la última vez, **se mezclan campo por campo**:

| Qué pasó | Con qué se queda |
|---|---|
| Solo cambió la nube | Lo de la nube |
| Solo cambiaste algo en el dashboard | Lo tuyo |
| Tú cambiaste la duración y la nube las calorías | Las dos cosas |
| Los dos cambiaron el mismo campo | Lo tuyo |
| No hay internet o MySQL no contesta | Lo que está en el disco, sin tocarlo |

Para saber qué cambió, `.config_sincronizada` guarda la última config en la que coincidieron.

### 5.3 El repo es público, y los registros también

Cualquiera puede leer lo que imprime una corrida, y el motor imprime datos tuyos. Por eso `nube.py` manda toda la salida a un archivo de la máquina, que se borra al terminar, y solo publica "OK" o el tipo de error con su archivo y línea. Nunca el mensaje, que podría traer un peso o una hora de sueño.

> **Regla para cambios futuros:** nada que corra en este flujo puede imprimir datos del usuario. Hay una prueba que lo vigila.

### 5.4 Los secretos

- **`MOTOR_ENV`** (GitHub): el contenido completo de `python-engine/.env`. GitHub lo guarda cifrado y no se lo pasa a copias del repo. Al escribirlo se le quitan los `\r` de Windows, que romperían los tokens. Si falta, el flujo solo corre `prueba`.
- **`GITHUB_TOKEN`** (Google): el token del despertador, en las propiedades del proyecto de Apps Script.

Ninguno está en el repo.

### 5.5 El antibot de InfinityFree

InfinityFree contesta a los programas con un reto en JavaScript que da una cookie. `planificar.sesion_infinityfree` lo resuelve con AES, sin navegador. La tarea `prueba` comprueba que desde GitHub siga funcionando.

### 5.6 La hora

Las máquinas de GitHub usan UTC, y México va 6 horas atrás todo el año. El flujo corre con `TZ=America/Mexico_City`, así que el motor decide con la hora de México. Los horarios de `motor-nube.yml` están en UTC.

### 5.7 GitHub apaga lo que no se usa

En un repo público, GitHub desactiva los horarios tras 60 días sin cambios. Cada corrida los vuelve a activar; por eso el flujo pide el permiso `actions: write`.

---

## 6. Límites

- El **dashboard** no corre en la nube: se abre en la laptop.
- Los **precios que edites** en la pestaña Menú se guardan solo en la laptop. El menú que genera la nube usa los del catálogo.
- Si **mueves un día** en la app, el recordatorio lo respeta al momento, pero Nutri tarda hasta una hora: lo copia la siguiente corrida.

---

## 7. Archivos y pruebas

| Archivo | Para qué |
|---|---|
| [`.github/workflows/motor-nube.yml`](../.github/workflows/motor-nube.yml) | El flujo de GitHub |
| [`servidor/despertador_google.gs`](../servidor/despertador_google.gs) | Copia del despertador, sin el token |
| [`python-engine/nube.py`](../python-engine/nube.py) | Corre cada tarea sin publicar tus datos |
| [`python-engine/config_nube.py`](../python-engine/config_nube.py) | Sincroniza y mezcla la config |
| [`python-engine/respaldo_semanal.py`](../python-engine/respaldo_semanal.py) | Genera la rutina solo si falta; la usan la nube y la laptop |
| [`infinityfree/api/`](../infinityfree/api) `get_config_motor.php`, `guardar_config_motor.php` | La config en MySQL |

Las pruebas están en `test_motor.py`, sección 62: la mezcla de la config, cuándo toca cada tarea, que un fallo no detenga lo demás y que los errores no lleven datos.

Historial: tandas **CU**, **CV** y **CW** de [`CAMBIOS_EVIDENCIA.md`](CAMBIOS_EVIDENCIA.md).
