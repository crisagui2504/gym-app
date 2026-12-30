# GymTracker

**Un entrenador personal que vive en tu celular.** Registras cada serie en la app; cada domingo un motor en Python lee tu historial, estima tu fuerza en cada ejercicio y te arma la semana siguiente, con pesos, series y técnicas basadas en evidencia científica. También calcula tus calorías y un menú barato.

| | Dónde |
|---|---|
| 📱 App de entreno (se instala en el iPhone) | https://gym-rodrigo.mis-rutinas.workers.dev ([demo](https://gym-rodrigo.mis-rutinas.workers.dev/?demo=1)) |
| 🥗 App de nutrición (Nutri) | https://gym-rodrigo.mis-rutinas.workers.dev/nutri/ |
| 📊 Dashboard | En la laptop: doble clic en `GymTracker.bat` |

---

## Cómo funciona

```mermaid
flowchart LR
    TEL["📱 Tu teléfono<br/>GymTracker y Nutri"]
    API[("Cloudflare<br/>Worker + D1")]
    DESP["⏰ Despertador<br/>Google Apps Script, cada hora"]
    NUBE["🧠 Motor en la nube<br/>GitHub Actions"]
    PC["💻 Tu laptop<br/>dashboard y respaldo"]

    TEL <-->|"rutina, series, peso"| API
    DESP -->|"pide una corrida"| NUBE
    NUBE <-->|"lee todo, sube rutina y menú"| API
    NUBE -->|"avisos push"| TEL
    PC <-->|"config y datos"| API
```

**Una semana normal:**

1. **Domingo, entre las 22:00 y las 23:00:** la nube genera tu semana (rutina, metas de nutrición y menú) y te avisa al teléfono.
2. **De lunes a sábado:** abres la app, ves la rutina del día y registras peso, reps y RPE. Sin internet también funciona: se sube después. Si a las 18:00 toca gym y no has guardado nada, te llega un recordatorio.
3. **Cada hora:** la nube refresca tus datos y aplica lo que hayas aceptado en Nutri, como un ajuste de calorías.
4. **Cuando quieras:** el dashboard te enseña progreso, récords, fatiga y volumen, y ahí cambias tu configuración.

Si la nube falla un domingo, la laptop genera la rutina a las 23:30 o al encenderse. Nunca se pisan: antes de generar, las dos revisan si ya está.

---

## ¿Qué hago si…?

| Quiero… | Cómo |
|---|---|
| Cambiar enfoque, días, duración o prioridades | Dashboard → **⚙ Configuración** → guardar. Se usa en la siguiente semana que se genere |
| Empezar el ciclo de cero (S1) | Dashboard → **Plan semana** → **🔄 Reiniciar mesociclo** |
| Que el cambio aplique desde esta semana | Dashboard → **Plan semana** → **Recalcular y subir plan** |
| Ver si la nube corrió bien | GitHub → **Actions** → **Motor en la nube**: debe decir "auto: OK" |
| Generar la rutina a mano | Doble clic en `python-engine/generar_rutina_manual.bat` |
| Entrenar con prisa | App → **¿Cuánto tiempo tienes?** → 45 o 30 min |
| Cambiar de día un entreno | App → **Semana** → **Mover**. Nutri y el recordatorio se enteran solos |
| Que se repita un platillo que me gusta | Nutri → **Menú** → 🤍 en la comida, o **📖 Recetario** para buscar entre todos. Cuenta desde el menú de la semana siguiente |
| Usar lo que tengo en el refri o planear una comida fuera | Dashboard → **Menú** → **Vaciar mi refri** o **Comidas libres** → **Generar otro menú** |
| Meter los datos de mi reloj | App → **Historial** → **⌚ Tu reloj** → **Importar de Salud**, cada 1–2 semanas ([guía](docs/RELOJ_AMAZFIT.md)) |
| Ver datos al día en el dashboard | Botón **🔄 Actualizar datos** |
| Arreglar algo de la nube | [Si algo falla](docs/MOTOR_EN_LA_NUBE.md#3-si-algo-falla) |

---

## Qué hace el motor

Trabaja como lo haría un entrenador con tu libreta:

- **Estima tu fuerza** en cada ejercicio con el peso, las reps y el RPE de cada serie, y de ahí sale el peso exacto de la próxima.
- **Organiza el mes en 5 semanas:** base, rotación, superar la base, pico y descarga. El ciclo avanza con las semanas que de verdad entrenaste.
- **Reparte el volumen** por músculo dentro de los rangos que funcionan, con tus prioridades primero, y ajusta la sesión a tu tiempo.
- **Aprende cuántas series te funcionan a ti:** al cerrar cada ciclo mira cómo te recuperaste de cada músculo y mueve 2 series; si no te sirvió, lo deshace.
- **Se adapta a ti:** la encuesta, el dolor, la energía, el sueño, el pulso y la HRV de tu reloj cambian series, ejercicios o adelantan la descarga.
- **Y al día que tienes:** con poco tiempo recorta la sesión sin tocar lo pesado; si llegas sin energía, baja los pesos y quita el fallo.
- **Solo pide pesos que existen** en tu gym: discos, mancuernas y máquinas asistidas.
- **Ajusta tus calorías** con la tendencia de tu peso y lo que de verdad comes, y arma un menú variado y de presupuesto moderado que las cumple: más de 1,000 platillos, sin repetir lo de las últimas semanas, salvo tus favoritos ❤️.

Opciones: 6 enfoques (recomposición, volumen, definición, powerbuilding, fuerza y cardio + recomposición), 4 formas de repartir la semana (Full Body, Upper/Lower de 4 o 5 días, Push/Piernas/Pull) y sesiones de 60 a 120 minutos. También arma planes **en casa con ligas** y peso corporal, y cambios de configuración programados por fecha.

Explicado sin código, con ejemplos: [**Cómo funcionan los motores (PDF)**](docs/Como_funcionan_los_motores.pdf).

---

## Las piezas

| Pieza | Qué es | Carpeta |
|---|---|---|
| **App de entreno** | Angular 20 (PWA). Rutina del día, registro de series, cronómetro, encuesta, historial, mover días, reloj y avisos | [`app/src/`](app/README.md) |
| **Nutri** | App hermana solo de comida: calorías, proteína, menú, lista del súper, peso y check-in semanal. Tiene su propia base de datos | [`app/nutri/`](app/README.md#nutri) |
| **API** | Cloudflare Workers + D1 (gratis) | [`cloudflare/`](cloudflare/worker.mjs) |
| **Motor** | Python. Entreno, nutrición, menú y avisos | [`python-engine/`](python-engine/README.md) |
| **Dashboard** | Dash/Plotly: 11 pestañas con tu progreso y la configuración | [`python-engine/dashboard.py`](python-engine/README.md#dashboard) |
| **Servidor** | El despertador de Google, los scripts de despliegue y los de la VM de Azure (en pausa) | `servidor/` |

### Dónde corre cada cosa

| Lugar | Qué corre | Cuándo |
|---|---|---|
| **Cloudflare** | Las dos apps, la API y la base de datos | Siempre |
| **GitHub Actions**, flujo `motor-nube.yml` | El motor: rutina, datos y recordatorio ([guía](docs/MOTOR_EN_LA_NUBE.md)) | Cada hora |
| **Google Apps Script**, proyecto "Reloj GymTracker" | El despertador: pide la corrida del motor a GitHub | Cada hora |
| **GitHub Actions**, flujo `desplegar.yml` | Corre las pruebas y, si pasan, publica las dos apps y la API | En cada push a `main` |
| **Tu laptop** | Dashboard, y respaldo de la rutina | Cuando la abres; domingo 23:30 o al encender |
| **VM de Azure** | Nada por ahora: sin créditos hasta febrero de 2027 ([qué hacer al volver](docs/VM_AZURE.md)) | En pausa |

Todo es gratis.

---

## Desarrollo local

```powershell
# Motor y dashboard
cd python-engine
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env                 # llena tus valores
python dashboard.py                    # http://127.0.0.1:8050
$env:DRY_RUN=1; python planificar.py   # calcula la semana sin subirla

# Apps
cd app
npm ci
npm start                              # http://localhost:4200  (?demo=1 = datos simulados)
npx ng serve nutri --port 4300         # Nutri
```

`?demo=1` sirve para probar sin tocar tus datos: nada se guarda.

## Pruebas

Corren en cada push. Si una falla, no se publica nada.

| Prueba | Qué comprueba |
|---|---|
| `test_motor.py` | Las reglas del motor, una por una (68 secciones) |
| `test_menu.py` | El menú: recetario, calorías, proteína, las 7 dietas, memoria, favoritos y presupuesto |
| `test_funcional.py` | El dashboard, la demo y los estilos de las apps |
| `test_plan_qa.py` | Calidad del plan (35 casos) |
| `test_barrido.py` | 23 040 semanas: todas las combinaciones sin violar ningún tope |
| `test_simulacion.py` | 9 atletas virtuales entrenan con el motor y progresan; y el motor descubre si uno necesita pocas o muchas series |
| `semana-plan.test.ts` | Mover días: lo demás se acomoda para que cada músculo descanse |
| `accesorios.test.ts` y `ajustes_plan.test.php` | Los accesorios que cambian de día al mover la semana, en la app y en la API |
| `sesion-hoy.test.ts` | Sesión de 30 o 45 min, día suave, back-off, tramos extra y días movidos |
| `salud.test.ts` | El lector de la exportación de Apple Salud, con datos sintéticos |

```powershell
cd python-engine
python tests/test_motor.py             # y así con las demás
```

---

## Documentación

| Si quieres saber… | Lee |
|---|---|
| Cómo decide el motor, sin código | [Cómo funcionan los motores (PDF)](docs/Como_funcionan_los_motores.pdf) |
| Cómo corre solo, cómo operarlo y qué hacer si falla | [El motor en la nube](docs/MOTOR_EN_LA_NUBE.md) |
| Cómo importar el reloj y para qué sirve | [El reloj en el motor](docs/RELOJ_AMAZFIT.md) |
| Módulos, API, tablas, instalación y decisiones | [Documentación técnica](DOCUMENTACION.md) |
| Por qué existe cada regla, con sus estudios | [Historial de cambios y evidencia](docs/CAMBIOS_EVIDENCIA.md) |
| Qué cambió el 14 de diciembre de 2026, paso a paso | [Actualizaciones](actualizaciones_2026-12-14.md) |
| Qué cambió el 30 de diciembre de 2026, paso a paso | [Actualizaciones](actualizaciones_2026-12-30.md) |
| Cómo volver a usar la VM de Azure | [La VM de Azure](docs/VM_AZURE.md) |
| Cómo darle su propia copia a otra persona | [Nuevo usuario](docs/NUEVO_USUARIO.md) (en Cloudflare, sin la VM) |

Documentos de una sola vez, que no se actualizan: [informe científico](docs/Informe_Cientifico_GymTracker.pdf) y [tesis](docs/Tesis_GymTracker.pdf) (julio de 2026), y los [resultados de QA](docs/RESULTADOS_PRUEBAS_QA.json) de esa fecha.
