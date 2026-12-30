"""La copia de otra persona, de punta a punta: su API + el motor de verdad.

    python tests/ensayo_persona.py http://127.0.0.1:8787/api CLAVE

La persona es INVENTADA. Escribe en esa API, asi que solo acepta una de esta computadora
(`wrangler dev`, cloudflare/tests/servidor.mjs o PHP). El motor corre en una copia temporal,
sin tu .env ni tus datos: es lo mismo que hace GitHub en motor-personas.yml.
"""
from __future__ import annotations

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta

MOTOR = pathlib.Path(__file__).resolve().parent.parent
API, CLAVE = sys.argv[1], sys.argv[2]
if not re.fullmatch(r"http://(127\.0\.0\.1|localhost):\d+/api", API):
    sys.exit("Solo contra esta computadora.")
PERSONA = {"enfoque": "recomposicion", "split": "full_body", "prioridades": [], "duracion_min": 60, "peso_corporal": 88, "sexo": "mujer", "edad": 47,
           "estatura_cm": 162, "actividad": "sedentaria", "cuidados": ["principiante", "presion", "espalda", "apetito"], "kcal_deficit": 0,
           "menu_presupuesto": 600, "menu_tiendas": ["3b", "mercado", "tortilleria", "walmart"]}
fallas = 0


def check(que: str, ok: bool, detalle: object = "") -> None:
    global fallas
    fallas += not ok
    print(f"[{'OK ' if ok else 'X  '}] {que}" + ("" if ok else f"  -> {str(detalle)[:400]}"))


def correr(*args: str, **entorno: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("API_", "NUTRI_", "VAPID_", "MES_"))}
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=copia, capture_output=True, text=True, encoding="utf-8", env={**env, **entorno})


temporal = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
copia = pathlib.Path(temporal.name) / "motor"
shutil.copytree(MOTOR, copia, ignore=shutil.ignore_patterns(".venv", ".env", "backups", "tests", "__pycache__", "config_usuario.json", ".config_sincronizada", "*.csv", "*.log"))
sys.path.insert(0, str(copia))
import persona  # noqa: E402

persona.PERSONAS = pathlib.Path(temporal.name) / "instancias"
(persona.PERSONAS / "ana").mkdir(parents=True)
env = persona.motor_env("https://x", CLAVE, "VAPID_PRIVADA=\nMES_INICIO=2020-01-06").replace("https://x/api", API)
(persona.PERSONAS / "ana" / "motor.env").write_text(env, encoding="utf-8")
(copia / ".env").write_text(env, encoding="utf-8")

print("== Alta ==")
s = persona.Sitio("ana")
hoy = date.today()
lunes = hoy - timedelta(days=hoy.weekday())
persona.preparar_base(s, PERSONA, hoy)
persona.preparar_base(s, {"enfoque": "otra"}, hoy)
cfg = s.config()
check("su config llega a SU base y repetir el alta no la pisa", cfg["enfoque"] == "recomposicion" and cfg["mes_inicio"] == persona.primer_lunes(hoy).isoformat(), cfg)

print("\n== El motor, como en GitHub ==")
r = correr("nube.py", "auto")
check("corre bien", r.returncode == 0, r.stdout + r.stderr[-800:])
check("en el registro publico solo queda OK", re.fullmatch(r"::notice::auto: OK \(\d+ s\)", r.stdout.strip()) is not None and not r.stderr.strip(), r.stdout + r.stderr)
estado = s.estado()
check("ya tiene rutina los 7 dias y menu", estado == {"dias_con_rutina": 7, "menu": True}, estado)

semana = {d: s.pide("get_rutina_hoy", params={"fecha": (lunes + timedelta(days=d - 1)).isoformat()})[1]["rutina"] for d in range(1, 8)}
pesas = [f for d in (1, 3, 5) for f in semana[d]]
check("tres dias de maquinas, todo suave y a una serie la primera semana",
      len(pesas) == 21 and all(f["tecnica"] == "Tradicional Suave" and float(f["series_objetivo"]) == 1 and f["reps_min"] >= 8 for f in pesas), pesas[:2])
check("nada de barra, peso muerto ni sentadilla", not re.search(r"barra|muerto|sentadilla|zancada|plancha", " ".join(f["ejercicio"] for f in pesas).lower()), "")
check("la primera vez no inventa un peso: dice como encontrarlo", all(f["peso_sugerido"] is None and "placa más ligera" in f["notas"] for f in pesas), pesas[0])
check("dos dias de cardio a ritmo de platicar", all(len(semana[d]) == 1 and "platicar" in semana[d][0]["notas"] for d in (2, 4)), semana[2])
nut = s.pide("get_nutricion")[1]["meta"]
check("proteina sobre peso ajustado y calorias de mantenimiento", 80 <= nut["proteina_min"] < nut["proteina_max"] <= 125 and 1700 <= nut["kcal"] <= 2100, nut)
menu = s.pide("get_menu")[1]["menu"]
check("menu bajo en sal, dentro del presupuesto y con su aviso", "sal" in menu.get("cuidado", "") and "sal" in str(menu.get("dieta", "")).lower() and len(menu["dias"]) == 7, {k: menu.get(k) for k in ("cuidado", "dieta")})

print("\n== Entrena y el motor aprende ==")
for d in (1, 3, 5):
    series = [{"plan_id": f["id"], "ejercicio": f["ejercicio"], "tecnica": f["tecnica"], "numero_serie": 1, "peso_kg": 10, "repeticiones": f["reps_max"], "rpe": 6} for f in semana[d]]
    codigo, j = s.pide("guardar_entreno", "POST", json={"fecha_entreno": (lunes + timedelta(days=d - 1)).isoformat(), "reemplazar": True, "items": series})
    check(f"guarda el entreno del dia {d}", codigo == 200 and j.get("inserted") == 7, j)
siguiente = lunes + timedelta(days=7)
r = correr("-c", "import planificar; planificar.main()", SEMANA_SIGUIENTE=siguiente.isoformat())
check("planea la semana que sigue", r.returncode == 0, r.stderr[-800:])
nuevas = [f for d in (0, 2, 4) for f in s.pide("get_rutina_hoy", params={"fecha": (siguiente + timedelta(days=d)).isoformat()})[1]["rutina"]]
check("sube una placa (2.5 kg) y no mas", len(nuevas) == 21 and {f["semana_inicio"] for f in nuevas} == {siguiente.isoformat()} and {float(f["peso_sugerido"] or 0) for f in nuevas} == {12.5},
      sorted({(f["ejercicio"], f["peso_sugerido"]) for f in nuevas})[:6])
r = correr("nube.py", "rehacer")
check("rehacer la semana a peticion", r.returncode == 0 and "OK" in r.stdout, r.stdout + r.stderr[-500:])

print("\n== Pide otro menu desde el telefono ==")
menu_de = lambda: s.pide("get_menu", params={"fecha": hoy.isoformat()})[1]["menu"]  # noqa: E731
platos = lambda m: [[c.get("receta") for c in d["comidas"]] for d in m["dias"]]  # noqa: E731
antes = platos(menu_de())
e, _ = s.pide("guardar_ajustes", "POST", json={"ajustes": {"menu_presupuesto": 650}, "rehacer_menu": True})
r = correr("nube.py", "auto")
despues, cfg, d = platos(menu_de()), s.config(), hoy.weekday() + 1
check("lo de hoy se queda y lo de manana cambia", e == 200 and r.returncode == 0 and antes[:d] == despues[:d] and (d == 7 or antes[d:] != despues[d:]), [d, r.returncode, [(i + 1, a, b) for i, (a, b) in enumerate(zip(antes, despues)) if i < d and a != b]])
check("el pedido se cumple una sola vez y el resto de su config sigue", not cfg.get("rehacer_menu") and cfg["menu_presupuesto"] == 650 and cfg["cuidados"] == PERSONA["cuidados"], cfg)
r = correr("nube.py", "auto")
check("la siguiente hora ya no lo toca", r.returncode == 0 and platos(menu_de()) == despues)

r = correr("nube.py", "recordatorio")
check("el recordatorio no truena sin avisos activados", r.returncode == 0, r.stdout + r.stderr[-500:])

print(f"\nRESULTADO: {'todas las pruebas pasaron' if not fallas else f'{fallas} FALLARON'}")
temporal.cleanup()
sys.exit(1 if fallas else 0)
