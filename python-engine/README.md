# El motor (Python)

El cerebro del proyecto: arma la rutina semanal, calcula las metas de nutrición y el menú, manda los avisos y tiene el dashboard.

| Dónde corre | Qué hace | Guía |
|---|---|---|
| **GitHub Actions**, cada hora | El motor completo | [`docs/MOTOR_EN_LA_NUBE.md`](../docs/MOTOR_EN_LA_NUBE.md) |
| **Tu laptop** | El dashboard, y el respaldo de la rutina | Esta página |

- Qué hace cada regla y por qué: [`docs/Como_funcionan_los_motores.pdf`](../docs/Como_funcionan_los_motores.pdf) (sin código) y [`docs/CAMBIOS_EVIDENCIA.md`](../docs/CAMBIOS_EVIDENCIA.md) (con sus estudios).
- Detalle de cada módulo: [`DOCUMENTACION.md`, sección 7](../DOCUMENTACION.md#7-módulos-del-motor-y-del-dashboard-python).

## Instalar

```powershell
cd python-engine
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # y llena tus valores
```

`GymTracker.bat`, en la raíz, hace todo menos el `.env` la primera vez que lo abres.

## Dashboard

Doble clic en `GymTracker.bat` (o `python dashboard.py`) y se abre http://127.0.0.1:8050.

| Pestaña | Qué ves |
|---|---|
| Resumen | Tonelaje y frecuencia semanal, volumen por bloque, RPE |
| Progresión | Peso máximo, 1RM estimado y tonelaje de cada ejercicio |
| Récords | Tu mejor 1RM estimado por ejercicio y la serie que lo logró |
| Fatiga (RPE) | Recuperación según tu reloj, RPE semanal, zona de descarga y qué tan bien calibras tu RPE |
| Volumen | Series por músculo contra los rangos productivos, lo que cambió la encuesta y lo que el motor aprendió de tus ciclos |
| Peso corporal | Peso y cintura, tu gasto real, calorías adaptativas con **Aplicar**, proteína y "¿grasa o músculo?" |
| 🍽️ Menú | Los 7 días, lista del súper, dieta, "No como", vaciar mi refri, comidas libres y tus precios |
| Logbook | Todas las series, con filtros |
| ⚙ Configuración | Enfoque, split, prioridades, duración, equipo y peso |
| Plan semana · Mesociclo | La semana y el ciclo completo; se pueden recalcular y subir, y reiniciar el mesociclo |

- Los datos son una copia local. **🔄 Actualizar datos** los baja del servidor.
- Al abrirlo y cada vez que guardas, tu configuración se sincroniza con la nube.

## Comandos

```powershell
python planificar.py           # calcula y sube la semana   ($env:DRY_RUN=1 para no subir)
python respaldo_semanal.py     # genera la semana solo si falta   (--forzar para rehacerla)
python exportar_local.py       # baja tus datos a CSV y guarda un respaldo en backups/
python menu.py                 # imprime el menú y la lista del súper
python nube.py prueba          # ¿la conexión, el token y la config están bien?
python exportar_catalogo.py    # regenera app/src/app/catalogo.generado.ts
python exportar_demo.py        # regenera app/src/app/demo.generado.ts
```

## Módulos

| Área | Módulos |
|---|---|
| Plan de entreno | `planificar.py` (la semana) · `generador.py` (qué ejercicios) · `entrenador.py` (cuánto peso) · `volumen.py` (cuántas series) · `feedback.py` (encuesta, dolor, preferencias) · `aprendizaje.py` (cuántas series te funcionan) · `reloj.py` (sueño, pulso, HRV, duración real, pasos, deporte) · `ejercicios_db.py` (158 ejercicios, 53 con liga) · `enfoques.py` (6 enfoques, 4 splits) |
| Nutrición | `nutricion.py` (metas y calorías adaptativas) · `menu.py` (menú semanal) · `recetas_mx.py`, `pasos_mx.py` y `variantes_*.py` (1,438 recetas) · `platillos.py` (rotación y parecidos) · `alimentos_mx.py` (108 alimentos) · `productos_mx.py` (precios por tienda) |
| Correr solo | `nube.py` (GitHub Actions) · `respaldo_semanal.py` y `motor_semanal.py` (la semana, solo si falta) · `exportar_local.py` (datos) · `config_nube.py` (la config en MySQL) · `avisos.py` y `recordatorio.py` (avisos push) |
| Dashboard y demo | `dashboard.py` · `demo_motor.py` · `simulador.py` (atleta virtual) · `exportar_demo.py` · `exportar_catalogo.py` |
| Configuración | `config_usuario.py` |

## Pruebas

```powershell
python tests/test_motor.py        # las reglas del motor, una por una
python tests/test_menu.py         # el menú y sus 7 dietas
python tests/test_funcional.py    # dashboard, demo y estilos
python tests/test_plan_qa.py      # calidad del plan (35 casos)
python tests/test_barrido.py      # 19 200 semanas sin violar topes (tarda unos minutos)
python tests/test_simulacion.py   # 9 atletas virtuales (tarda unos minutos)
```

Las seis corren en GitHub antes de publicar. Ninguna toca tu cuenta real.

## Archivos que no se suben a git

- **Secretos y configuración:** `.env`, `config_usuario.json` y `.config_sincronizada` (la última config en la que coincidieron la laptop y la nube).
- **Tus datos:** los `.csv`, `menu_semana.json`, `precios_alimentos.json`, `no_me_gusta.json` y `backups/`.
- **Registros:** `respaldo.log` y `motor.log`.
