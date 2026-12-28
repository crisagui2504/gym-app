# Las apps (Angular 20)

Aquí viven las dos apps, en un mismo proyecto de Angular: la de **entreno** (`src/`) y **Nutri** (`nutri/`). Las dos son PWA: se instalan en la pantalla de inicio y funcionan sin conexión.

Qué hace cada archivo: [`../DOCUMENTACION.md`, sección 6](../DOCUMENTACION.md#6-módulos-de-la-app-angular).

## App de entreno

- **Ligas de resistencia:** en los ejercicios con liga, un chip dice qué tubos enganchar (**🪢 Tubos 30 + 20 · 50 lb · 22.5 kg**) y el + sube de tubo en tubo (10 lb = 4.5 kg). Con **🎨 Mis colores** eliges el color de cada tubo de tu kit.
- **Cronómetro de cardio** a pantalla completa para HIIT, cuerda y Zona 2: rondas, sonido en cada cambio y los minutos anotados al terminar.
- **Rutina del día, un ejercicio a la vez:** el que toca está abierto, con la serie actual en grande y editable ahí mismo; lo hecho y lo que viene quedan en una línea. Al terminar uno, pasa solo al siguiente.
- **¿Cómo te sientes hoy?** se cierra en una línea al contestarlo (o con **Saltar**) y se puede cambiar cuando quieras.
- **Cada ejercicio pide lo suyo:** peso, reps y RPE; minutos en el cardio; segundos en la plancha; metros en las caminatas con carga.
- **A prueba de cierres:** lo que llevas se guarda en el teléfono. Lo que no se pudo subir queda en cola y se reenvía.
- **Cronómetro de descanso** que sigue contando con la pantalla bloqueada.
- **Máquina ocupada:** alternativas del mismo movimiento. Con "Usar siempre", el cambio se queda.
- **Mover días:** los demás días y sus accesorios se acomodan para que cada músculo descanse, y se avisa a Nutri y al recordatorio. En rojo solo sale un músculo grande sin 48 h de descanso.
- **¿Cómo te sientes hoy?** y encuesta por músculo: alimentan al motor. Sin energía o con mal sueño, la sesión se hace **suave**: ~5 % menos de peso y nada al fallo.
- **¿Cuánto tiempo tienes?** Con 45 o 30 min recorta los accesorios y arma superseries, sin tocar lo pesado.
- **Back-off en vivo:** el peso sale del Top Set que de verdad hiciste.
- **Tramos extra** de Rest-Pause y Drop Set, y series de aproximación que se marcan con un toque.
- **Historial**, con la sección **⌚ Tu reloj** para importar los datos de Salud ([guía](../docs/RELOJ_AMAZFIT.md)).
- **Avisos push:** rutina lista y recordatorio de entreno. En iPhone la app tiene que estar instalada (iOS 16.4 o más nuevo).

## Nutri

La app hermana de comida, con su propio sitio y su propia base de datos. Es la fuente única de los datos de comida: el motor y el dashboard leen y escriben ahí.

- **Hoy:** calorías y macros por comida contra tu meta, creatina y peso. Si moviste tu semana, la meta es la del día que de verdad te toca.
- **＋ Agregar:** el menú de hoy, porciones de casa y "Comí fuera".
- **Menú:** los 7 días con 6 opciones para cambiar cada comida, qué cocinar por adelantado y la lista del súper por tienda, con lo de tu refri, lo que quedó de la semana pasada y tus comidas libres.
- **📖 Recetario** (dentro de Menú): los 1,400+ platillos con buscador, filtros, ingredientes, pasos y costo. Se marcan ❤️ (el menú los repite y pone cosas parecidas) o 👎. Vive en `nutri/recetario.component.ts` y `nutri/libro.ts`; los datos (`nutri/public/recetario.json`) los genera `python-engine/exportar_recetario.py` y se bajan solo al abrirlo.
- **Progreso:** peso y proteína.
- **Check-in:** tu peso contra tu objetivo, tu gasto real y la sugerencia de calorías con **Aplicar**. El motor la aplica en la hora siguiente.

Reutiliza la lógica de la app de entreno (`src/app/nutricion.ts`, `menu-semana.ts` y `proteina.component.ts`), con sus propias pantallas y estilos.

## Desarrollo

```powershell
npm ci
npm start                       # entreno: http://localhost:4200
npx ng serve nutri --port 4300  # Nutri:   http://localhost:4300
npx ng build                    # dist/gym-rutinas/browser/
npx ng build nutri              # dist/nutri/browser/
```

Agrega **`?demo=1`** a la dirección para usar datos simulados: nada se lee ni se guarda en tu cuenta.

Pruebas en TypeScript (también corren en el CI):

```powershell
npx esbuild tests/salud.test.ts --bundle --platform=node --outfile=tests/.salud.js; node tests/.salud.js
npx esbuild tests/semana-plan.test.ts --bundle --platform=node --outfile=tests/.semana.js; node tests/.semana.js
npx esbuild tests/sesion-hoy.test.ts --bundle --platform=node --outfile=tests/.hoy.js; node tests/.hoy.js
```

Estos archivos los genera el motor; no se editan a mano:

| Archivo | Se genera con |
|---|---|
| `src/app/catalogo.generado.ts` | `python exportar_catalogo.py` |
| `src/app/demo.generado.ts` | `python exportar_demo.py` |

## Configuración

`src/environments/environment.ts` (entreno) y `nutri/environment.ts` (Nutri): la dirección de la API, su token, la clave pública de los avisos y la API de la demo. El token de Nutri lo pone el CI al compilar.

## Publicar

GitHub Actions publica las dos apps en cada push a `main`, si pasan las pruebas. A mano: `Construir app para subir.bat`, en la raíz.
