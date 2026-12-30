# Actualizaciones 2026-12-30

### [2026-12-30] Investigación previa y por qué hizo falta un modo nuevo
- **Las fórmulas de siempre no servían para todos los perfiles:** al ensayar con datos de una persona con IMC alto y necesidades especiales, el motor multiplicaba `g/kg × peso total` y sobreestimaba las calorías por más de 1,000 kcal y la proteína por arriba de 200 g al día.
- **Revisión de guías clínicas y evidencia** (documentada con fuentes en `docs/CAMBIOS_EVIDENCIA.md`, sección DF): ACSM, AHA y *Rev Port Cardiol* (2024) para hipertensión; consenso nutricional con GLP-1 (2025) para poco apetito y preservación muscular; NICE NG59 para lumbalgia/ciática; dieta DASH (NHLBI) para sodio; NIH para referencias de calcio y hierro por sexo y edad; Mifflin-St Jeor en obesidad; y guías de evaluación previa al ejercicio.
- **Comparativa de hostings gratuitos sin tarjeta para copias de otras personas:**
  - **InfinityFree:** se armó y ensayó primero una versión completa, pero se descartó porque sus propias condiciones indican que no es para APIs ni tareas automatizadas y su verificación antibot no se puede desactivar.
  - **ByetHost:** usa la misma red que InfinityFree.
  - **alwaysdata:** pide validar tarjeta al registrarse.
  - **Supabase:** pausa los proyectos tras una semana con poco uso.
  - **Cloudflare Workers + D1 (elegido):** gratis sin tarjeta, 100,000 peticiones al día, 10 bases D1 de hasta 500 MB y recuperación de datos de los últimos 7 días.

### [2026-12-30] Motor: perfiles con cuidados (`python-engine/cuidados.py`)
- **Modo 100 % opcional:** se activa solo cuando `config_usuario.json` incluye `cuidados` (`principiante`, `presion`, `espalda`, `apetito`) y/o datos corporales (`sexo`, `edad`, `estatura_cm`, `actividad`, `kcal_deficit`). En el perfil principal todo esto permanece apagado.
- **Semana tipo:** 3 días de cuerpo completo en máquinas y poleas con respaldo o pecho apoyado (7 ejercicios; sin barra, peso muerto, sentadilla libre ni fallo) + 2 días de cardio suave a ritmo conversacional (bici y caminadora) + fin de semana libre o caminata.
- **Volumen y progresión:** Semana 1 con 1 serie por ejercicio (~30 min), Semanas 2 a 4 con 2 series (`Tradicional Suave`, dejando ~4 repeticiones en reserva, ~45 min) y Semana 5 ligera. Sube como máximo una placa (+2.5 kg por semana) solo si completó el rango con RPE ≤ 7, y baja si costó demasiado.
- **Calorías, proteína y menú:**
  - Calorías con **Mifflin-St Jeor** y piso duro que nunca baja del gasto en reposo ni del mínimo por sexo (1,200 kcal mujeres / 1,500 hombres).
  - Proteína (1.2–1.6 g/kg) sobre **peso ajustado** arriba de IMC 25 (`peso_IMC25 + 0.25 × excedente`).
  - Variante de menú **"Mexicana baja en sal"**: sin chorizo, jamón ni salchicha y con sodio diario medido. La dieta DASH completa salía en $640–$770 por semana y no cabía en el tope de $600.
  - Alerta en el check-in si se pierde más de 1 % del peso por semana (priorizar proteína y comentarlo al médico).
  - Nueva opción para rehacer la semana actual de otra persona (`python persona.py motor <nombre> rehacer`).
- **Dos errores propios encontrados y corregidos en pruebas:**
  1. La primera versión subía carga durante la semana ligera y llegaba a pedir 11.25 kg (imposible con placas de 2.5 kg).
  2. La meta de proteína tenía un escalón brusco al cruzar cierto peso; se reemplazó por una fórmula continua.
- **Seguridad en el motor (`nube.py`, `planificar.py`, `exportar_local.py`):** la clave de la API viaja ahora en la cabecera `X-API-Token` en lugar de ir en la dirección (URL).

### [2026-12-30] Las dos apps: acceso por clave, plan suave y sitio unificado
- **Entrada con clave (`app/src/app/acceso.ts` y `acceso.component.ts`):** las copias de otras personas se compilan sin token adentro. La persona escribe su clave una sola vez (tolera mayúsculas, acentos y espacios) y, si la clave cambia en el servidor (`401`), la app vuelve a pedirla.
- **Adaptaciones de entreno (`app.component.ts/.html`, `entreno-data.ts`, `sesion-hoy.ts`):**
  - Meta visible de terminar cada serie con ~4 repeticiones de sobra.
  - Calentamiento propio con aviso de presión (≥180/110 mmHg), respiración sin aguantar el aire y señales para parar y pedir ayuda, **sin** series de aproximación.
  - *"Máquina ocupada"* limitado a máquinas y poleas que no cargan la espalda.
  - Recorte por poco tiempo quitando ejercicios sin juntarlos en superseries sin descanso.
- **Adaptaciones en Nutri (`nutri.component.ts`, `hoy.component.ts`, `checkin.component.ts`, `progreso.component.ts`, `proteina.component.ts`, `nutricion.ts`):** consejos para poco apetito y poca sal, sodio diario visible y sin sugerir creatina.
- **Un solo sitio y cachés aisladas:** GymTracker vive en `/` y Nutri en `/nutri/` (con botón inferior para pasar entre ambas), y cada Service Worker (`sw.js`) limpia únicamente sus propias cachés viejas.

### [2026-12-30] Servidor en Cloudflare, asistente de alta y flujos de GitHub
- **Worker + D1 (`cloudflare/worker.mjs` y `cloudflare/esquema.sql`):** reescritura de los 33 endpoints y las 17 tablas de la API, sin guardar datos privados en caché y con cabeceras `noindex`, `DENY` y `nosniff`.
- **Prueba de contrato (`cloudflare/tests/contrato.mjs`, `d1_local.mjs`, `servidor.mjs`):** 344 comprobaciones comparando Cloudflare Workers + D1 contra PHP + MySQL con **0 diferencias**. También se inyectaron 7 errores a propósito y la prueba detectó los 7.
- **Asistente y scripts (`Nuevo usuario.bat`, `python-engine/persona.py`, `servidor/armar_persona.sh`, `servidor/publicar_persona.sh`):** se eliminaron los scripts viejos que dependían de la VM (`nuevo_usuario.ps1`, `nueva_instancia.sh`, `quitar_instancia.sh`). El alta conecta Cloudflare una sola vez, guarda los secretos en GitHub, publica ambas apps, sube la configuración directo a D1, prepara la primera semana y permite reanudar si se interrumpe. También añade `ver`, `poner` y `motor [rehacer]`.
- **Flujos separados (`.github/workflows/personas.yml` y `motor-personas.yml`):** si algo falla en una copia ajena, el sitio y el motor principal no se ven afectados. En los registros públicos solo se imprime si salió bien o el tipo de error, sin datos personales. `desplegar.yml` quedó dedicado solo al sitio principal y suma las nuevas pruebas.

### [2026-12-30 14:00] Guardado en git, suite completa, regresión y revisión móvil
- **Guardado en git:** commit `93f7cc3` en la rama `perfil-cuidados` (45 archivos), verificando antes que no hubiera nombres ni datos personales.
- **Suite completa local (315 s, todo con `salida 0`):** compilación de `gym` y `nutri`, `contrato.mjs` (344 comprobaciones), las 8 pruebas de TypeScript (incluida `cuidados.test.ts`), las 2 de PHP y las 7 suites de Python (`test_motor`, `test_menu`, `test_barrido` de 23,040 semanas, `test_funcional`, `test_plan_qa`, `test_simulacion` y `test_cuidados`), además del recorrido integral `ensayo_persona.py` (alta, 7 días de rutina, menú dentro de presupuesto, guardado de 3 entrenos y subida de solo una placa la semana siguiente).
- **Regresión con datos reales del perfil principal:** **32 salidas idénticas** entre `main` y la rama (rutinas S1–S5 en 4 fechas, metas/check-in de nutrición y menús con distintas semillas y dietas; hash `23ac9f8b71b3c660`).
- **Revisión visual a tamaño celular (`390×844`) contra servidor local:**
  - Confirmado el ingreso por clave, la ausencia de series de aproximación en plan suave y que las vistas de *Semana* (con cardio y descanso), *Historial*, *Lista del súper*, *Progreso* y *Check-in* no tienen desborde horizontal.
  - Probada la rotación de clave en vivo: tras cambiar la clave en el servidor, la recarga recibe `401` y vuelve a mostrar la pantalla `¡Hola!` para ingresar la nueva.
  - Detalles menores de UX anotados: en *Semana*, un título largo se trunca junto a los botones de mover; al abrir *Historial* con *Semana* abierta y desplazada abajo, no hace scroll automático al panel.
- **Primer ensayo real en GitHub Actions (`personas.yml`, run `52829784932`):** verde a la primera (`lista` 3 s, `ensayo` 54 s comparando MySQL + PHP contra Wrangler + D1 + motor).

### [2026-12-30 14:13] Documentación, publicación en main, verificación en vivo y limpieza
- **Respaldo previo y configuración local:** respaldos fechados de configuración y menú semanal en `python-engine/backups/`, y preparación del perfil nuevo en `instancias/` (carpeta ignorada por git, verificada con `git check-ignore`).
- **Documentación actualizada (`d7bf282`):** `.gitignore` (`deploy-persona/`), `docs/NUEVO_USUARIO.md` (reescrita para Cloudflare sin VM), `docs/VM_AZURE.md`, `README.md`, `DOCUMENTACION.md` y sección `DF` en `docs/CAMBIOS_EVIDENCIA.md`. Sin datos personales en ningún archivo rastreado.
- **Publicación en `main` (fast-forward a `d7bf282`) y flujos en verde:**
  - `Probar y desplegar` (`52831192062`): `pruebas` 2 min 56 s, `desplegar-nutri` 3 min 33 s, `desplegar` 5 min 1 s.
  - `Motor en la nube` (`52831192065` `prueba` y `52832612560` `auto`): OK en 6 s (`token del secreto MOTOR_ENV: valido`, `config en MySQL: si`).
  - `Copias de otras personas` (`52831192098` y `52832590760`) y `Motor de otras personas` (`52831305223` y `52832731883`): en verde.
- **Revisión en vivo a `390×844`:** `aguilarmunoz.infinityfree.me` (cargó *Torso Bombeo* directo) y `crisrodrigo.infinityfree.io` (cargó Nutri *Tu día* directo) funcionan sin pedir clave, con todas sus llamadas API en HTTP 200 y sin desborde horizontal.
- **Limpieza segura:** desmontados los 2 enlaces junction de `node_modules` con `rmdir` (verificado `0` enlaces restantes), eliminado el worktree temporal, la carpeta `scratchpad`, los archivos temporales de regresión y la rama `perfil-cuidados` local y remota. Confirmado que `app/node_modules` real sigue intacto.

### [2026-12-30 14:39] Migrador del perfil principal a Cloudflare y apagado de InfinityFree
- **InfinityFree apagado en CI (`desplegar.yml`):** se retiraron las subidas por FTPS a los dos sitios de InfinityFree (quedan sin usar como respaldo congelado) y se reemplazó el token real antiguo en `app/src/environments/environment.ts` por el marcador `GYM_TOKEN_DEL_CI`. `desplegar.yml` ahora corre todas las pruebas y verifica la compilación unificada para Cloudflare (`servidor/armar_persona.sh`).
- **Soporte de perfil principal en Cloudflare (`persona.py`, `motor-personas.yml`, `nube.py`):** se añadió la marca opcional `"principal": true` en `instancias/instancias.json` para que `personas.yml` publique también el sitio principal en Cloudflare (GymTracker en `/` y Nutri en `/nutri/` sobre un único Worker + D1), mientras su motor sigue corriendo una sola vez por hora en `motor-nube.yml` (filtrado fuera de `motor-personas.yml` para no duplicarse).
- **Migrador completo (`python-engine/migrar_principal.py` y `Migrar principal.bat`):**
  - `respaldo`: descarga ambas bases de InfinityFree a un respaldo local privado (series históricas reconstruyendo filas de `plan_rutina` para no perder vínculos al exportar CSV, planes semanales, horarios, encuestas, preferencias, reloj, nutrición, check-in, los menús semanales históricos para conservar la memoria de 8 semanas, favoritos, "no me gusta", pesos y configuración).
  - `importar_y_verificar`: importa todo de forma idempotente a Cloudflare D1 y valida conteos exactos, tonelaje total, menús y configuración antes de actualizar `MOTOR_ENV` y `.env` local (conservando el `.env` viejo como respaldo).
- **Verificación real (`probar_local` y CI `7c4d7a5`):**
  - Respaldo real importado y verificado contra el simulador local de Cloudflare Worker + D1: **407 series** (276 con `semana_inicio`, tonelaje `92881.75`), **22 semanas de plan** (987 filas), **2 horarios**, **35 encuestas**, **4 preferencias**, **3 días de nutrición**, **check-in**, **8 menús semanales** y configuración idéntica → `PRUEBA LOCAL EN CLOUDFLARE D1: OK`.
  - GitHub Actions (`7c4d7a5`): `Probar y desplegar` (`52835578780`: `pruebas` 4 min 53 s, `desplegar` 51 s), `Copias de otras personas` (`52835578791`) y `Motor en la nube` (`52835578948`) en verde.

### [2026-12-30 14:59] Tres arreglos al migrador antes de usarlo
- **Cada serie con su fila exacta del plan:** en los días que repiten ejercicio (Top Set y Back-off), 46 series quedaban ligadas a la otra fila. La verificación ahora compara serie por serie todas las columnas, no solo conteos y tonelaje.
- **Respaldo recién bajado:** se descarga otra vez justo antes de importar, para no perder lo registrado entre medias. Si el perfil ya está en Cloudflare, el migrador se detiene en lugar de pisar lo nuevo con lo viejo.
- **La cuenta correcta:** el asistente dice en qué cuenta de Cloudflare va a publicar y pide confirmarla. La publicación espera hasta 5 minutos a que una dirección nueva tenga su certificado.

### [2026-12-30 15:14] Perfil principal migrado a Cloudflare
- **La llave se toma de lo copiado:** pegarla en una ventana que no la muestra fallaba sin que se notara (`persona.py`).
- **Primera publicación real en Cloudflare:** en verde a la primera. La API contesta y sin clave da 401.
- **Comparación aparte, solo leyendo:** 407 series idénticas en todas sus columnas, 993 filas del plan sin diferencias, 8 menús, encuesta, preferencias, horarios, meta de nutrición y configuración iguales.
- **Motor en la nube:** primera corrida `auto` contra Cloudflare, OK. El `.env` de la laptop ya apunta ahí.
- **InfinityFree queda congelado como respaldo:** no se actualiza ni se debe registrar nada ahí. Las notas viejas de cada serie siguen solo en él; a Cloudflare pasó la última de cada ejercicio.

### [2026-12-30 15:24] Segunda copia publicada en Cloudflare
- **Alta completa:** sitio, base propia, primera semana y menú. Las claves no se cruzan: la de una copia da 401 en la otra.
- **Arreglo en el asistente:** guardar la config segundos después de publicar podía fallar. Ahora reintenta hasta 5 veces, y el último paso (`terminar`) se puede repetir sin volver a publicar.

### [2026-12-30 15:40] Guía visual para principiantes (solo planes suaves)
- **"¿Cómo se hace?" en los 17 ejercicios** (`guia-ejercicio.ts`, `guia.component.ts`, `public/guia/`): movimiento animado, tres pasos (ajusta, hazlo, debes sentir) y el error a evitar. 12 videos libres recortados de wger, 3 con fotos y 2 dibujos propios donde ninguna foto correspondía. Créditos en `public/guia/CREDITOS.md`.
- **Se bajan al abrir la rutina**, por si en el gym no hay señal, y se pueden cerrar por ejercicio. Con las animaciones del teléfono reducidas, el movimiento sale al tocarlo.
- **Caritas en lugar de RPE:** 😀 5, 🙂 6, 😓 8 y 🥵 9. Con 2 o 3 repeticiones de sobra se guarda 8, así el peso no sube si hay duda.
- **Pruebas:** cada ejercicio de la semana suave tiene guía y sus imágenes existen. Revisado a 375 y 412 px, en claro y oscuro.

### [2026-12-30 16:25] Rediseño completo, más amigable (rama `rediseno`)
- **Mismo estilo que Nutri:** claro, redondo, letra normal y un solo color para lo que toca hacer. El fondo oscuro se elige en Perfil. La barra de abajo es la misma en las dos apps.
- **Hoy:** qué toca, la semana en íconos, la comida que sigue y la proteína.
- **Un ejercicio a la vez:** en planes suaves viene activado; en los demás se prende en Perfil. "Ya la hice" pregunta cuántas y qué carita, y avanza solo.
- **Guía de ritmo:** un círculo marca fuerza, pausa y regreso, con la respiración, y cuenta las repeticiones.
- **Perfil:** apariencia, avisos, presupuesto, cuántos comen, minutos y "Quiero otro menú". El servidor solo acepta esos campos y con límites.
- **Otro menú sin tocar lo de hoy:** las recetas de hoy y de los días pasados quedan fijas. La primera versión podía cambiar la cena de hoy: lo encontró el ensayo con una base vacía.
- **Menos preguntas en planes suaves:** una sola de dolor muscular antes, y al final solo si algo dolió.
- **Proteína en perfiles con cuidados:** el menú se pasa menos de la meta. Los menús de un perfil normal salen idénticos a los de antes (comparado).
- **Arreglos:** el título largo en *Semana* ya no se corta, *Historial* vive en Perfil, el descanso no corre después de la última serie y el gesto de "atrás" regresa a Hoy.
- **Íconos PNG** para iPhone y Android. **Respaldo semanal** de todos los perfiles en la laptop (`persona.py respaldar`, las últimas 12 copias).
- **Documentación** al día con Cloudflare.

### Pendiente
- Publicar el rediseño cuando se apruebe.
- Opcional al terminar: borrar los secretos viejos `FTP_*` y `NUTRI_*` en GitHub.
- Confirmar en teléfono el cambio a la pestaña *Menú* en Nutri.
