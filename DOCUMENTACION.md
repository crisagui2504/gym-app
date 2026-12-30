# GymTracker — Documentación técnica

Para quien va a tocar el código: cómo encajan las piezas, qué hace cada módulo, la API, las tablas, la instalación y por qué se decidió cada cosa.

Si solo quieres entender o usar el sistema, empieza por el [`README.md`](README.md). Las guías por tema están en [`docs/`](README.md#documentación).

**Última actualización:** diciembre de 2026 · **Repositorio:** https://github.com/crisagui2504/gym-app

---

## Índice

1. [Visión general](#1-visión-general)
2. [Arquitectura](#2-arquitectura)
3. [Limitaciones y decisiones de diseño](#3-limitaciones-y-decisiones-de-diseño)
4. [Instalación y configuración](#4-instalación-y-configuración)
5. [Estructura del repositorio](#5-estructura-del-repositorio)
6. [Módulos de la app (Angular)](#6-módulos-de-la-app-angular)
7. [Módulos del motor y del dashboard (Python)](#7-módulos-del-motor-y-del-dashboard-python)
8. [API](#8-api)
9. [Modelo de datos (D1)](#9-modelo-de-datos-d1)
10. [Pruebas y despliegue](#10-pruebas-y-despliegue)
11. [Glosario](#11-glosario)

---

## 1. Visión general

| Pieza | Qué hace |
|---|---|
| **App de entreno** (Angular 20, PWA) | Muestra la rutina del día y registra cada serie (peso, reps, RPE). Funciona sin conexión. Además: encuesta por músculo, bienestar, mover días, importar el reloj y avisos push. |
| **Nutri** (Angular 20, PWA) | App hermana de comida: calorías y macros, proteína por porciones, menú, lista del súper, peso y check-in semanal. Es la fuente única de los datos de comida. |
| **API** (Cloudflare Workers + D1) | Guarda y sirve los datos (`cloudflare/worker.mjs`). Cada persona tiene su sitio, su base y su clave; las dos apps comparten la base. |
| **Motor** (Python) | Lee el historial, estima el 1RM de cada ejercicio con el RPE y arma la semana siguiente dentro de un mesociclo de 5 semanas. También calcula las metas de nutrición y el menú. Corre cada hora en GitHub Actions ([guía](docs/MOTOR_EN_LA_NUBE.md)). |
| **Dashboard** (Dash/Plotly) | Progresión, récords, fatiga, volumen, peso, menú, configuración, plan y mesociclo. Corre en la laptop (`GymTracker.bat`). |
| **Laptop** | Además del dashboard, es el respaldo: genera la rutina si la nube no lo hizo. |
| **Reloj** (Amazfit vía Apple Salud) | La app lee la exportación de Salud en el teléfono y sube totales por día ([guía](docs/RELOJ_AMAZFIT.md)). |

### Lo que hace el motor (resumen)

- **Un solo reloj del ciclo** (`planificar.estado_ciclo`): la semana, la rotación de ejercicios y las series ganadas en la encuesta cuentan las mismas semanas entrenadas.
- **Mesociclo de 5 semanas:** S1 base, S2 rotación, S3 superar S1, S4 pico y S5 descarga. El RPE objetivo sube de 8 a 9 y el fallo solo aparece en S3–S4. El ciclo avanza con **semanas entrenadas** (al menos la mitad de tus sesiones de gym), no con el calendario.
- **Recorte por tiempo:** si un día no cabe en la duración, se quita el aislamiento que menos aporta por minuto según el volumen semanal de cada músculo frente a sus landmarks (doble si es tu prioridad); lo que solo suma a músculos pasados de su MRV no se programa.
- **Modelo de fuerza por ejercicio** (`entrenador.py`): e1RM con la tabla RTS y Epley, suavizado en el tiempo, con desentrenamiento y topes de salto.
- **Autorregulación:**
  - la encuesta por músculo ajusta series (−2 a +3);
  - el dolor articular cambia el ejercicio;
  - con 3 o más días malos (energía, sueño, pulso alto o HRV baja, por encuesta o por reloj) se adelanta la descarga;
  - la duración real de tus sesiones, medida por el reloj, ajusta cuántas series caben.
- **Volumen que aprende** (`aprendizaje.py`): al cerrar cada ciclo, la encuesta de recuperación decide ±2 series por músculo (hasta ±4); la fuerza comparada con tus demás músculos deshace una subida que no sirvió.
- **Selección de ejercicios** por estímulo de submúsculo, con topes por región, protección lumbar y rotación.
- **Configuración:**
  - 6 enfoques: Recomposición, Volumen, Definición, Powerbuilding, Fuerza y Cardio + Recomposición (bajar grasa con carrera y cuerda);
  - 4 splits: Upper/Lower de 4 y 5 días, Push/Piernas/Pull y Full Body;
  - duración de 60–120 min, deporte (por ejemplo básquetbol) y equipo disponible;
  - **entreno en casa con ligas:** sin el equipo del gym, el plan sale solo con ligas (tubos de 10-50 lb) y peso corporal, sin dominadas ni nada que pida una estación. Con ligas se sube de tubo solo cuando el siguiente deja reps suficientes; mientras, suben las reps. El cardio es de carrera y cuerda (HIIT lejos de pierna y Zona 2 la víspera) y crece según los minutos que registras;
  - **cambios programados por fecha** (`cambios_programados`): la config nueva entra sola el día indicado y, si cae a media semana, solo se rehacen los días que faltan.
- **Pesos realistas:** discos de 1.25 kg, tu lista de mancuernas, el paso de la máquina asistida y las combinaciones reales de tus tubos de liga (10 lb = 4.5 kg).

### Lo que hace la parte de nutrición

- **Metas:** proteína en g/kg según el enfoque (1.6–2.5 g/kg) y kcal desde los macros del enfoque más los ajustes que aceptaste.
- **Calorías adaptativas:** se ajustan según la pendiente del peso de 21 días, de ±100 a ±300 kcal, con 14 días de espera entre ajustes. Si la báscula se frenó porque caminas menos, primero pide recuperar los pasos; y si fue porque comes fuera de tu meta, pide cumplirla antes de cambiarla.
- **Gasto real (TDEE):** cruza lo que anotas en Nutri con el cambio de tu peso suavizado (EWMA). Necesita 5 días completos (3 o más comidas) de cada 14.
- **Reparto de calorías:** por tipo de día (pesas, deporte, cardio, descanso) con el mismo total semanal.
- **Menú semanal variado y de presupuesto moderado** con comida mexicana (1,438 recetas; 1,265 son desayunos, comidas y cenas), con:
  - memoria de 8 semanas: no repite lo que ya comiste, salvo tus **favoritos ❤️**, y pone cosas parecidas a ellos;
  - precios de las tiendas donde compras y fruta y verdura de temporada;
  - 7 tipos de dieta: mexicana, DASH, mediterránea, vegetariana, flexitariana, baja en carbohidratos y control de glucosa;
  - énfasis: equilibrado, más proteína o más carbohidratos;
  - estrategia por objetivo: proteína repartida (músculo y recomposición) o saciedad (pérdida de grasa); por defecto, la de tu enfoque;
  - alternativas por comida;
  - cocina por adelantado;
  - lista del súper;
  - presupuesto y porciones para la familia;
  - fibra, hierro y calcio.

---

## 2. Arquitectura

```mermaid
flowchart TB
    subgraph TEL["📱 Teléfono"]
        GYM["App de entreno<br/>IndexedDB + cola sin conexión<br/>lee el .zip de Salud"]
        NUT["Nutri"]
    end
    subgraph CF["Cloudflare (un sitio por persona)"]
        API["Worker: las dos apps y su API"]
        BASE[("D1: plan, series, encuesta, reloj,<br/>comida, menú, config del motor")]
    end
    subgraph GH["GitHub Actions"]
        MOTOR["motor-nube.yml<br/>rutina, datos, recordatorio"]
        CI["desplegar.yml: pruebas<br/>personas.yml: publicar"]
    end
    DESP["⏰ Despertador<br/>Google Apps Script"]
    PC["💻 Laptop<br/>dashboard y respaldo"]

    GYM <--> API
    NUT <--> API
    API <--> BASE
    DESP -->|cada hora| MOTOR
    MOTOR <--> API
    MOTOR -.->|avisos push| TEL
    PC <--> API
    CI -->|cada push a main| CF
```

### Flujo de una semana

1. **Domingo, desde las 22:00:** la primera corrida de la nube ve que falta la rutina y la genera (`respaldo_semanal.py`):
   1. `exportar_local.py` baja tus datos;
   2. `planificar.main()` calcula la semana y la sube (`actualizar_plan.php`);
   3. sube las metas de nutrición y el menú;
   4. manda los avisos push "rutina lista", "tu semana de nutrición" y "lo que vio tu reloj".
2. **Durante la semana:** la app trae la rutina del día y registra series y encuesta. Sin red, todo queda en cola y se reenvía.
3. **Cada hora:** la nube refresca los datos, aplica el ajuste aceptado en el check-in de Nutri, pasa el peso del reloj a Nutri y, de 18:00 a 21:59, manda el recordatorio si toca.
4. **Si la nube falla,** la laptop genera la rutina el domingo a las 23:30 o al encenderse.

La config del motor (`config_usuario.json`) vive también en la base. La nube y la laptop la sincronizan y mezclan campo por campo (`config_nube.py`).

### Autenticación

- **Una clave por persona:** la app la pide una vez, la guarda en el teléfono y la manda en `X-API-Token`. No va dentro de la app publicada.
- **El sitio viejo (InfinityFree)** quedó congelado. Su API en PHP sigue en `infinityfree/api/` porque la prueba de contrato compara el Worker contra ella.

### Stack

| Capa | Tecnologías |
|---|---|
| App | Angular 20 (standalone + signals), TypeScript, RxJS, service worker propio, IndexedDB, Web Push |
| API | Cloudflare Workers (JavaScript) y D1 (SQLite) |
| Motor y dashboard | Python 3.11+ (en la nube 3.12), pandas, numpy, requests, pycryptodome, Dash, Plotly, pywebpush |
| Ejecución del motor | GitHub Actions (`motor-nube.yml`) + Google Apps Script como despertador |
| Pruebas y despliegue | GitHub Actions (`desplegar.yml`, `personas.yml`) + `wrangler` |

---

## 3. Limitaciones y decisiones de diseño

### Hosting gratuito (Cloudflare)

- **Límites del plan gratis:** 100 mil visitas a la API al día y 500 MB por base, muy por encima de lo que usan dos personas.
- **Regresar la base:** D1 permite volver a cualquier momento de los últimos 7 días. Además, la laptop guarda una copia semanal de cada perfil (`persona.py respaldar`).
- **La semana en una visita:** `get_semana` trae los 7 días y el orden juntos (antes eran 8 llamadas).

### Seguridad (estado actual)

- **Sin cuentas: una clave larga por persona.** Quien la tenga ve esos datos, así que se comparte solo con su dueño. La de un perfil da `401` en el otro.
- **Desde el teléfono solo se cambia lo inofensivo:** `guardar_ajustes` acepta minutos, presupuesto y cuántos comen, con límites. Cuidados de salud, calorías y peso solo se cambian desde la laptop.
- **El token viejo de InfinityFree es público** (quedó en el historial de git). Ya no abre nada de Cloudflare, pero sí la API vieja mientras siga en línea.
- **El dashboard no pide contraseña.** Hoy solo abre en la laptop (`127.0.0.1`). Cuando esté en línea en la VM, cualquiera con el enlace ve los datos: decisión del usuario.
- **El repo es público, y los registros de GitHub Actions también.** Lo que corre en `motor-nube.yml` no puede imprimir datos del usuario: `nube.py` manda la salida del motor a un archivo del runner y solo publica "OK" o el tipo de error (nunca el mensaje). El `.env` va en el secreto `MOTOR_ENV`.
- **Datos de salud:** la exportación de Salud se lee en el teléfono y solo suben totales por día. Nunca se escriben en el repo, tampoco en la documentación: las pruebas usan datos sintéticos y los CSV del reloj están en `.gitignore`.

### Decisiones a propósito

- **Proteína por porciones, no conteo de calorías al gramo:** es lo que la gente sostiene. Las calorías se ajustan con la báscula.
- **Valores nutrimentales y precios aproximados:** USDA y tablas mexicanas para nutrimentos; Profeco 2026 donde hay dato y estimado (editable) donde no.
- **Sin escáner de código de barras:** Safari en iOS no tiene `BarcodeDetector` en apps web.
- **Sin precios automáticos de Profeco:** sus datos abiertos se quedaron en 2018.
- **Apple Health sin app nativa:** no hay lectura automática (iOS no deja), así que la exportación es manual cada 1–2 semanas y la app lee el `.zip` en el teléfono ([guía](docs/RELOJ_AMAZFIT.md)). Apple Watch como app y las Live Activities siguen fuera: requieren app nativa.
- **iPhone (iOS 26) y la barra de abajo:** tras cerrar el teclado, WebKit dejaba la barra fija anclada a media pantalla, moviéndose con el contenido. Con la app instalada, el que se desplaza es el `body` y no la página (`html.app-inicio`), así que la página nunca queda "corrida". Además, `repararViewport` actúa si la barra quedó despegada del borde, con una segunda pasada cuando termina de bajar el teclado. No se pudo probar en un iPhone real; si vuelve, la siguiente idea es dejar la barra en el flujo (flex) en vez de `position: fixed`.
- **Mover días no rehace el menú:** la comida quizá ya está cocinada. Cambia la meta de kcal de cada día y la diferencia va en carbohidratos.
- **El RPE sigue siendo obligatorio en la base.** En los ejercicios donde la app no lo pregunta (abdomen, caminatas con carga, isométricos) guarda 8, y el motor lo ignora (`entrenador.ejercicios_sin_rpe`).
- **Rehacer el menú a media semana conserva tus recetas** y cambia las porciones, aunque alguna cena quede con unos gramos menos de proteína: el súper ya está comprado.
- **Otra persona = otra copia completa** (`docs/NUEVO_USUARIO.md`), no multiusuario.

---

## 4. Instalación y configuración

### 4.1 Sitio y base (Cloudflare)

`Nuevo usuario.bat` crea el sitio, la base y la clave de una persona y publica sus dos apps. Guía: [`docs/NUEVO_USUARIO.md`](docs/NUEVO_USUARIO.md).

Para probarlo en esta computadora sin tocar nada real: `servidor/armar_persona.sh http://127.0.0.1:4321/api` en una copia de la carpeta y `cloudflare/tests/servidor.mjs`.

### 4.2 App

```powershell
cd app
npm ci
npm start                  # http://localhost:4200   (modo demo: ?demo=1)
npx ng build               # dist/gym-rutinas/browser/
```

`src/environments/environment.ts` define:

| Variable | Contenido |
|---|---|
| `apiBaseUrl` | La API |
| `apiToken` | Vacío en lo publicado: la app pide la clave |
| `vapidPublica` | La clave pública de los avisos push |
| `demoApi` | La API de la demo (vive en la VM; sin ella, la app usa el ejemplo que lleva adentro) |

### 4.3 Motor y dashboard

```powershell
cd python-engine
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

`.env` (plantilla: `.env.example`):

| Variable | Contenido |
|---|---|
| `API_BASE_URL`, `API_TOKEN` | Tu API en Cloudflare y tu clave |
| `NUTRI_API_BASE_URL`, `NUTRI_API_TOKEN` | La API de Nutri. Sin ellas, la comida se guarda en la de entreno |
| `MES_INICIO` | Lunes de la S1 del mesociclo, por ejemplo `2026-11-23`. Si lo reinicias desde el dashboard, manda `mes_inicio` de la config |
| `VAPID_PRIVADA`, `VAPID_PUBLICA` | Claves de los avisos push (la pública va también en la app) |
| `SEMANA_SIGUIENTE` | Opcional: forzar la semana que se genera |
| `DRY_RUN=1` | Opcional: calcula sin subir |

`config_usuario.json` lo escribe el dashboard (pestaña Configuración). Contiene:

- **Entreno:** enfoque, split, prioridades, peso, duración, equipo excluido, deporte, mancuernas, máquinas asistidas y tema.
- **Casa y cardio:** `ligas_lb` (tus tubos en lb), `incluir_ligas`, `sin_estacion_gym` (sin barra fija, paralelas ni discos) `cardio_modo` (`auto`, `carrera_cuerda` o `maquinas`) `cardio_nivel` (de dónde parte la carrera sin registros: `empezando`, `medio` o `corredor`) y `cardio_objetivo` (`general` o `velocidad_resistencia`, que agrega sprints por etapas).
- **Cambios programados:** `cambios_programados` (lista de `{id, desde, hasta, config}`) y `config_anterior` (lo que había antes del cambio). El cambio se guarda el día que entra, en la corrida diaria. Se pospone o se cancela desde la pestaña Configuración.
- **Nutrición:** ajuste de kcal y su fecha, alimentos excluidos, suplementos en el menú, presupuesto, adultos y niños, dieta, énfasis, estrategia, sobras, tiendas, refri (`menu_refrigerador`) y comidas libres (`menu_comidas_libres`, por ejemplo `"6:cena"`).
- **Avisos:** `recordatorio_hora` (18 por defecto) y la marca del último enviado.

Al guardar, el dashboard la sube también a la base para que la use la nube.

Comandos:

```powershell
python dashboard.py               # http://127.0.0.1:8050  (o GymTracker.bat)
python planificar.py              # calcula y sube la semana
python planificar.py --tramo-cambio 2026-12-21   # semana en curso: sube solo los dias de un cambio a media semana
python menu.py                    # imprime el menú de la semana
python exportar_local.py          # baja historial y demás CSV
```

### 4.4 La nube

1. En GitHub, secreto **`MOTOR_ENV`** con el contenido completo de `python-engine/.env`.
2. Abre el dashboard en la laptop: sube tu config a la base.
3. Crea el despertador en Google Apps Script con `servidor/despertador_google.gs`, un token fino de GitHub (solo este repo, permiso *Actions: Read and write*) en la propiedad `GITHUB_TOKEN`, y un activador de `pedirMotor` cada hora.
4. Prueba: Actions → Motor en la nube → Run workflow → `prueba`.

Cómo operarla y qué hacer si falla: [`docs/MOTOR_EN_LA_NUBE.md`](docs/MOTOR_EN_LA_NUBE.md). La VM de Azure está en pausa: [`docs/VM_AZURE.md`](docs/VM_AZURE.md).

---

## 5. Estructura del repositorio

```
gym/
├── app/                           las dos apps (Angular)
│   ├── src/app/                   app de entreno (sección 6)
│   ├── nutri/                     app de nutrición; reutiliza la lógica de src/app
│   ├── public/sw.js               service worker
│   └── tests/                     pruebas en TypeScript
├── infinityfree/                  API PHP (sección 8), .htaccess y schema.sql (sección 9)
├── cloudflare/                    API equivalente para copias en Cloudflare Workers + D1 (`worker.mjs`, `esquema.sql` y `tests/contrato.mjs`)
├── python-engine/                 motor, nutrición, menú y dashboard (sección 7)
│   └── tests/                     7 suites (sección 10)
├── servidor/                      despertador, scripts de despliegue y los de la VM
├── instancias/                    copias para otras personas (hoy, ninguna)
├── docs/                          guías, evidencia y PDF
│   └── fuente/                    el programa que genera el PDF de los motores
├── .github/workflows/
│   ├── motor-nube.yml             corre el motor
│   ├── desplegar.yml              prueba y verifica compilación
│   ├── personas.yml               ensaya y publica copias en Cloudflare
│   └── motor-personas.yml         corre el motor de las copias en Cloudflare
├── GymTracker.bat                 abre el dashboard (el .vbs, sin ventana negra)
├── Crear acceso directo en escritorio.bat
├── Construir app para subir.bat   despliegue a mano, si falla el CI
├── Migrar principal.bat           migra el perfil principal a Cloudflare Workers + D1
└── Nuevo usuario.bat              copia para otra persona (Cloudflare, sin la VM)
```

`npm run pack`, en la raíz, junta el repo en un solo archivo con repomix.

No se versionan:

- **Secretos:** `.env`, `infinityfree/api/config.php`, `NUTRI_TOKEN.txt` e `instancias/*/`.
- **Tus datos:** `config_usuario.json`, `.config_sincronizada`, los `.csv` de `python-engine/`, `menu_semana.json`, `precios_alimentos.json`, `no_me_gusta.json` y `backups/`.
- **Lo que se genera:** `deploy/`, `deploy-nutri/`, `deploy-persona/`, `node_modules/`, `.venv/` y los `.log`.

---

## 6. Módulos de la app (Angular)

| Archivo | Qué hace |
|---|---|
| `app.component.ts/.html` | Secciones de la app: **Hoy**, **Semana**, **Entreno** y **Perfil** (la comida es Nutri). El entreno muestra las tarjetas con la serie actual en grande, "¿Cómo te sientes hoy?", tiempo disponible, calentamiento, cambio de ejercicio, cronómetro, resumen y encuesta. Guarda el entreno en curso y lo restaura si la app se cierra. El gesto de "atrás" regresa a Hoy. Con la app instalada, el que se desplaza es el `body` (arreglo de la barra en iOS 26, sección 3). |
| `inicio.component.ts` | **Hoy:** qué toca, la semana en íconos, la comida que sigue según la hora y la proteína. Un solo botón importante. |
| `perfil.component.ts` | **Perfil:** fondo oscuro, un ejercicio a la vez, avisos, presupuesto, cuántos comen, minutos y "Quiero otro menú". |
| `ritmo.ts` / `ritmo.component.ts` | Guía de ritmo por serie: fuerza 2 s soltando el aire, pausa 1 s, regreso 3 s tomando aire. Cuenta las repeticiones. |
| `guia-ejercicio.ts` / `guia.component.ts` | "¿Cómo se hace?": movimiento, tres pasos y el error a evitar (planes suaves). Imágenes y créditos en `public/guia/`. |
| `salud.ts` | Lee en el teléfono el `.zip` de "Exportar todos los datos de salud" (streaming con `DecompressionStream`, línea por línea) y lo resume por día: sueño, pulso nocturno (percentil 10 dentro de los tramos dormido), pulso en reposo, HRV, pasos (la fuente con más) y peso, más los entrenos. Pruebas en `app/tests/salud.test.ts` con un `.zip` sintético. |
| `rutina-api.service.ts` | Cliente HTTP de la API (sección 8). Interfaces de rutina, historial, encuesta, nutrición y menú. |
| `almacen.ts` | Almacén durable en IndexedDB, con localStorage como respaldo y memoria en demo: entreno en curso, colas de envío, proteína del día. |
| `entreno-data.ts` | Conocimiento del front: qué campos lleva cada ejercicio (`medidaDe`), músculos, alternativas, descansos y calentamiento. |
| `catalogo.generado.ts` | Catálogo de ejercicios del motor (lo genera `exportar_catalogo.py`; una prueba exige que esté al día). |
| `muscle-map.component.ts` | Mapa muscular en SVG. |
| `acentos.ts` | Pipe que pone acentos a los nombres que vienen del motor. |
| `nutricion.ts` | `NutricionService`. Proteína del día por porciones (17 de casa y 20 de "Comí fuera"), meta del motor, creatina con racha, "Lo comí" del menú, menú de la semana, elección de comidas y "ya tengo en casa", peso de hoy (y cintura) con su tendencia. Guardado offline con reenvío. |
| `semana-plan.ts` | Funciones puras del acomodo de la semana: carga por músculo de cada sesión (series; el básquet = gemelos, cuádriceps y glúteos; los sprints = isquios y el resto de la pierna), choque de recuperación (72 h músculos grandes, 48 h los demás, doble si es al día siguiente), y `acomodar`, que prueba todos los órdenes de los días de gym libres y se queda con el que menos choca, sin poner una sesión de gym en un día de casa. `avisosDelDia`: en rojo solo un músculo grande sin 48 h; uno chico, en gris. Pruebas en `app/tests/semana-plan.test.ts`. |
| `accesorios.ts` | Funciones puras: al mover un día, pasa aislamientos de una sesión a otra para que un músculo no se repita sin descansar (sin quitar series ni tocar básicos, cardio, superseries o lo ya entrenado), recupera el plan original y dice qué filas cambiar en el servidor. Pruebas en `app/tests/accesorios.test.ts`. |
| `acceso.ts`, `acceso.component.ts` | Pantalla de entrada por clave cuando el bundle no lleva `environment.apiToken` (copias para otras personas). Normaliza mayúsculas, acentos y espacios, la guarda en el teléfono y la vuelve a pedir si el servidor responde `401`. |
| `sesion-hoy.ts` | Funciones puras de lo que se ajusta hoy sin tocar el plan: sesión de 30 o 45 min (`sesionCorta`), día suave, tramos extra de Rest-Pause y Drop Set, y ejercicios con lastre. |
| `intervalos.ts` / `cronometro.component.ts` | Cronómetro de cardio: arma las fases desde la nota del motor ("Rondas 5 x 60/120 s", la escribe `cardio.py`) y las muestra a pantalla completa. |
| `horario.ts` | Días movidos: valida el orden `[s1..s7]` y dice qué toca y cuántas kcal van cada día (`diaReal`). |
| `menu-semana.ts` | Funciones puras que rehacen en el teléfono la lista del súper (por hogar) y la cocina por adelantado según las comidas elegidas, y el texto para compartir la lista. |
| `proteina.component.ts` | Panel **Comida** con dos vistas: Proteína (barra, porciones, creatina, comí fuera) y Menú (resumen, días, cambiar, lo comí, cocina, lista). |
| `demo.ts` / `demo.generado.ts` | Modo demo (5 toques al logo o `?demo=1`). Usa una API falsa que pide escenarios al motor de la VM; si no responde en 30 s, usa el ejemplo que lleva adentro. Almacén en memoria: nada real se lee ni se escribe. |

Nutri (`app/nutri/`) tiene sus pantallas (`hoy`, `agregar`, `progreso`, `checkin`, `bienvenida`) y sus estilos, y usa `nutricion.ts`, `menu-semana.ts` y `proteina.component.ts` de la app de entreno.

---

## 7. Módulos del motor y del dashboard (Python)

### Entreno

| Módulo | Qué hace |
|---|---|
| `ejercicios_db.py` | 158 ejercicios (53 con liga) con patrón, músculo, equipo, bloque y estímulo por submúsculo. `SOLO_CASA` y las ligas nunca entran a un plan de gym. |
| `enfoques.py` | 6 enfoques (reps, técnicas, macros en g/kg, tendencia de peso objetivo) y 4 splits. |
| `generador.py` | Arma el plan: ganancia marginal por submúsculo, topes por región, bisagras axiales, rotación, deporte y duración. |
| `planificar.py` | Motor semanal: semana del mesociclo (por semanas entrenadas; tras una pausa vuelve a S1), recorte por tiempo según volumen y prioridades y relleno del tiempo que sobra, descargas (rendimiento, bienestar), reingreso tras pausas (todas las series, carga −10 % y −5 %), progresión por ejercicio, redondeo a pesos reales, preferencias y encuesta. Sube el plan, la meta de nutrición y el menú. Incluye helpers de API y antibot. |
| `entrenador.py` | `ModeloFuerza`: e1RM por ejercicio con RPE, tendencia, desentrenamiento y calibración. Con lastre cuenta tu cuerpo más el disco; un Rest-Pause sumado no infla el 1RM. |
| `feedback.py` | Encuesta por músculo, dolor, días malos y preferencias "Usar siempre". |
| `reloj.py` | El reloj (Amazfit → Zepp → Apple Salud): noches malas, pulso (nocturno o en reposo) y HRV contra tu base para la recuperación, ritmo real de la sesión para el recorte y el relleno, entrenos de fuerza sin anotar, deporte, pasos para el check-in y peso de Zepp a Nutri. La app lee el .zip de Salud en el teléfono (`app/src/app/salud.ts`) y solo sube totales por día. |
| `volumen.py` | Series efectivas por músculo (las indirectas cuentan la mitad) contra MEV/MAV/MRV. Una serie final de Rest-Pause o Drop Set cuenta 1.5. |
| `simulador.py` | Atleta virtual: 9 perfiles para medir al motor como entrenador. |
| `aprendizaje.py` | Cuántas series te funcionan a ti: repasa tus ciclos completos (sin guardar nada) y decide ±2 series por músculo con tu encuesta. La fuerza, comparada contra tus demás músculos para descontar la fatiga, solo frena. |
| `cardio.py` | Minutos y rondas de carrera y cuerda por semana, según lo que ya registraste (máximo +10 % sobre tu trote más largo de 30 días). Con el objetivo de velocidad, también las etapas de los sprints. |
| `prueba_ligas.py` | Compara la S1 y la S4 con el mismo tubo; la tabla sale en el dashboard, pestaña Volumen. |
| `config_usuario.py` | `config_usuario.json` con sus valores por defecto. `mes_inicio` es el reinicio del mesociclo desde el dashboard y manda sobre `MES_INICIO`. Cambios por fecha: `config_para_fecha`, `aplicar_cambios_vencidos` y `vista` (planear una semana con su config sin escribirla). `cardio_de_carrera` es la regla única del cardio de carrera. |

### Nutrición

| Módulo | Qué hace |
|---|---|
| `nutricion.py` | Metas (proteína y kcal), tendencia de peso, gasto real (`estimar_tdee`), calorías adaptativas (`evaluar`), kcal por tipo de día (MET del Compendium), adherencia de 7 días, resumen semanal para el push, y subida y descarga con la API. |
| `alimentos_mx.py` | 108 alimentos: nutrimentos, fibra, hierro, calcio, grasa saturada, sodio, precio de las tiendas que usas, unidades legibles y meses de temporada. Tus precios van en `precios_alimentos.json`. |
| `recetas_mx.py` / `pasos_mx.py` | El recetario: 1,438 recetas (292 desayunos, 606 comidas, 367 cenas y 173 colaciones). Aquí están las 339 originales y se juntan con las variaciones. |
| `variantes_mx.py` y `variantes_{desayuno,comida,cena,colacion}.py` | 1,099 variaciones de platillos de diario, escritas por piezas (guiso, salsa, verdura, con qué se sirve). Las combinaciones se eligen a mano: si no está en la lista, no sale. |
| `platillos.py` | Reconoce a qué platillo pertenece cada receta (tacos, crema, guiso en salsa verde…) y qué tanto se parecen dos. Lo usan la rotación, los favoritos y los filtros del recetario. |
| `productos_mx.py` | Productos reales y precios por tienda (Profeco, Central de Abasto, tiendas en línea), para la lista del súper con paquetes enteros. |
| `menu.py` | Generador del menú semanal (sección 7.1). |

### Servidor, datos y demo

| Módulo | Qué hace |
|---|---|
| `dashboard.py` | Dash/Plotly con 11 pestañas: Resumen, Progresión, Récords, Fatiga, Volumen, Peso corporal, Menú, Logbook, Configuración, Plan semana, Mesociclo. Al abrirlo y al guardar, sincroniza la config con MySQL. Modo demo por cookie y API pública de la demo (`/demo`, `/demo/salir`, `/demo/api/opciones`, `/demo/api/escenario`). |
| `exportar_local.py` | Baja historial, encuesta, preferencias, nutrición y reloj a CSV, con respaldos fechados en `backups/`. Aplica el check-in de Nutri pasa el peso del reloj a Nutri y le copia los días que moviste. |
| `nube.py` | El motor en GitHub Actions: `auto` (todo lo pendiente; lo que corre el programador), `semanal`, `datos`, `recordatorio` y `prueba` (antibot, token y config). No imprime datos del usuario: la salida va a un archivo del runner y solo publica "OK" o el tipo de error. |
| `config_nube.py` | `config_usuario.json` también en la base. Si la laptop y la nube cambiaron algo, las mezcla campo por campo con la última versión en común (`.config_sincronizada`). |
| `respaldo_semanal.py` / `motor_semanal.py` | Generan la semana solo si falta (nube, laptop o a mano) y sincronizan la config. |
| `avisos.py` / `recordatorio.py` | Web Push (VAPID): rutina lista, revisión semanal de nutrición, lo que vio el reloj y el recordatorio de las 6 pm. |
| `demo_motor.py` / `exportar_demo.py` / `exportar_catalogo.py` / `exportar_recetario.py` | Escenarios de la demo (cualquier enfoque y split), respaldo de demo, catálogo de ejercicios y recetario para la app. |

### 7.1 Cómo se arma el menú (`menu.py`)

1. **Combinaciones:** de las 290–600 recetas de cada comida fuerte, cada día entran 18 (y 24 de las 173 colaciones): tus ❤️ y lo que se les parece, algunas de las baratas, de las llenadoras, de las que más proteína tienen y de las que mejor cumplen la dieta, y el resto de una muestra al azar de la que se quedan las que aprovechan lo ya comprado. Nunca entran más de 3 del mismo platillo. Prueba desayuno × comida × cena × porción (0.75–2.5×) × colación, ~1.1 millones, con numpy (~1 s el menú; hasta 10 s si hay que apretar el presupuesto).
   - **Dieta:** cambia ingredientes (DASH: leche descremada, arroz y pasta integrales, res magra, pechuga, panela; mediterránea: aceite de oliva, res magra) y pone reglas. Las otras dietas están en `menu.DIETAS`, con su fuente. DASH: sodio ≤ 2,300/1,500 mg al día, grasa saturada ≤ 7 % de las kcal, ≥ 600 g de verdura y fruta, 2-3 lácteos y carne roja ≤ 2/semana. Mediterránea: saturada ≤ 9 %, ≥ 500 g de verdura y fruta, pescado ≥ 2/semana y carne roja ≤ 1/semana. `menu["dieta"]["cumple"]` compara cada regla con lo que trae el menú.
   - **Énfasis:** "más proteína" pide el tope del rango de proteína del enfoque; "más carbohidratos" el tope del rango de carbos (g/kg × peso). Las kcal no cambian.
2. **Elección:** entre las que quedan a ±5 % de las kcal del día y llegan a la proteína mínima, se queda con la que mejor equilibra **precio y variedad** (el precio pesa `PESO_COSTO`). Revisa los 600 mejores candidatos con las cantidades ya redondeadas (huevos y tortillas enteros).
3. **Variedad:**
   - la comida se cocina para 2 días: la del lunes es también la del martes, y así miércoles-jueves y viernes-sábado;
   - cada semana se cocina pollo hasta 2 veces, y res, cerdo, pescado y una sin carne, una vez cada una;
   - **memoria** (`recientes`): el menú guarda lo que comiste las 8 semanas pasadas. Lo de las últimas 4 a 8 semanas ni entra mientras haya de dónde escoger (si el presupuesto aprieta, 2 a 4); lo más viejo cuesta de $11 a $2 virtuales. En una simulación de 5 semanas, 0 platillos repetidos de una semana a la siguiente (antes, 62 % de los desayunos);
   - **mismo platillo** en la semana (tres cremas, cuatro tacos): $8 virtuales por cada vez, y el mismo día tampoco;
   - **temporada** (`alimentos_mx.TEMPORADA`): el mango no sale en enero;
   - **carnes procesadas** con tope semanal: salchicha 1, chorizo 2, jamón 4;
   - ninguna receta dos veces en la semana (las sobras no cuentan);
   - comida y cena sin la misma proteína;
   - como máximo 4 huevos al día.
   - **Sal en DASH:** el límite de sodio es de todo el día, y la mayor parte viene de la sal. A los alimentos les toca el límite menos la sal de cocinar: ≤ 1,500 mg con 2 g de sal (⅓ de cucharadita) para 2,300, y ≤ 1,200 mg con 0.75 g para 1,500. Cada día dice cuánta sal cabe (`sal_g`).
   - **Aprovechar lo que ya abriste:** cada ingrediente nuevo cuesta $2 virtuales más lo que se echaría a perder del paquete si lo usas una sola vez (`costo_de_abrir`). Así la lechuga o el yogur griego salen en varias comidas de la misma semana.
   - **Estrategia (`menu_estrategia`, "auto" por defecto):** "músculo" pide ≥ 0.4 g/kg de proteína en desayuno, comida y cena y una colación con ≥ 0.24 g/kg (tope 20 g): 4 tomas. "Saciedad" pide la misma proteína por comida, fibra ≥ 14 g/1,000 kcal, ≥ 500 g de verdura y fruta y grasa ≤ 30 %. "auto": definición → saciedad; el resto → músculo. Se combina con cualquier dieta y énfasis; "Cambiar" respeta la proteína por comida.
   - **Favoritos ❤️** (app, recetario o dashboard; copia local en `favoritos.json`): $30 virtuales de descuento ($12 si ya salieron la semana pasada), hasta 3 desayunos, 2 comidas, 3 cenas y 3 colaciones por semana. Lo **parecido** a un favorito (`platillos.parecido`: mismo platillo, misma proteína e ingredientes en común, desde 0.5) también tiene descuento y el menú dice a cuál se parece.
   - **No me gusta:** las recetas y alimentos marcados (app 👎, dashboard) no salen ni en el menú ni en "Cambiar". Copia local en `no_me_gusta.json`; `generar_y_publicar` la actualiza desde MySQL antes de generar.
4. **Etapas de respaldo:** dieta completa con énfasis → más holgura → dieta básica (sodio, saturada, verdura mínima) → sin énfasis → sin dieta → sin proteína → sin variedad; nunca el huevo. Cada cosa que se suelta se avisa. Con exclusiones fuertes hay menú en vez de error.
5. **Refri (`menu_refrigerador`):** cada ingrediente que ya tienes abierto da $14 virtuales de premio a la receta que lo usa y no cuenta como ingrediente nuevo.
6. **Comidas libres (`menu_comidas_libres`, una por día):** reserva ~40 % de las kcal de ese día (de 550 a 950), ajusta las demás comidas y no agrega nada a la lista. Con DASH avisa que su sodio no entra en la cuenta.
7. **Menú rehecho a media semana** (aceptaste un ajuste de kcal): parte de las recetas que ya tenías (`conservar`), con porciones a medio paso para cuadrar las kcal nuevas y 2 % de holgura en la proteína del día (3 g menos no valen otra compra). Se conservan 80 % o más.
8. **Presupuesto (`menu_presupuesto`):** se compara con lo que de verdad gastas (`gasto_real`: lo que pagas en la caja menos lo que te queda en la despensa), con los precios de tus tiendas. Si no cabe, primero cambia comidas del mismo menú por otras de sus opciones, de una en una, buscando la que más baja ese gasto (casi siempre la que aprovecha algo ya comprado: `_abaratar`); luego genera otros con más peso en el precio, después deja volver lo que comiste hace un mes, y solo al final permite repetir en la misma semana. En 48 semanas simuladas con tope de $600 cupieron todas: 47 con 25 platillos distintos (una con 18) y ninguno de la semana anterior. Si aun así no cabe, avisa lo más barato que salió.
9. **Despensa que pasa de una semana a otra:** el menú guarda cuánto te va a quedar (`despensa_g`): lo que dura un mes o más sigue ahí, y la papa, la cebolla, el queso o la leche abierta pasan solo a la semana siguiente. Lo que alcanza viene palomeado en la lista y el generador prefiere recetas que lo usan. Lo que sobra siempre es de un paquete abierto: `productos_mx.DURA_SEMANAS` cuenta eso, y lo de `AL_CONGELADOR` (carne cruda, pan, una lata abierta) solo pasa si lo congelas, así que la lista lo dice. Las claras van por pieza, de huevos frescos: el envase abierto dura 3 días y no se congela (USDA). En la caja, la primera semana cuesta más (se compra la despensa): con tope de $600, entre $830 y $885, y desde la quinta ~$625 en promedio.
10. **Hogar:** la lista y la cocina se multiplican por adultos + 0.6 × niños.
11. **El JSON resultante** (~310 KB) incluye:
   - días con comidas y sus alternativas (6 por comida y 12 por colación, surtidas y distintas cada día);
   - `recientes`, `despensa_g`, `favoritos` y `variedad` (cuántos platillos trae y cuántos son nuevos);
   - lista del súper;
   - cocina por adelantado (domingo y miércoles);
   - ficha de cada alimento, para que la app rehaga las cuentas;
   - promedios de fibra, hierro, calcio, sodio, % de grasa saturada y verdura/fruta;
   - la dieta, el énfasis y el cumplimiento de cada regla;
   - avisos.

---

## 8. API

**Base:** `https://TU-SITIO/api`. La sirve `cloudflare/worker.mjs`; los nombres terminan en `.php` por compatibilidad con la versión anterior.

- **Autenticación:** `X-API-Token: <token>`, o `?token=` en GET.
- **Formato:** JSON, salvo `exportar_csv.php`.
- **Errores:**
  - `401` token inválido;
  - `400` datos inválidos, con `{"ok": false, "error": "…"}`;
  - `500` error al guardar;
  - `204` preflight CORS.
- **Tablas:** las marcadas con *(auto)* se crean solas la primera vez.

### Entreno

| Endpoint | Método | Entrada | Respuesta |
|---|---|---|---|
| `get_rutina_hoy.php` | GET | `fecha` (YYYY-MM-DD, opcional; hoy) | `{ok, fecha, semana_inicio, dia_semana, rutina: [{id, nombre_dia, bloque, orden, ejercicio, tecnica, series_objetivo, reps_min, reps_max, descanso_seg, peso_sugerido, notas}]}`. Es el plan más reciente con `semana_inicio` ≤ esa semana. |
| `get_historial.php` | GET | `dias` (1–90, defecto 30) | `{ok, dias, series: [{fecha_entreno, ejercicio, tecnica, numero_serie, peso_kg, repeticiones, rpe}]}`, más recientes primero. |
| `guardar_entreno.php` | POST | `{fecha_entreno, items: [{plan_id?, ejercicio, tecnica, numero_serie, peso_kg, repeticiones, rpe (1–10), notas?}]}` | `{ok, inserted}`. Un `plan_id` que ya no existe se guarda sin enlace en vez de tumbar el guardado. |
| `renombrar_ejercicio.php` | POST | `{fecha_entreno, de, a}` | Corrige solo el nombre de un ejercicio ya registrado ese día (peso, reps, notas y enlace al plan no cambian): `{ok, renombradas}` |
| `actualizar_plan.php` | POST | `{semana_inicio, rutina: [filas del plan], solo_dias?: [6, 7]}` | Reemplaza la semana completa (DELETE + INSERT) o, con `solo_dias`, solo esos días; los demás conservan sus id: `{ok, procesados, semana_inicio, solo_dias}` |
| `exportar_csv.php` | GET | — | CSV del historial unido al plan: `id, fecha_entreno, ejercicio, tecnica, numero_serie, peso_kg, reps_hechas, rpe, tonelaje_serie, semana_inicio, dia_semana, nombre_dia, bloque, series_objetivo, reps_min, reps_max, peso_sugerido` |
| `get_notas.php` | GET | — | `{ok, notas: [{ejercicio, notas, fecha_entreno}]}`: la última nota por ejercicio de los últimos 180 días |

### Encuesta, preferencias y avisos

| Endpoint | Método | Entrada | Respuesta |
|---|---|---|---|
| `guardar_feedback.php` | POST | `{fecha, items: [{tipo, clave, bombeo?, carga?, agujetas?, dolor?}]}`, ver la tabla de abajo | `{ok, guardadas}`. Upsert por (fecha, tipo, clave): completar la misma fila en dos momentos no pisa lo previo. |
| `get_feedback.php` | GET | `dias` (1–730, defecto 42) | `{ok, dias, feedback: [...]}` |
| `guardar_preferencia.php` | POST | `{original, reemplazo}` o `{original, baja: true}` | `{ok}`. "Usar siempre" un reemplazo; con `baja` se vuelve al original. |
| `get_preferencias.php` | GET | — | `{ok, preferencias: [{original, reemplazo}]}` |
| `guardar_suscripcion.php` | POST | PushSubscription `{endpoint, keys: {p256dh, auth}}`, o `{endpoint, baja: true}` | `{ok}` |
| `get_suscripciones.php` | GET | — | `{ok, suscripciones: [{endpoint, p256dh, auth}]}` (lo usa `avisos.py`) |

Valores de `guardar_feedback.php`:

| `tipo` | `clave` | Campos (escala) |
|---|---|---|
| `musculo` | el músculo | `bombeo` y `carga` (1–3), `agujetas` (1–3) |
| `ejercicio` | el ejercicio | `dolor` (0/1) |
| `dia` | `energia` o `sueno` | el valor 1–3 va en `carga` |

### Nutrición

| Endpoint | Método | Entrada | Respuesta |
|---|---|---|---|
| `guardar_proteina.php` | POST | `{fecha, proteina_g (0–600), porciones: {id: cantidad}}`, ver la nota de abajo | `{ok}`. Guarda el **total** del día; reenviarlo no duplica. |
| `get_nutricion.php` | GET | `dias` (1–180, defecto 14) | `{ok, meta: {proteina_min, proteina_max, kcal, peso, enfoque, actualizado_en} \| null, dias: [{fecha, proteina_g, porciones}]}` |
| `guardar_meta_nutricion.php` | POST | `{proteina_min, proteina_max (20–500), kcal? (800–6000), peso?, enfoque?}` | `{ok}` (lo sube el motor) |
| `guardar_menu.php` | POST | `{semana_inicio, menu: {dias: [...], …}}`, hasta 700 KB | `{ok}` (lo sube el motor) |
| `get_menu.php` | GET | `fecha` (opcional; hoy) | `{ok, menu \| null}`: el menú más reciente que empezó en las 2 semanas previas a `fecha` |
| `guardar_no_me_gusta.php` | POST | `{tipo: receta \| alimento, id ([a-z0-9_], hasta 60), baja?}` | `{ok}`. Marca o quita un "no me gusta" (la app con 👎, el dashboard); marcarlo dos veces no duplica. |
| `get_no_me_gusta.php` | GET | — | `{ok, recetas: [...], alimentos: [...]}` (lo baja `menu.py` antes de generar) |
| `guardar_favorito.php` | POST | `{id ([a-z0-9_], hasta 60), baja?}` | `{ok}`. Marca o quita un ❤️. Un favorito deja de estar en "no me gusta", y al revés. |
| `get_favoritos.php` | GET | — | `{ok, recetas: [...]}` (la app al abrir el menú y `menu.py` antes de generar) |
| `guardar_peso.php` | POST | `{fecha, peso (30–250), cintura? (40–200)}` | `{ok}`. Un pesaje por día (upsert); sin `cintura` conserva la que ya hubiera ese día. Lo usan la app y el dashboard. |
| `get_peso.php` | GET | `dias` (1–3650, defecto 60) | `{ok, pesos: [{fecha, peso, cintura \| null}]}`, del más viejo al más nuevo (la app y `exportar_local.py`) |
| `get_checkin.php` | GET | — | `{ok, evaluacion \| null, pendiente: {delta, pedido} \| null, actualizado_en}` (Nutri y el motor) |
| `guardar_checkin.php` | POST | `{evaluacion: {...}, aplicado?}` (≤ 20 KB) | `{ok}`. Lo sube el motor; con `aplicado` borra el ajuste pendiente. |
| `aplicar_ajuste.php` | POST | `{kcal_delta}` o `{cancelar: true}` | `{ok}`. Solo acepta el ajuste que sugirió el motor; `409` si ya no coincide. El motor lo aplica en su siguiente corrida. |

Estos endpoints también están en el sitio de Nutri, que es donde el motor los usa (`planificar.nutri_api_config`).

Reglas de `porciones` en `guardar_proteina.php`:

- **Ids:** `[a-z0-9_]{1,24}`, hasta 40 por día.
- **Cantidades:** 0–50 en las porciones normales.
- **Claves `menu_<tiempo>`** ("Lo comí"): guardan gramos, hasta 300.
- **`creatina`:** vale 1 cuando la tomaste.

### Reloj, horario y motor

| Endpoint | Método | Entrada | Respuesta |
|---|---|---|---|
| `get_horario.php` | GET | `semana_inicio` (cualquier día de la semana) | `{ok, semana_inicio, orden: [s1..s7] \| null, originales: [filas] \| null}`: la sesión del plan que toca cada día (`null` = el orden original) y los accesorios que cambiaron de sesión, como los puso el motor (`null` en Nutri, que no tiene plan) |
| `guardar_horario.php` | POST | `{semana_inicio, orden: [s1..s7]}` o `{semana_inicio, restaurar: true}`; opcional `cambios: [{id, dia, orden, nota}]` | `{ok, orden, aplicados}`. Solo acepta una permutación de 1..7. `cambios` trae **todos** los accesorios movidos de la semana: deshace los anteriores y aplica estos en la misma fila (`[]` = deshacer; sin el campo no toca el plan; una fila con series registradas no se mueve). Lo manda la app al mover un día; `exportar_local.espejar_horario` lo copia a Nutri. |
| `guardar_reloj.php` | POST | `{dias: [{fecha, sueno_min, pulso_noche, pulso_reposo, hrv, pasos, peso}], entrenos: [{inicio, fin, tipo, minutos, pulso_prom}]}` (≤ 400 de cada uno) | `{ok, dias, entrenos}`. Upsert por fecha y por (inicio, tipo); un dato que falte conserva el anterior. Lo manda la app al importar la exportación de Salud. |
| `get_reloj.php` | GET | `dias` (1–400, defecto 90) | `{ok, dias: [...], entrenos: [...]}`, del más viejo al más nuevo (`reloj.py` y `exportar_local.py`) |
| `get_config_motor.php` | GET | — | `{ok, config \| null, actualizado_en}`: la config del motor (`config_nube.py`) |
| `guardar_config_motor.php` | POST | `{config: {...}}` (objeto, ≤ 60 KB) | `{ok}`. Reemplaza la config completa; la sube `config_nube.py` cuando cambió. |
| `get_semana.php` | GET | `fecha` | `{ok, semana_inicio, dias: [7 listas], horario}`: lo mismo que 7 `get_rutina_hoy` y un `get_horario`. Solo en Cloudflare. |
| `guardar_ajustes.php` | POST | `{ajustes: {duracion_min, menu_presupuesto, menu_adultos, menu_ninos}, rehacer_menu}` | `{ok}`. Cambia solo esos campos y rechaza los demás. Con `rehacer_menu`, el motor arma otro menú en su siguiente hora, de mañana en adelante. Solo en Cloudflare. |

---

## 9. Modelo de datos (D1)

| Tabla | Contenido |
|---|---|
| `plan_rutina` | Plan semanal: una fila por ejercicio, técnica y orden de cada día. |
| `registro_series` | Cada serie real (peso, reps, RPE, notas). `tonelaje_serie` es una columna generada. Llave foránea al plan con `ON DELETE SET NULL`. |
| `sincronizaciones_plan` | Bitácora de cada subida de plan. |
| `feedback_sesion` *(auto)* | Encuesta: músculo, ejercicio, energía y sueño, únicos por (fecha, tipo, clave). |
| `preferencia_ejercicio` *(auto)* | "Usar siempre": `original` → `reemplazo`. |
| `push_suscripciones` *(auto)* | Suscripciones Web Push, únicas por hash del endpoint. |
| `nutricion_dia` *(auto)* | Proteína del día: `fecha` es la llave, con `proteina_g` y `porciones` (JSON). |
| `nutricion_meta` *(auto)* | Una sola fila (`id = 1`) con el rango de proteína, kcal, peso y enfoque. |
| `menu_semana` *(auto)* | Un menú por semana (`semana_inicio`, `datos` en JSON). |
| `menu_no_me_gusta` *(auto)* | Recetas o alimentos marcados "no me gusta": llave (`tipo`, `id`). |
| `menu_favoritos` *(auto)* | Recetas ❤️: `id` es la llave. |
| `peso_corporal` *(auto)* | Un pesaje por día: `fecha` es la llave, con `peso` y `cintura` (opcional). Fuente de las calorías adaptativas; el motor lo baja a `peso_corporal.csv`. |
| `nutricion_checkin` *(auto)* | Una sola fila (`id = 1`): la evaluación del check-in que sube el motor y el ajuste de kcal pedido desde la app. |
| `reloj_dias` *(auto)* | Un día por fila (`fecha`): `sueno_min`, `pulso_noche`, `pulso_reposo`, `hrv`, `pasos` y `peso`, ya resumidos en el teléfono. |
| `reloj_entrenos` *(auto)* | Entrenos del reloj: llave (`inicio`, `tipo`), con `fin`, `minutos` y `pulso_prom`. |
| `horario_semana` *(auto)* | Los días que moviste: `semana_inicio` (lunes) es la llave y `orden` un JSON `[s1..s7]`. Sin fila = la semana original. Está en las dos bases. |
| `plan_ajuste` *(auto)* | Accesorios que cambiaron de sesión: `plan_id` es la llave, con el `dia_semana`, `nombre_dia`, `orden` y `notas` que puso el motor. Si el motor vuelve a subir la semana, se borran con sus filas. Solo en GymTracker. |
| `config_motor` *(auto)* | Una sola fila (`id = 1`): `config_usuario.json` en JSON, para el motor en la nube. |

Todas están también en `infinityfree/schema.sql`.

---

## 10. Pruebas y despliegue

Cada push a `main` que toque `app/`, `infinityfree/`, `python-engine/` o `instancias/instancias.json` sigue estos pasos:

1. **Pruebas (7 suites de Python + pruebas de app, PHP y contrato Cloudflare).** Si una falla, no se sube nada.

   | Suite | Qué comprueba |
   |---|---|
   | `test_motor.py` | Las reglas del motor una por una (68 secciones): ciclo, cargas, lastre, volumen aprendido, volumen, prioridades, reingreso, nutrición, gasto real, reloj, horario, nube y sincronización de la config. |
   | `test_menu.py` | El menú: reglas DASH (con la sal de cocinar) y mediterránea, énfasis, estrategias (músculo, saciedad), recetario (1,000+ platillos, cada uno dentro de su rango de kcal, proteína y costo), memoria de semanas pasadas, favoritos y parecidos, temporada, precios de tus tiendas, "no me gusta", refri, comidas libres, menú rehecho a media semana y barrido de 156 perfiles en 3 procesos (`barrido_menu.py`). |
   | `test_funcional.py` | Dashboard y helpers, aislamiento del modo demo y su API, menú en demo, **selectores CSS duplicados** en `app/src/styles.css`. |
   | `test_plan_qa.py` | 35 criterios de calidad del plan. |
   | `test_barrido.py` | 23 040 semanas sin violar topes (4 procesos, ~2 min). |
   | `test_simulacion.py` | 9 atletas virtuales progresan con cargas realistas, y el motor descubre si uno necesita pocas o muchas series. |
   | `test_cuidados.py` | Perfiles con cuidados (`principiante`, `presion`, `espalda`, `apetito`): calorías Mifflin-St Jeor con piso, proteína sobre peso ajustado sin escalones, progresión de una placa, sin barra/peso muerto/fallo, menú mexicano bajo en sal y alertas de pérdida rápida. |
   | `app/tests/salud.test.ts` | Lector de la exportación de Salud con un `.zip` sintético: etapas de sueño sin contar doble, reloj contra teléfono, percentil del pulso, pasos sin sumar fuentes, libras a kg, entrenos, `export_cda.xml` ignorado y errores claros. |
   | `app/tests/semana-plan.test.ts` | Acomodo de la semana con la semana real del 19 oct 2026: nunca torso ni pierna dos días seguidos, no toca días pasados ni el deporte, no mueve nada si el plan ya estaba bien. Corre con esbuild + Node después de compilar. |
   | `app/tests/accesorios.test.ts` | Accesorios que siguen al día movido: el caso real del 22 dic 2026 y las 112 formas de mover un día en dos semanas (mismas series, nunca queda peor, equipo correcto y siempre reversible). |
   | `app/tests/recetario.test.ts` | El recetario que baja la app: buscar sin acentos, filtros, orden, cantidades legibles y favoritos marcados sin internet. |
   | `app/tests/cuidados.test.ts` | Entrada por clave (`acceso.ts`), calentamiento y reemplazos seguros en perfiles con cuidados, ausencia de series de aproximación en plan suave y recorte por tiempo sin superseries. |
   | `infinityfree/tests/favoritos.test.php` | Los endpoints de favoritos y "no me gusta" contra una base SQLite temporal: no duplica, un ❤️ quita el 👎 y al revés, rechaza ids raros. |
   | `infinityfree/tests/ajustes_plan.test.php` | El endpoint que mueve accesorios, contra una base SQLite en memoria: conserva los ids, vuelve al original, no acumula, no toca lo entrenado y rechaza entradas raras. |
   | `cloudflare/tests/contrato.mjs` | Compara las respuestas del Worker + D1 de Cloudflare contra la API PHP + MySQL (344 comprobaciones de contrato), y prueba aparte lo que solo existe en Cloudflare. |
   | `app/tests/sesion-hoy.test.ts` | Lo que se ajusta en el teléfono: sesión de 30 o 45 min con una semana real del motor, día suave, back-off contra 7 casos de `entrenador.py`, tramos extra, días movidos y elecciones del menú rehecho. |

2. **Build y verificación unificada:** `desplegar.yml` compila ambas apps (`ng build` y `ng build nutri`), corre las pruebas de TypeScript y PHP y verifica `servidor/armar_persona.sh`.
3. **InfinityFree (retirado):** las subidas por FTPS a InfinityFree quedaron desactivadas; los sitios anteriores quedan sin usar como respaldo congelado.
4. **Publicación en Cloudflare:** tanto el perfil principal (marcado con `"principal": true` en `instancias/instancias.json`) como las copias adicionales se publican en **Cloudflare Workers + D1** mediante `personas.yml` (GymTracker en `/` y Nutri en `/nutri/`). El motor del perfil principal corre en `motor-nube.yml` (se excluye de `motor-personas.yml` para no duplicarse).
5. **Migración inicial:** `Migrar principal.bat` (`python-engine/migrar_principal.py`) respalda ambas bases de InfinityFree, las importa y verifica en D1 y actualiza `MOTOR_ENV` y `.env`.

Secretos de GitHub:

| Secreto | Para qué |
|---|---|
| `MOTOR_ENV` | El `.env` del motor en la nube |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Cuenta de Cloudflare para publicar copias de otras personas |
| `MOTOR_ENV_<CLAVE>` | El `.env` (con su `API_TOKEN` y `API_BASE_URL`) de cada persona con su copia |

El motor en la nube es otro flujo (`motor-nube.yml`) y no publica nada. Al hacer push de `nube.py`, `config_nube.py` o el propio flujo, corre la tarea `prueba`.

**Revisión tras cada cambio:**

- las 6 suites en verde;
- el despliegue en verde;
- la página en vivo carga el bundle nuevo (comparar `main-*.js` con `index.html` del servidor);
- revisar en el navegador a 375 px la rutina, la barra de progreso, Hoy, un entreno completo hasta guardar, Semana, Perfil y Nutri;
- si cambió el motor: correr `auto` en Actions y ver "OK".

---

## 11. Glosario

| Término | Significado |
|---|---|
| **Top Set** | La serie más pesada del día. Doble progresión: primero completar el rango de reps, luego subir carga. |
| **Back-off** | Series después del Top Set, más ligeras y con más repeticiones. El peso sale de tu Top Set real. |
| **Tramos** | En Rest-Pause y Drop Set, las repeticiones después de la primera parada. Se anotan aparte. |
| **EWMA** | Promedio que da más peso a lo reciente: suaviza la báscula sin el ruido del agua. |
| **HRV** | Variación entre latidos. Si cae bajo tu rango normal, aún no te recuperas. |
| **RPE / RIR** | Esfuerzo de 1 a 10 / repeticiones en reserva (RPE 8 = RIR 2). |
| **e1RM** | 1RM estimado con el peso, las reps y el RPE de una serie. |
| **AMRAP, Rest-Pause, Drop Set** | Técnicas al fallo, solo en la última serie de S3–S4. |
| **Deload (S5)** | Misma intensidad, mitad de volumen, sin fallo. |
| **MEV / MAV / MRV** | Volumen mínimo efectivo / adaptativo / máximo recuperable, en series por músculo y semana. |
| **MET** | Gasto de una actividad en múltiplos del reposo. Calorías netas = (MET − 1) × kg × horas. |
| **Calorías adaptativas** | Ajuste de kcal según la tendencia real del peso, no por fórmula. |
