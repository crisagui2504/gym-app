# Darle GymTracker a otra persona

Esta guía crea una **copia completa y separada** de GymTracker para otra persona en **Cloudflare** (plan gratuito) y **GitHub Actions**, sin necesidad de la VM de Azure ni de InfinityFree. **Nada de lo tuyo se toca:** sus entrenos, comidas y configuraciones nunca se mezclan con los tuyos, y si algo de su copia falla, la tuya sigue igual.

## Qué recibe la otra persona (ejemplo: `ana`)

| Pieza | Dirección / cómo funciona |
|---|---|
| Un solo sitio (las dos apps) | `https://gym-ana.<subdominio>.workers.dev` — GymTracker en `/` y Nutri en `/nutri/` (botón **Comida** abajo) |
| Acceso | Sin clave metida en el código: la persona escribe su clave una sola vez en su teléfono. Si se la cambias, la vuelve a pedir |
| Base de datos | Una base **Cloudflare D1** propia y separada |
| Motor automático | Corre en GitHub Actions (`motor-personas.yml`) cada vez que termina el tuyo (`motor-nube.yml`) |
| Avisos push | Reutiliza tus claves públicas/privadas `VAPID_*` sin exponerlas |
| Perfiles con cuidados | Opcional: puede activar `principiante`, `presion`, `espalda` y/o `apetito` con calorías/proteína ajustadas |

**Comparten** el código (las mejoras llegan a todas las copias). **No comparten** datos.

> **Privacidad:** el repositorio de GitHub es público. A GitHub solo llega el nombre corto y la dirección del sitio (`instancias/instancias.json`). Su configuración —incluyendo datos de salud si los usa— va directo a **su** base D1 y sus copias locales en `instancias/<nombre>/` están ignoradas por git.

---

## Antes de empezar

- Una cuenta gratuita en [Cloudflare](https://dash.cloudflare.com/sign-up) (sin tarjeta, con el correo verificado). Una sola cuenta sirve para varias copias.
- Este PC con GitHub CLI (`gh`) autenticado en tu cuenta.
- Un nombre corto para la persona: minúsculas, sin acentos ni espacios (de 2 a 15 caracteres, empezando con letra; puede ser un apodo, p. ej. `ana`).

---

## Paso 1 — Ejecutar `Nuevo usuario.bat`

Haz doble clic en **`Nuevo usuario.bat`** en la raíz del proyecto. El asistente te guía en 4 partes (si se corta, volver a abrirlo con el mismo nombre retoma donde se quedó, sin cambiar su clave ni sus datos):

1. **Quién es:** pide el nombre corto y las respuestas de su configuración. Si ya dejaste listo `instancias/<nombre>/config_usuario.json`, usa ese archivo directamente.
2. **Tu cuenta de Cloudflare (solo la primera vez):** abre el enlace para crear una llave (`API Token`) con los permisos ya marcados (Workers Scripts edit, D1 edit, Account Settings read). Presiona *Continue to summary → Create Token → Copy* y pégala en la ventana (no se ve al pegarla). Si es cuenta nueva, te pide un nombre para tu subdominio `workers.dev`. Guarda `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID` en los secretos de GitHub.
3. **Publicar sus dos apps:** guarda el secreto `MOTOR_ENV_<NOMBRE>` en GitHub, agrega su entrada en `instancias/instancias.json`, espera a que `personas.yml` ensaye y publique ambas apps en Cloudflare (`deploy-persona/` → Worker + D1).
4. **Su primera rutina y menú:** sube su configuración a su base D1, corre `motor-personas.yml` para generar su primera semana y su menú, y deja el mensaje listo para compartir en `instancias/<nombre>/para_compartir.txt`.

---

## Paso 2 — En el teléfono de la persona

1. Abrir el enlace (`https://gym-ana.<subdominio>.workers.dev`) en **Safari** (iPhone) o **Chrome** (Android) y pegar su clave.
2. Tocar **Compartir** (o los tres puntos en Android) → **Agregar a inicio**.
3. Abrir la app desde ese icono. Si pide la clave una última vez, pegarla.
4. Su comida está abajo, en el botón **Comida**.

---

## Cómo manejar su copia

Desde `python-engine/`:

```bash
python persona.py ver ana                         # su config, si tiene rutina/menú y guarda un respaldo local
python persona.py poner ana menu_presupuesto 700  # cambia un dato de su config
python persona.py poner ana kcal_deficit 300      # ejemplo: activar déficit cuando su médico lo apruebe
python persona.py motor ana                       # corre su motor ahora en GitHub
python persona.py motor ana rehacer               # igual, y rehace la rutina de esta semana
```

Los respaldos quedan en `instancias/<nombre>/respaldos/AAAA-MM-DD.json`. Además, Cloudflare D1 permite recuperar datos de los últimos 7 días.

---

## Límites y arquitectura

- Cloudflare documenta `workers.dev` como dirección para proyectos personales, no críticos.
- El motor de otras personas (`motor-personas.yml`) arranca cuando termina `motor-nube.yml`; si el tuyo se detiene, el de las demás copias también.
- El perfil de cada persona solo se cambia desde tu laptop con `persona.py`.
- Mientras el sitio principal siga en InfinityFree, cualquier cambio de API se mantiene en los dos servidores; la prueba de contrato (`cloudflare/tests/contrato.mjs`) verifica que respondan igual.

| Pieza | Dónde |
|---|---|
| Lista pública de copias | `instancias/instancias.json` (solo nombre corto, clave de secreto y URL de su API) |
| Datos y respaldos locales | `instancias/<nombre>/` (ignorado por git) |
| Secretos en GitHub | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` y `MOTOR_ENV_<CLAVE>` |
| Servidor y base en Cloudflare | `cloudflare/worker.mjs` y `cloudflare/esquema.sql` (pruebas en `cloudflare/tests/contrato.mjs`) |
| Compilación y publicación | `servidor/armar_persona.sh` y `servidor/publicar_persona.sh` |
| Flujos de GitHub Actions | `.github/workflows/personas.yml` (ensaya y publica) y `.github/workflows/motor-personas.yml` (motor) |
| Asistente y operación | `Nuevo usuario.bat` → `python-engine/persona.py` |
