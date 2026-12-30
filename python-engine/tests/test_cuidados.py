"""Pruebas de los perfiles con cuidados (cuidados.py) y del alta de otras personas (persona.py).

    python tests/test_cuidados.py

Todas las personas son inventadas. Nada sale de esta computadora: git, gh, Cloudflare y su sitio
se reemplazan por dobles. El recorrido completo, con una API de verdad, es ensayo_persona.py.
"""
import collections
import contextlib
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402

import alimentos_mx as alx  # noqa: E402
import config_usuario as cu  # noqa: E402
import cuidados as c  # noqa: E402
import generador  # noqa: E402
import menu as mnu  # noqa: E402
import nutricion as nu  # noqa: E402
import persona as pe  # noqa: E402
import planificar as pl  # noqa: E402
from ejercicios_db import EJERCICIOS  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())
alx.PRECIOS_USUARIO, mnu.NO_ME_GUSTA_LOCAL, mnu.FAVORITOS_LOCAL, mnu.MENU_LOCAL = TMP / "p", TMP / "n", TMP / "f", TMP / "m"      # nunca lo tuyo
FALLAS: list[str] = []
LUN = date(2026, 10, 12)
DATOS = {"sexo": "mujer", "edad": 47, "estatura_cm": 162, "actividad": "sedentaria"}
ANA = {**cu.DEFAULT_CONFIG, "enfoque": "recomposicion", "split": "full_body", "prioridades": [], "peso_corporal": 88, "duracion_min": 60, **DATOS,
       "cuidados": list(c.POSIBLES), "menu_presupuesto": 600, "menu_tiendas": ["3b", "mercado", "tortilleria", "walmart"]}


def check(nombre: str, ok, detalle: object = "") -> None:
    print(f"[{'OK ' if ok else 'X  '}] {nombre}" + (f"  -> {str(detalle)[:400]}" if detalle != "" and not ok else ""))
    if not ok:
        FALLAS.append(nombre)


# ── 1. calorias y proteina ───────────────────────────────────────────────────
print("== Calorias y proteina ==")
check("metabolismo de Mifflin-St Jeor", abs(c.metabolismo(ANA, 88) - 1496.5) < 0.1 and abs(c.metabolismo({**ANA, "sexo": "hombre"}, 88) - 1662.5) < 0.1)
check("sin deficit, come lo que gasta", c.kcal_meta(ANA, 88) == nu.metas(ANA)["kcal"] == 1950, nu.metas(ANA))
check("con deficit, justo eso menos", c.kcal_meta({**ANA, "kcal_deficit": 300}, 88) == 1650)
check("nunca bajo su metabolismo ni el minimo por sexo", all(
    c.kcal_meta({**ANA, "sexo": s, "edad": e, "estatura_cm": h, "kcal_deficit": 5000}, p) >= max(c.KCAL_PISO[s], c.metabolismo({**ANA, "sexo": s, "edad": e, "estatura_cm": h}, p) - 5)
    for s in ("mujer", "hombre") for e in (18, 60, 95) for h in (140, 170, 200) for p in (40, 70, 160)))
check("un ajuste aceptado tampoco lo baja del minimo", nu.metas({**ANA, "kcal_deficit": 400, "kcal_ajuste": -900})["kcal"] == c.kcal_piso(ANA, 88))
check("la proteina se cuenta sobre peso ajustado, no sobre el total", 71 <= c.peso_referencia(ANA, 88) <= 71.5 and 80 <= nu.metas(ANA)["proteina_min"] < nu.metas(ANA)["proteina_max"] <= 120, nu.metas(ANA))
check("con un peso sano, la proteina es sobre su peso", c.peso_referencia(ANA, 60) == 60)
check("mas peso nunca pide menos proteina", all(c.peso_referencia(ANA, p) <= c.peso_referencia(ANA, p + 1) for p in range(40, 200)))
check("las mismas calorias todos los dias", len({d["kcal"] for d in nu.kcal_por_dia(ANA).values()}) == 1)
check("hierro y calcio por edad y sexo", [c.referencias({**ANA, "edad": e, "sexo": s}) for e, s in ((40, "mujer"), (60, "mujer"), (60, "hombre"), (80, "hombre"))]
      == [{"hierro": 18, "calcio": 1000}, {"hierro": 8, "calcio": 1200}, {"hierro": 8, "calcio": 1000}, {"hierro": 8, "calcio": 1200}])
check("datos imposibles: no se inventa nada", all(c.persona({**ANA, k: v}) is None for k, v in (("edad", 12), ("edad", "x"), ("estatura_cm", 16.2), ("sexo", "otro"), ("sexo", None))))

# ── 2. quien no usa esto, igual que siempre ──────────────────────────────────
print("\n== Los perfiles de siempre no cambian ==")
VACIOS = {"cuidados": [], "sexo": None, "edad": None, "estatura_cm": None, "actividad": None, "kcal_deficit": 0}
iguales = []
for split in ("upper_lower", "full_body", "ppl"):
    for enfoque in ("recomposicion", "fuerza", "cardio_recomposicion"):
        base = {**cu.DEFAULT_CONFIG, "split": split, "enfoque": enfoque}
        for cfg in (base, {**base, **VACIOS}):
            iguales.append((nu.metas(cfg), nu.kcal_por_dia(cfg), [vars(f) if hasattr(f, "__dict__") else f for f in generador.generar_plan(cfg, ciclo=1)], c.referencias(cfg), c.nota_menu(cfg)))
check("con las claves vacias sale lo mismo que sin ellas (9 configs)", all(repr(iguales[i]) == repr(iguales[i + 1]) for i in range(0, len(iguales), 2)))
check("y ninguna serie suave se cuela", not any(c.es_suave(f["tecnica"] if isinstance(f, dict) else f.tecnica) for x in iguales for f in x[2]))
check("las claves nuevas no estan en la config de nadie por defecto", not set(pe.CLAVES_PERSONA) & set(cu.DEFAULT_CONFIG))

# ── 3. la semana suave ───────────────────────────────────────────────────────
print("\n== La semana suave ==")
CATALOGO = {e.nombre: e for e in EJERCICIOS}
planes = [c.plan_semanal(ANA, k) for k in range(4)]
check("el generador la usa", repr(generador.generar_plan(ANA, ciclo=0)) == repr(planes[0]))
pesas = [f for p in planes for f in p if f.tecnica == c.TECNICA]
check("todo del catalogo, en maquina o polea y permitido", all(f.ejercicio in CATALOGO and c.permitido(CATALOGO[f.ejercicio]) for f in pesas), {f.ejercicio for f in pesas if f.ejercicio not in CATALOGO})
check("tres dias de pesas sin juntarse y dos de cardio", {f.dia for f in pesas} == {1, 3, 5} and {f.dia for f in planes[0] if f.bloque == "Cardio"} == {2, 4})
for sem in range(1, 6):
    dias = collections.Counter(f.dia for f in planes[0] if f.tecnica == c.TECNICA and sem in (f.semanas or range(1, 6)))
    if sem < 5:
        check(f"semana {sem}: 7 ejercicios por dia", set(dias.values()) == {7}, dias)
check("de 8 a 15 repeticiones y descansos de 1 minuto o mas", all(8 <= f.reps_min <= f.reps_max <= 15 and f.descanso >= 60 for f in pesas))
check("la primera semana, una sola serie", {f.series for f in planes[0] if f.tecnica == c.TECNICA and 1 in f.semanas} == {1})
check("lo mas pesado del segundo ciclo son 3 series", max(f.series for f in planes[3] if f.tecnica == c.TECNICA) == 3)
check("las notas caben en la base (255), con el aviso de la primera vez", all(len(c.nota_primera_vez(f.notas)) <= 255 for f in pesas), max(len(c.nota_primera_vez(f.notas)) for f in pesas))
check("no se puede cambiar por algo que cargue la espalda", not any(c.permitido(CATALOGO[n]) for n in ("Sentadilla Libre con Barra", "Hack Squat (Maquina)", "Peso Muerto Rumano con Barra")))

print("\n== De una semana a otra ==")
fila = next(f for f in planes[0] if f.ejercicio == "Prensa de Piernas 45 grados")          # 10-15 reps
casos = {"completo y le sobraron": ((20, 15, 6), 2, 22.5), "le sobraron 3": ((20, 15, 7), 3, 22.5), "completo pero le costo": ((20, 15, 8), 3, 20), "le faltaron reps": ((20, 12, 6), 2, 20),
         "no llego al minimo": ((20, 8, 7), 2, 17.5), "casi al fallo": ((20, 15, 9), 2, 17.5), "la placa minima no baja de 2.5": ((2.5, 5, 10), 2, 2.5), "semana ligera": ((20, 15, 5), 5, 20),
         "sin historial": (None, 2, None), "sin peso": ((0, 15, 5), 2, None)}
for que, (lp, sem, esperado) in casos.items():
    check(f"{que}: {esperado}", c.siguiente_peso(lp, fila, sem) == esperado, c.siguiente_peso(lp, fila, sem))

COL = ["fecha_entreno", "ejercicio", "tecnica", "numero_serie", "peso_kg", "reps_hechas", "rpe", "tonelaje_serie"]
historial, minutos, saltos, vistos = [], {}, [], {}
with cu.vista(ANA), pl.config_fija(ANA):
    for k in range(10):                                                                     # dos ciclos completos, cumpliendo siempre
        sem, ini = k % 5 + 1, LUN + timedelta(days=7 * k)
        df = pd.DataFrame(historial, columns=COL)
        if historial:
            df["fecha_entreno"] = pd.to_datetime(df["fecha_entreno"])
        filas = pl.generar_filas(df, ini.isoformat(), sem, plan=c.plan_semanal(ANA, k // 5), avisos=[])
        for d in (1, 3, 5):
            minutos[(k, d)] = pl._minutos_dia([f for f in filas if f["dia_semana"] == d], set())
        for f in filas:
            if f["tecnica"] != c.TECNICA:
                continue
            if f["peso_sugerido"] and f["ejercicio"] in vistos:
                saltos.append(float(f["peso_sugerido"]) - vistos[f["ejercicio"]])
            peso = float(f["peso_sugerido"] or 10)
            for s in range(int(f["series_objetivo"])):
                historial.append([ini + timedelta(days=f["dia_semana"] - 1), f["ejercicio"], f["tecnica"], s + 1, peso, f["reps_max"], 6, peso * f["reps_max"]])
        vistos.update({f["ejercicio"]: float(f["peso_sugerido"] or 10) for f in filas if f["tecnica"] == c.TECNICA})
check("aunque cumpla siempre, sube 2.5 kg por semana como mucho", saltos and set(saltos) <= {0.0, 2.5}, collections.Counter(saltos))
check("la primera sesion dura media hora y ninguna pasa de una hora", minutos[(0, 1)] <= 32 and max(minutos.values()) <= 60, {k: round(v) for k, v in minutos.items() if v > 45})
check("la semana ligera es la mas corta de cada ciclo", all(max(minutos[(k, d)] for d in (1, 3, 5)) <= min(minutos[(k - j, d)] for j in (1, 2, 3) for d in (1, 3, 5)) for k in (4, 9)))

# ── 4. menu y check-in ───────────────────────────────────────────────────────
print("\n== Menu ==")
semanas = [mnu.generar_menu({**ANA, "kcal_deficit": d}, LUN) for d in (0, 300)]
for m, que in zip(semanas, ("manteniendo", "con deficit")):
    comidas = [x for d in m["dias"] for x in d["comidas"]]
    check(f"{que}: cabe en su presupuesto, sin avisos y con variedad", m["presupuesto"]["cabe"] and not m["avisos"] and m["variedad"]["platillos"] >= 20, (m["presupuesto"], m["avisos"]))
    check(f"{que}: sal del dia dentro de 2,300 mg de sodio", all((r["ok"] is not False) for r in m["dieta"]["cumple"] if "odio" in r["regla"]), m["dieta"]["cumple"])
    check(f"{que}: sin embutidos", not re.search(r"chorizo|jam[oó]n|salchicha", json.dumps([[x["nombre"], x.get("ingredientes")] for x in comidas], ensure_ascii=False).lower()))
    check(f"{que}: calorias cerca de su meta", abs(m["kcal_prom"] - nu.metas({**ANA, "kcal_deficit": 0 if que == "manteniendo" else 300})["kcal"]) <= 90, m["kcal_prom"])
    check(f"{que}: lleva sus consejos", "sal" in m["cuidado"] and "proteína" in m["cuidado"])
check("el aviso de la sal solo sale con la presion alta", "sal" not in c.nota_menu({"cuidados": ["apetito"]}) and c.nota_menu({"cuidados": ["espalda"]}) == "")


# ── 5. alta de otra persona ──────────────────────────────────────────────────
print("\n== Alta de otra persona ==")
claves = [pe.nueva_clave() for _ in range(3000)]
check("claves faciles de escribir: palabras sin acentos y dos digitos", all(re.fullmatch(r"([a-z]{2,8}-){4}[1-9]\d", k) for k in claves), claves[0])
check("y que no se repiten", len(set(claves)) == len(claves) and len(set(pe.PALABRAS)) == len(pe.PALABRAS) >= 250, len(pe.PALABRAS))
check("nombres cortos y sin sorpresas", [pe.limpia_nombre(x) for x in (" Ana ", "luis2", "a", "2ana", "ana lopez", "aná", "x" * 16, "ana;rm")] == ["ana", "luis2"] + [None] * 6)
MIO = "API_BASE_URL=https://mio.example/api\nAPI_TOKEN=mi-token-secreto\nNUTRI_API_TOKEN=otro-secreto\nVAPID_PRIVADA=abc=\r\nVAPID_PUBLICA=def\nMES_INICIO=2026-01-05\n"
env = pe.motor_env("https://gym-ana.cuenta.workers.dev", "clave-suya-11", MIO)
check("de tu .env solo pasan las claves de los avisos", env.splitlines()[1:] == ["API_BASE_URL=https://gym-ana.cuenta.workers.dev/api", "API_TOKEN=clave-suya-11", "VAPID_PRIVADA=abc=", "VAPID_PUBLICA=def"], env)
una = pe.con_persona({"instancias": []}, "ana", "https://gym-ana.cuenta.workers.dev")
dos = pe.con_persona(json.loads(una), "luis2", "https://gym-luis2.cuenta.workers.dev")
check("la lista publica solo lleva nombre, clave del secreto y direccion", json.loads(dos)["instancias"][0] == {"nombre": "ana", "clave": "ANA", "api": "https://gym-ana.cuenta.workers.dev/api"} and len(json.loads(dos)["instancias"]) == 2)
check("agregarla otra vez no la duplica", len(json.loads(pe.con_persona(json.loads(dos), "ana", "https://gym-ana.cuenta.workers.dev"))["instancias"]) == 2)
check("la semana 1 empieza el proximo lunes, y lo que quede de esta tambien es semana 1", all(
    pe.primer_lunes(LUN + timedelta(days=i)) == (LUN if i == 0 else LUN + timedelta(days=7)) and pl.semana_mesociclo(LUN, pe.primer_lunes(LUN + timedelta(days=i))) == 1
    and pl.semana_mesociclo(pe.primer_lunes(LUN + timedelta(days=i)), pe.primer_lunes(LUN + timedelta(days=i))) == 1 for i in range(7)))
check("los valores que se escriben toman su tipo", [pe.interpreta(k, t, e) for k, t, e in (("kcal_deficit", "300", None), ("cuidados", "presion, espalda", None), ("menu_suplementos", "sí", False), ("menu_dieta", "dash", "mexicana"),
      ("menu_tiendas", "", []))] == [300, ["presion", "espalda"], True, "dash", []])


class Doble:
    """git, gh, el navegador, Cloudflare y su sitio, de mentiras. Apunta todo lo que se les pide."""

    def __init__(self, respuestas: list[str], cloudflare=(), secretos=(), corridas=("success", "success")) -> None:
        self.respuestas, self.cf, self.secretos, self.corridas = list(respuestas), list(cloudflare), dict.fromkeys(secretos, "?"), list(corridas)
        self.comandos: list[list[str]] = []
        self.pedidos: list[tuple] = []
        self.config: dict | None = None
        self.n = 0

    def correr(self, args, entrada=None):
        self.comandos.append(args)
        salida = ""
        if args[:3] == ["gh", "secret", "set"]:
            self.secretos[args[3]] = entrada
        elif args[:3] == ["gh", "secret", "list"]:
            salida = "\n".join(self.secretos)
        elif args[:3] == ["gh", "run", "list"]:
            self.n += 1
            salida = json.dumps([{"databaseId": self.n, "status": "completed", "conclusion": self.corridas[0], "url": "https://github.example/1"}])
        elif args[:2] == ["git", "branch"]:
            salida = "main"
        elif args[:2] == ["git", "status"]:
            salida = " M instancias/instancias.json"
        elif args[:2] == ["git", "rev-parse"]:
            salida = "abc123"
        return subprocess.CompletedProcess(args, 0, salida, "")

    def cloudflare(self, metodo, ruta, llave, **kw):
        self.pedidos.append((metodo, ruta, llave, kw))
        r = self.cf.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


@contextlib.contextmanager
def ensayo(d: Doble, raiz: pathlib.Path):
    """persona.py trabajando en una carpeta temporal y con los dobles puestos."""
    class SitioDoble:
        def __init__(self, nombre):
            self.nombre = nombre

        def pide(self, *_a, **_k):
            return 200, {"ok": True}

        def config(self):
            return d.config

        def subir_config(self, cfg):
            d.config = cfg

        def estado(self):
            return {"dias_con_rutina": 7, "menu": True}

    cambios = {"RAIZ": raiz, "PERSONAS": raiz / "instancias", "AQUI": raiz / "python-engine", "correr": d.correr, "cloudflare": d.cloudflare, "portapapeles": lambda borrar=False: "", "Sitio": SitioDoble}
    antes = {k: getattr(pe, k) for k in cambios}
    import builtins
    entrada, oculto, abrir, espera = builtins.input, pe.getpass.getpass, pe.webbrowser.open, pe.time.sleep
    for k, v in cambios.items():
        setattr(pe, k, v)
    builtins.input = pe.getpass.getpass = lambda *_a: d.respuestas.pop(0)
    pe.webbrowser.open, pe.time.sleep = (lambda url: d.pedidos.append(("abre", url))), (lambda *_a: None)
    salida = io.StringIO()
    try:
        with contextlib.redirect_stdout(salida):
            yield salida
    finally:
        for k, v in antes.items():
            setattr(pe, k, v)
        builtins.input, pe.getpass.getpass, pe.webbrowser.open, pe.time.sleep = entrada, oculto, abrir, espera


def carpeta(nombre: str) -> pathlib.Path:
    raiz = TMP / nombre
    (raiz / "instancias").mkdir(parents=True)
    (raiz / "python-engine").mkdir()
    (raiz / "instancias" / "instancias.json").write_text('{\n  "instancias": []\n}\n', encoding="utf-8")
    (raiz / "python-engine" / ".env").write_text(MIO, encoding="utf-8")
    return raiz


BUENA = "Ab1_-" * 8
check("reconoce la llave copiada, sola o dentro del comando de ejemplo", [pe.busca_llave(x) for x in (f" {BUENA}\r\n", f'curl "https://x/verify" -H "Authorization: Bearer {BUENA}"', "https://dash.cloudflare.com/profile/api-tokens", BUENA[:20], "")] == [BUENA, BUENA, None, None, None])

# la primera persona, con la cuenta de Cloudflare recien creada
raiz = carpeta("primera")
d = Doble(["Aná", "ana", "m", "47", "162", "88", "1", "s", "s", "n", "s", "s", "600", "", "llave mal", "llave-de-cloudflare", "s", "x", "ocupado", "mis-apps"],
          [pe.Alto("Cloudflare dice: Invalid API Token"), [{"id": "cuenta1", "name": "Yo"}], pe.Alto("no hay"), pe.Alto("Cloudflare dice: ya existe."), {"subdomain": "mis-apps"}])
d.respuestas[14:16] = ["llave-mala-" + "m" * 40, BUENA]
with ensayo(d, raiz) as salida:
    codigo = pe.main(["nueva"])
texto = salida.getvalue()
check("el alta completa termina bien", codigo == 0 and not d.respuestas and not d.cf, (texto[-600:], d.respuestas, d.cf))
suya = pe.lee_env(raiz / "instancias/ana/motor.env")
check("abre la pagina de la llave con los permisos marcados, y solo esos", any(p[0] == "abre" and "workers_scripts" in p[1] and "d1" in p[1] and "billing" not in p[1] for p in d.pedidos))
check("tres secretos: la llave, la cuenta y el motor de ella", set(d.secretos) == {pe.LLAVE, pe.CUENTA, "MOTOR_ENV_ANA"} and d.secretos[pe.LLAVE] == BUENA and "gym-ana.mis-apps.workers.dev/api" in d.secretos["MOTOR_ENV_ANA"], list(d.secretos))
todo = " ".join(" ".join(a) for a in d.comandos)
check("ningun secreto va en la linea de comandos ni en la pantalla", BUENA not in todo + texto and suya["API_TOKEN"] not in todo and "mi-token-secreto" not in todo + texto + json.dumps(d.secretos))
check("a GitHub solo sube la lista", [a for a in d.comandos if a[:2] in (["git", "add"], ["git", "commit"])] == [["git", "add", "--", pe.LISTA], ["git", "commit", "-q", "-m", "instancias: agregar ana", "--", pe.LISTA]])
publico = (raiz / pe.LISTA).read_text(encoding="utf-8")
check("la lista no lleva su clave ni sus datos", suya["API_TOKEN"] not in publico and "presion" not in publico and "88" not in publico, publico)
check("su config va a su base: cuidados, sin deficit y con su semana 1", d.config["cuidados"] == ["principiante", "presion", "apetito"] and d.config["kcal_deficit"] == 0 and d.config["mes_inicio"] == pe.primer_lunes(date.today()).isoformat() and d.config["split"] == "full_body", d.config)
check("avisa que primero el medico", "médico" in texto)
check("deja listo el mensaje para mandarle", suya["API_TOKEN"] in (raiz / "instancias/ana/para_compartir.txt").read_text(encoding="utf-8"))

otra = Doble(["ana", "", "llave-ajena-" + "a" * 40, "n"], [[{"id": "c2", "name": "Otra"}]])
with ensayo(otra, carpeta_con := carpeta("ajena")) as salida:
    (carpeta_con / "instancias/ana").mkdir()
    (carpeta_con / "instancias/ana/config_usuario.json").write_text("{}", encoding="utf-8")
    codigo = pe.main(["nueva"])
check("si la llave es de otra cuenta, no guarda ni publica nada", codigo == 1 and not otra.secretos and not any(a[:2] == ["git", "push"] for a in otra.comandos), salida.getvalue()[-300:])

# otra vez con el mismo nombre: retoma sin pedir nada mas
d2 = Doble(["ana"], secretos=[pe.LLAVE, pe.CUENTA])
d2.config = {"enfoque": "ya estaba"}
with ensayo(d2, raiz) as salida:
    codigo = pe.main(["nueva"])
check("volver a correrlo retoma: misma clave, misma config y sin pedir la cuenta", codigo == 0 and pe.lee_env(raiz / "instancias/ana/motor.env") == suya and d2.config == {"enfoque": "ya estaba"} and not d2.pedidos, salida.getvalue()[-400:])

# la segunda persona no vuelve a pedir la cuenta
d3 = Doble(["luis2", "h", "30", "175", "72", "2", "n", "n", "n", "n", "s", "900"], secretos=[pe.LLAVE, pe.CUENTA])
with ensayo(d3, raiz) as salida:
    codigo = pe.main(["nueva"])
check("otra persona usa la misma cuenta, con otra clave", codigo == 0 and pe.lee_env(raiz / "instancias/luis2/motor.env")["API_BASE_URL"] == "https://gym-luis2.mis-apps.workers.dev/api" and pe.lee_env(raiz / "instancias/luis2/motor.env")["API_TOKEN"] != suya["API_TOKEN"], salida.getvalue()[-400:])
check("sin cuidados: plan normal y deficit moderado", d3.config["cuidados"] == [] and d3.config["split"] == "upper_lower" and d3.config["kcal_deficit"] == 300)

# si algo falla se dice y se para
d4 = Doble(["ana"], secretos=[pe.LLAVE, pe.CUENTA], corridas=["failure"])
with ensayo(d4, raiz) as salida:
    codigo = pe.main(["nueva"])
check("si la publicacion falla, se detiene y dice donde mirar", codigo == 1 and "github.example" in salida.getvalue() and "Lo tuyo sigue igual" in salida.getvalue())
sucio = Doble(["ana"])
sucio.correr = lambda args, entrada=None, _c=sucio.correr: subprocess.CompletedProcess(args, 0, "feat: algo mio a medias", "") if args[:2] == ["git", "log"] else _c(args, entrada)
with ensayo(sucio, raiz) as salida:
    codigo = pe.main(["nueva"])
check("con cambios tuyos sin subir, no publica nada", codigo == 1 and not any(a[:2] == ["git", "push"] for a in sucio.comandos))

d5 = Doble([])
d5.config = {"enfoque": "recomposicion", "kcal_deficit": 0}
with ensayo(d5, raiz) as salida:
    codigos = [pe.main(["poner", "ana", "kcal_deficit", "300"]), pe.main(["poner", "ana", "kcal_defisit", "300"]), pe.main(["poner", "ana", "cuidados", "presion,todo"]), pe.main(["poner", "ana"])]
check("poner cambia un dato, y uno mal escrito no pasa", codigos == [0, 1, 1, 2] and d5.config == {"enfoque": "recomposicion", "kcal_deficit": 300}, (codigos, d5.config))

print(f"\nRESULTADO: {'todas las pruebas pasaron' if not FALLAS else f'{len(FALLAS)} FALLARON: ' + '; '.join(FALLAS)}")
sys.exit(1 if FALLAS else 0)
