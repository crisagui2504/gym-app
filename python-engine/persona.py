"""Las copias de OTRAS personas, en Cloudflare, manejadas desde esta laptop. Guia: docs/NUEVO_USUARIO.md

    python persona.py nueva                            asistente (lo abre "Nuevo usuario.bat")
    python persona.py ver ana                          su config, si ya tiene rutina y menu, y un respaldo
    python persona.py poner ana menu_presupuesto 700   cambia un dato de su config
    python persona.py motor ana                        corre su motor ahora (en GitHub)
    python persona.py motor ana rehacer                igual, y rehace la rutina de esta semana
    python persona.py respaldar                        copia de los datos de todos los perfiles de este PC

No toca nada tuyo. Trabaja en instancias/<nombre>/ (git lo ignora) y con SU sitio; de tu .env
solo copia las lineas VAPID_* (las claves de los avisos), sin ensenarlas. Volver a correr
"nueva" con el mismo nombre retoma donde se quedo: no cambia su clave ni sus datos.

EL REPO ES PUBLICO: a GitHub solo llega su nombre corto y la direccion de su sitio
(instancias.json). Su config, con sus datos de salud, va directo a SU base de datos.
"""
from __future__ import annotations

import getpass
import json
import pathlib
import re
import secrets
import shutil
import subprocess
import sys
import time
import webbrowser
from datetime import date, timedelta
from urllib.parse import urlencode

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
PERSONAS = RAIZ / "instancias"
LISTA = "instancias/instancias.json"
PUBLICAR, MOTOR = "personas.yml", "motor-personas.yml"
COMMIT = "instancias: agregar"
CLAVES_PERSONA = ("cuidados", "sexo", "edad", "estatura_cm", "actividad", "kcal_deficit")

CLOUDFLARE = "https://api.cloudflare.com/client/v4"
LLAVE, CUENTA = "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"
# abre el formulario de la llave con los permisos ya marcados: solo programas y bases, nada de pagos
ENLACE_LLAVE = "https://dash.cloudflare.com/profile/api-tokens?" + urlencode({
    "permissionGroupKeys": json.dumps([{"key": "workers_scripts", "type": "edit"}, {"key": "d1", "type": "edit"},
                                       {"key": "account_settings", "type": "read"}], separators=(",", ":")),
    "accountId": "*", "zoneId": "all", "name": "GymTracker"})

# Palabras cortas, sin acentos ni enies, para una clave que se pueda dictar por telefono
PALABRAS = """
abeja abrigo aceite agua aguja ajo alba aldea alga alma almeja ancla anillo arado arco arena arpa arroz asno atun
avena avion azul bahia baile balsa bambu banco barco barro bello bolsa bosque bota brisa bronce buho burro caja calma
calle cama camino campo canoa canto capa cara carro carta casa cebra cedro cerro cesta charco cielo cine circo cisne
ciudad clase clavo cobre coco codo cofre coral corona corto costa cuadro cubo cuento cuerda cueva dado danza delta
diana dibujo disco duna eco erizo escoba espejo faro fecha feria fibra ficha fiesta firma flauta flecha flor foca
fogata fresa fruta fuego gallo gato girasol globo gorra grano grillo gruta guante guitarra harina helado hielo hilo
hoja hongo horno huerto iglu imagen isla jabon jardin jarra jirafa joya juego jugo koala lago lana lata leche letra
libro lienzo lima limpio lince lino lirio llama llave lluvia lobo loro luna madera maiz mango mano manta mapa mar
marco mesa metal miel mina molino mono monte morado moto muelle museo musica naranja nave nido nieve noche nube nuez
ola oliva onda orilla oro oso otono pala palma paloma pan panda papel parque pasto pato paz pelota perla perro pez
piano piedra pila pino pinza pista plata playa pluma polen pozo prado puente puerta pulpo queso rama rana raton red
regla remo reno rio roble roca rojo ropa rosa rueda sal salsa sandia selva semilla sendero silla sol sombra sopa taza
tarde techo tela tigre tinta toro torre trebol tren trigo trompo tulipan uva vaca valle vela verde viaje viento viola
yate yegua zorro
""".split()


class Alto(Exception):
    """Un problema que se le explica a quien corre el asistente (sin traza)."""


# ── hablar con quien lo corre ────────────────────────────────────────────────
def titulo(texto: str) -> None:
    print(f"\n{'=' * 66}\n  {texto}\n{'=' * 66}")


def pedir(pregunta: str, ejemplo: str = "", arregla=lambda t: t, aviso: str = "No puede ir vacío.") -> str:
    """Pregunta hasta tener algo valido. `arregla` devuelve el valor limpio o None."""
    while True:
        r = input(f"{pregunta}{f' (ej. {ejemplo})' if ejemplo else ''}: ").strip()
        limpio = arregla(r) if r else None
        if limpio not in (None, ""):
            return limpio
        print(f"   {aviso}")


def si_no(pregunta: str) -> bool:
    return pedir(f"{pregunta} (s/n)", arregla=lambda t: {"s": "si", "n": "no"}.get(t.lower()[:1]), aviso="Escribe s o n.") == "si"


def numero(pregunta: str, lo: float, hi: float) -> float:
    def limpia(t: str) -> float | None:
        m = re.fullmatch(r"\d+(?:[.,]\d+)?", t)
        v = float(t.replace(",", ".")) if m else None
        return v if v is not None and lo <= v <= hi else None
    return pedir(pregunta, arregla=limpia, aviso=f"Un número entre {lo} y {hi}.")


def portapapeles(borrar: bool = False) -> str:
    """Lo ultimo que se copio en Windows (o lo borra). Sin portapapeles, vacio."""
    orden = "Set-Clipboard -Value ' '" if borrar else "Get-Clipboard -Raw"
    try:
        return subprocess.run(["powershell", "-NoProfile", "-Command", orden], capture_output=True, text=True, timeout=20).stdout or ""
    except (OSError, subprocess.SubprocessError):
        return ""


def busca_llave(texto: str) -> str | None:
    """La llave de Cloudflare en lo copiado, aunque sea el comando de ejemplo de su pagina."""
    m = re.search(r"Bearer\s+([\w-]{40,200})", texto) or re.fullmatch(r"\s*[\"']?([\w-]{40,200})[\"']?\s*", texto)
    return m.group(1) if m else None


def pedir_llave() -> str:
    """Toma la llave del portapapeles: pegarla en una ventana que no la muestra fallaba sin que se notara."""
    while True:
        escrito = getpass.getpass("Copia la llave con el botón Copy y presiona Enter aquí, sin pegar nada: ")
        copiado = portapapeles()
        llave = busca_llave(escrito) or busca_llave(copiado)
        if llave:
            return llave
        print(f"   Lo que está copiado no es una llave ({len(copiado.strip())} caracteres). Presiona Copy otra vez y regresa.")


# ── lo que se limpia y lo que se genera ──────────────────────────────────────
def limpia_nombre(t: str) -> str | None:
    t = t.strip().lower()
    return t if re.fullmatch(r"[a-z][a-z0-9]{1,14}", t) else None


def nueva_clave() -> str:
    """Cuatro palabras y dos digitos (unos 38 bits): facil de copiar y, con el limite de 100,000
    visitas diarias de Cloudflare, imposible de adivinar probando. La app perdona mayusculas,
    acentos y espacios."""
    return "-".join(secrets.choice(PALABRAS) for _ in range(4)) + f"-{secrets.randbelow(90) + 10}"


def motor_env(sitio: str, clave: str, mi_env: str) -> str:
    """El .env de SU motor. Del tuyo solo pasan las claves de los avisos push."""
    vapid = [v.strip() for v in re.findall(r"^VAPID_(?:PRIVADA|PUBLICA)=.*$", mi_env, re.M)]
    return "\n".join(["# Generado por persona.py. NUNCA en GitHub.", f"API_BASE_URL={sitio}/api", f"API_TOKEN={clave}", *vapid, ""])


def lee_env(ruta: pathlib.Path) -> dict[str, str]:
    return dict(re.findall(r"^([A-Z_]+)=(.*?)\s*$", ruta.read_text(encoding="utf-8"), re.M)) if ruta.exists() else {}


def con_persona(lista: dict, nombre: str, sitio: str, principal: bool = False) -> str:
    """instancias.json con esta persona agregada (o al dia), un renglon por persona."""
    prev = next((p for p in lista.get("instancias", []) if p.get("nombre") == nombre), {})
    filas = [p for p in lista.get("instancias", []) if p.get("nombre") != nombre]
    nueva = {"nombre": nombre, "clave": nombre.upper(), "api": f"{sitio}/api"}
    if principal or prev.get("principal"):
        nueva["principal"] = True
    filas.append(nueva)
    return '{\n  "instancias": [\n' + ",\n".join("    " + json.dumps(f, ensure_ascii=False) for f in filas) + "\n  ]\n}\n"


def primer_lunes(hoy: date) -> date:
    """Su semana 1 empieza el proximo lunes (hoy, si es lunes). Lo que quede de esta semana
    tambien sale como semana 1, asi que empezar cualquier dia no se salta nada."""
    return hoy + timedelta(days=(7 - hoy.weekday()) % 7)


def preguntar_config() -> dict:
    print("Unas preguntas para armar su rutina y su menú. Las respuestas quedan en este PC y en SU base de datos.\n")
    sexo = pedir("¿Hombre o mujer? (h/m)", arregla=lambda t: {"h": "hombre", "m": "mujer"}.get(t.lower()[:1]), aviso="Escribe h o m.")
    edad = int(numero("Edad", 18, 95))
    estatura = int(numero("Estatura en cm", 130, 220))
    peso = numero("Peso en kg", 35, 250)
    actividad = ("sedentaria", "ligera", "activa")[int(numero("Fuera del gym se mueve: 1 poco, 2 regular, 3 mucho", 1, 3)) - 1]
    cuidados = [c for c, q in (
        ("principiante", "¿Nunca ha hecho pesas, o lleva años sin hacerlas?"),
        ("presion", "¿Tiene la presión alta, aunque esté controlada?"),
        ("espalda", "¿Le duele la espalda baja o la ciática?"),
        ("apetito", "¿Toma o se inyecta algo que le quita el hambre?")) if si_no(q)]
    baja = si_no("¿Quiere bajar grasa?")
    if cuidados:
        print("\n   Con esos cuidados, antes de empezar su médico tiene que estar de acuerdo.")
        if baja:
            print("   Empieza SIN quitarle calorías. Cuando su médico lo apruebe: python persona.py poner <nombre> kcal_deficit 300")
    return {
        "enfoque": "recomposicion", "split": "full_body" if cuidados else "upper_lower", "prioridades": [],
        "duracion_min": 60 if cuidados else 75, "peso_corporal": peso, "sexo": sexo, "edad": edad,
        "estatura_cm": estatura, "actividad": actividad, "cuidados": cuidados,
        "kcal_deficit": 300 if baja and not cuidados else 0,
        "menu_presupuesto": int(numero("¿Cuánto puede gastar en comida a la semana, en pesos?", 300, 5000)),
    }


# ── programas de fuera: git y gh ─────────────────────────────────────────────
def correr(args: list[str], entrada: str | None = None) -> subprocess.CompletedProcess:
    """Los secretos van SIEMPRE por la entrada estandar: en los argumentos los veria cualquier programa."""
    return subprocess.run(args, input=entrada, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=RAIZ)


def revisar_equipo() -> None:
    for programa, para in (("git", "subir la lista"), ("gh", "guardar los secretos")):
        if not shutil.which(programa):
            raise Alto(f"falta el programa '{programa}' en este PC (es para {para}).")
    if correr(["gh", "auth", "status"]).returncode:
        raise Alto("GitHub no reconoce esta sesión. Corre `gh auth login` y vuelve a intentar.")
    if correr(["git", "branch", "--show-current"]).stdout.strip() != "main":
        raise Alto("la carpeta no está en la rama main.")
    if correr(["git", "pull", "--ff-only", "-q"]).returncode:
        raise Alto("no se pudo poner al día la carpeta (git pull). Revisa tu internet.")
    if [t for t in sin_subir() if not t.startswith(COMMIT)]:
        raise Alto("hay cambios tuyos en main que no están en GitHub. Súbelos primero, para no publicarlos sin querer.")


def sin_subir() -> list[str]:
    """Los commits de main que aun no estan en GitHub (sus titulos)."""
    return correr(["git", "log", "--format=%s", "origin/main..HEAD"]).stdout.splitlines()


def guardar_secreto(nombre: str, valor: str) -> None:
    r = correr(["gh", "secret", "set", nombre], valor)
    if r.returncode:
        raise Alto(f"GitHub no guardó el secreto {nombre}: {r.stderr.strip()[:200]}")
    print(f"   Secreto guardado en GitHub: {nombre}")


def publicar(nombre: str, sitio: str, principal: bool = False) -> str | None:
    """Agrega a la persona a la lista y la sube. Devuelve el commit, o None si ya estaba en GitHub."""
    ruta = RAIZ / LISTA
    antes = ruta.read_text(encoding="utf-8")
    texto = con_persona(json.loads(antes), nombre, sitio, principal=principal)
    if texto != antes:
        ruta.write_text(texto, encoding="utf-8", newline="\n")
    pasos = []
    if correr(["git", "status", "--porcelain", "--", LISTA]).stdout.strip():
        # solo ese archivo, aunque haya otros cambios a medias en la carpeta
        pasos = [["git", "add", "--", LISTA], ["git", "commit", "-q", "-m", f"{COMMIT} {nombre}", "--", LISTA]]
    if not pasos and not sin_subir():
        return None
    for args in (*pasos, ["git", "push", "-q", "origin", "HEAD:main"]):
        r = correr(args)
        if r.returncode:
            raise Alto(f"falló `{' '.join(args[:2])}`: {r.stderr.strip()[-300:]}")
    return correr(["git", "rev-parse", "HEAD"]).stdout.strip()


def _corridas(workflow: str, *filtro: str) -> list[dict]:
    r = correr(["gh", "run", "list", "--workflow", workflow, "--limit", "1", "--json", "databaseId,status,conclusion,url", *filtro])
    return json.loads(r.stdout or "[]") if r.returncode == 0 else []


def esperar(workflow: str, *filtro: str, distinta_de: int | None = None, minutos: float = 25, cada: float = 15) -> dict:
    """Espera a que termine la corrida de GitHub que cumpla el filtro (y no sea la de antes)."""
    fin = time.time() + minutos * 60
    print("   trabajando", end="", flush=True)
    while time.time() < fin:
        c = next(iter(_corridas(workflow, *filtro)), None)
        if c and c["databaseId"] != distinta_de and c["status"] == "completed":
            print(" listo" if c["conclusion"] == "success" else " falló")
            return c
        print(".", end="", flush=True)
        time.sleep(cada)
    print()
    raise Alto(f"GitHub no terminó en {minutos} minutos. Míralo en la pestaña Actions y vuelve a correr esto.")


def correr_en_github(workflow: str, *extra: str) -> dict:
    previa = next(iter(_corridas(workflow, "--event", "workflow_dispatch")), {}).get("databaseId")
    r = correr(["gh", "workflow", "run", workflow, "--ref", "main", *extra])
    if r.returncode:
        raise Alto(f"GitHub no quiso correr {workflow}: {r.stderr.strip()[:200]}")
    return esperar(workflow, "--event", "workflow_dispatch", distinta_de=previa)


# ── la cuenta de Cloudflare: una sola, para todas las copias ─────────────────
def cloudflare(metodo: str, ruta: str, llave: str, **kw) -> object:
    import requests
    try:
        j = requests.request(metodo, CLOUDFLARE + ruta, headers={"Authorization": f"Bearer {llave}"}, timeout=30, **kw).json()
    except (requests.RequestException, ValueError):
        raise Alto("Cloudflare no contestó. Revisa tu internet.") from None
    if not j.get("success"):
        raise Alto("Cloudflare dice: " + ("; ".join(str(e.get("message")) for e in j.get("errors") or []) or "error sin explicación"))
    return j.get("result")


def subdominio() -> str | None:
    """El nombre de tu cuenta en workers.dev, si ya hay alguna copia (publicada o a medias)."""
    textos = [(RAIZ / LISTA).read_text(encoding="utf-8")] + [p.read_text(encoding="utf-8") for p in PERSONAS.glob("*/motor.env")]
    m = re.search(r"https://gym-[a-z0-9]+\.([a-z0-9-]+)\.workers\.dev/api", "\n".join(textos))
    return m.group(1) if m else None


def conectar_cuenta(nombre: str) -> str:
    """Guarda la llave de tu cuenta en los secretos de GitHub y devuelve su nombre en workers.dev."""
    puestos = set(correr(["gh", "secret", "list", "--json", "name", "--jq", ".[].name"]).stdout.split())
    sub = subdominio()
    if sub and {LLAVE, CUENTA} <= puestos:
        print("   Ya estaba conectada.")
        return sub
    print("Solo se hace una vez; sirve para todas las copias. Es gratis y no pide tarjeta.\n\n"
          "  1. Crea tu cuenta en https://dash.cloudflare.com/sign-up y abre el correo que te manda para verificarla.\n"
          "  2. Vuelve aquí y presiona Enter: se abre la página para crear una llave, con los permisos ya marcados.\n"
          "  3. Abajo de esa página: Continue to summary -> Create Token -> Copy.\n")
    input("Enter para abrir la página de la llave: ")
    webbrowser.open(ENLACE_LLAVE)
    print(f"   (si no se abrió: {ENLACE_LLAVE})\n")
    while True:
        llave = pedir_llave()
        try:
            cuentas = cloudflare("GET", "/accounts", llave)
            if cuentas:
                break
            print("   Esa llave no ve ninguna cuenta. Créala otra vez con el enlace de arriba.")
        except Alto as e:
            print(f"   {e}")
    cuenta = cuentas[0]
    if len(cuentas) > 1:
        for i, c in enumerate(cuentas, 1):
            print(f"   {i}. {c['name']}")
        cuenta = cuentas[int(numero("¿Cuál?", 1, len(cuentas))) - 1]
    elif not si_no(f"Se va a publicar en la cuenta de Cloudflare «{cuenta['name']}». ¿Es la correcta?"):
        raise Alto("esa llave es de otra cuenta. Entra a la correcta en el navegador y vuelve a correr esto.")
    ruta = f"/accounts/{cuenta['id']}/workers/subdomain"
    try:
        sub = (cloudflare("GET", ruta, llave) or {}).get("subdomain")
    except Alto:
        sub = None                                   # cuenta nueva: todavia no tiene
    while not sub:
        elegido = pedir(f"Nombre para tu cuenta, sale en la dirección (gym-{nombre}.ESTE.workers.dev)", "mis-apps",
                        lambda t: t.lower() if re.fullmatch(r"[a-z0-9]([a-z0-9-]{1,40}[a-z0-9])", t.lower()) else None,
                        "Letras, números y guiones, de 3 a 42.")
        try:
            sub = (cloudflare("PUT", ruta, llave, json={"subdomain": elegido}) or {}).get("subdomain") or elegido
        except Alto as e:
            print(f"   {e} Prueba con otro.")
    guardar_secreto(LLAVE, llave)
    portapapeles(borrar=True)
    guardar_secreto(CUENTA, cuenta["id"])
    return sub


# ── su sitio ─────────────────────────────────────────────────────────────────
RESPALDOS = 12          # las ultimas 12 copias de cada quien


class Sitio:
    """Su API, con SU clave. Nunca usa tu .env."""

    def __init__(self, nombre: str) -> None:
        env = lee_env(PERSONAS / nombre / "motor.env")
        if not env:
            raise Alto(f"no encuentro a '{nombre}' en este PC (falta instancias/{nombre}/motor.env).")
        self.nombre, self.base, self.clave = nombre, env["API_BASE_URL"], env["API_TOKEN"]
        import planificar as pl
        self.sesion = pl.sesion_infinityfree(self.base)

    def pide(self, archivo: str, metodo: str = "GET", **kw) -> tuple[int, dict]:
        r = self.sesion.request(metodo, f"{self.base}/{archivo}.php", headers={"X-API-Token": self.clave}, timeout=60, **kw)
        try:
            j = r.json()
        except ValueError:
            j = {}
        return r.status_code, j if isinstance(j, dict) else {}

    def config(self) -> dict | None:
        import config_nube
        respondio, cfg = config_nube.bajar(self.sesion, self.base, self.clave)
        if not respondio:
            raise Alto("su sitio no contestó. Intenta otra vez en unos minutos.")
        return cfg

    def subir_config(self, cfg: dict) -> None:
        import config_nube
        # recien publicada, la app tarda unos segundos en llegar a toda la red de Cloudflare y puede fallar
        for espera in (5, 10, 20, 30, 0):
            if config_nube.subir(self.sesion, self.base, self.clave, cfg):
                break
            if not espera:
                raise Alto("su sitio no guardó la config. Intenta otra vez en unos minutos.")
            time.sleep(espera)
        (PERSONAS / self.nombre / "config_usuario.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    def estado(self) -> dict:
        """Cuantos dias de esta semana tienen rutina, y si ya hay menu."""
        lunes = date.today() - timedelta(days=date.today().weekday())
        fechas = [(lunes + timedelta(days=i)).isoformat() for i in range(7)]
        return {"dias_con_rutina": sum(bool(self.pide("get_rutina_hoy", params={"fecha": f})[1].get("rutina")) for f in fechas),
                "menu": bool(self.pide("get_menu")[1].get("menu"))}

    def respaldar(self) -> pathlib.Path:
        """Copia de sus datos en este PC. Cloudflare ademas puede regresar su base a cualquier momento de los ultimos 7 dias."""
        r = self.sesion.get(f"{self.base}/exportar_csv.php", headers={"X-API-Token": self.clave}, timeout=60)
        datos = {"config": self.config(), "historial_csv": r.text, "peso": self.pide("get_peso", params={"dias": 3650})[1].get("pesos"),
                 "nutricion": self.pide("get_nutricion", params={"dias": 180})[1].get("dias"),
                 "encuesta": self.pide("get_feedback", params={"dias": 730})[1].get("feedback")}
        ruta = PERSONAS / self.nombre / "respaldos" / f"{date.today().isoformat()}.json"
        ruta.parent.mkdir(exist_ok=True)
        ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        for vieja in sorted(ruta.parent.glob("20??-??-??.json"))[:-RESPALDOS]:
            vieja.unlink()
        return ruta


def preparar_base(s: Sitio, cfg: dict, hoy: date | None = None) -> None:
    """Sube su config a SU base, solo si todavia no tiene."""
    if s.pide("get_config_motor")[0] == 401:
        raise Alto("su sitio tiene otra clave. Vuelve a correr el asistente para publicarla de nuevo.")
    if s.config() is None:
        s.subir_config({**cfg, "mes_inicio": primer_lunes(hoy or date.today()).isoformat()})
        print("   Su config: subida")
    else:
        print("   Su config: ya estaba, no se toca")


# ── comandos ─────────────────────────────────────────────────────────────────
def nueva() -> None:
    titulo("Nueva persona en GymTracker")
    revisar_equipo()

    titulo("1/4  Quién es")
    nombre = pedir("Nombre corto, sin espacios ni acentos (se ve en internet: puede ser un apodo)", "ana", limpia_nombre,
                   "De 2 a 15 letras minúsculas o números, empezando con letra.")
    carpeta = PERSONAS / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta_cfg, ruta_env = carpeta / "config_usuario.json", carpeta / "motor.env"
    if ruta_cfg.exists():
        cfg = json.loads(ruta_cfg.read_text(encoding="utf-8"))
        print(f"   Sus respuestas ya están en instancias/{nombre}/config_usuario.json: se usan esas.")
    else:
        cfg = preguntar_config()
        ruta_cfg.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    titulo("2/4  Tu cuenta de Cloudflare")
    sitio = f"https://gym-{nombre}.{conectar_cuenta(nombre)}.workers.dev"
    clave = lee_env(ruta_env).get("API_TOKEN") or nueva_clave()
    mi_env = AQUI / ".env"
    ruta_env.write_text(motor_env(sitio, clave, mi_env.read_text(encoding="utf-8") if mi_env.exists() else ""), encoding="utf-8")

    titulo("3/4  Publicar sus dos apps (unos 8 minutos)")
    guardar_secreto(f"MOTOR_ENV_{nombre.upper()}", ruta_env.read_text(encoding="utf-8"))
    commit = publicar(nombre, sitio)
    corrida = esperar(PUBLICAR, "--event", "push", "--commit", commit) if commit else correr_en_github(PUBLICAR)
    if corrida["conclusion"] != "success":
        raise Alto(f"algo falló al publicar: {corrida['url']}\nLo tuyo sigue igual. Cuando se corrija, vuelve a correr el asistente.")

    titulo("4/4  Su primera rutina y su menú")
    terminar(nombre, sitio, clave, cfg)


def terminar(nombre: str, sitio: str, clave: str, cfg: dict) -> None:
    """Lo que sigue a publicar: su config, su primera semana y el mensaje para mandarle."""
    s = Sitio(nombre)
    preparar_base(s, cfg)
    corrida = correr_en_github(MOTOR, "-f", "tarea=auto")
    if corrida["conclusion"] != "success" or not s.estado()["dias_con_rutina"]:
        raise Alto(f"su motor no terminó bien: {corrida['url']}")

    mensaje = (f"Tu app: {sitio}\nTu clave: {clave}\n\n"
               "1. Abre el enlace en tu celular (Samsung y otros Android: Chrome; iPhone: Safari) y pega tu clave.\n"
               "2. Agrégala a tu pantalla. Android: los tres puntos de arriba -> Agregar a la pantalla principal -> Instalar.\n"
               "   iPhone: Compartir -> Agregar a inicio.\n"
               "3. Abre la app desde ese icono. Si te pide la clave otra vez, pégala: es la última.\n"
               "Tu comida está abajo, en el botón Comida.\n")
    (PERSONAS / nombre / "para_compartir.txt").write_text(mensaje, encoding="utf-8")
    titulo(f"LISTO. Mándale esto a {nombre} (también queda en instancias/{nombre}/para_compartir.txt)")
    print(mensaje)


def _resumen(e: dict) -> str:
    return f"Rutina esta semana: {e['dias_con_rutina']} de 7 días   Menú: {'sí' if e['menu'] else 'todavía no'}"


def ver(nombre: str) -> None:
    s = Sitio(nombre)
    print(json.dumps(s.config() or {}, indent=2, ensure_ascii=False))
    print(f"\n{_resumen(s.estado())}\nRespaldo: {s.respaldar()}")


def interpreta(clave: str, texto: str, ejemplo: object) -> object:
    """El valor escrito en la consola, con el tipo que usa el motor."""
    if isinstance(ejemplo, list) or clave == "cuidados":
        return [x.strip() for x in texto.split(",") if x.strip()]
    if texto.lower() in ("si", "sí", "no"):
        return texto.lower() != "no"
    try:
        return json.loads(texto)
    except ValueError:
        return texto


def poner(nombre: str, clave: str, texto: str) -> None:
    import cuidados
    from config_usuario import DEFAULT_CONFIG
    if clave not in DEFAULT_CONFIG and clave not in CLAVES_PERSONA:
        raise Alto(f"'{clave}' no es un dato de la config. Los que hay: {', '.join(sorted({*DEFAULT_CONFIG, *CLAVES_PERSONA}))}")
    valor = interpreta(clave, texto, DEFAULT_CONFIG.get(clave))
    if clave == "cuidados" and set(valor) - set(cuidados.POSIBLES):
        raise Alto(f"cuidados puede llevar: {', '.join(cuidados.POSIBLES)}")
    s = Sitio(nombre)
    cfg = s.config()
    if cfg is None:
        raise Alto("todavía no tiene config: termina el asistente.")
    s.subir_config({**cfg, clave: valor})
    print(f"{clave}: {cfg.get(clave)} -> {valor}\nEntra en su próxima rutina. Para verlo ya: python persona.py motor {nombre} rehacer")


def motor(nombre: str, tarea: str = "auto") -> None:
    s = Sitio(nombre)
    corrida = correr_en_github(MOTOR, "-f", f"tarea={tarea}")
    if corrida["conclusion"] != "success":
        raise Alto(f"su motor no terminó bien: {corrida['url']}")
    print(_resumen(s.estado()))


def respaldar() -> None:
    """Todos los perfiles de este PC. Lo corre cada semana respaldo_semanal.bat (Programador de tareas)."""
    fallaron = []
    for env in sorted(PERSONAS.glob("*/motor.env")):
        try:
            print(f"{env.parent.name}: {Sitio(env.parent.name).respaldar().name}")
        except Exception as e:  # noqa: BLE001 - que uno falle no deja sin respaldo a los demas
            fallaron.append(env.parent.name)
            print(f"{env.parent.name}: no se pudo ({e.__class__.__name__})")
    if fallaron:
        raise Alto(f"sin respaldo nuevo: {', '.join(fallaron)}")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    comandos = {"nueva": (nueva, 0, 0), "ver": (ver, 1, 1), "poner": (poner, 3, 3), "motor": (motor, 1, 2), "respaldar": (respaldar, 0, 0)}
    accion, lo, hi = comandos.get(argv[0] if argv else "", (None, 0, 0))
    if accion is None or not lo <= len(argv) - 1 <= hi:
        print(__doc__)
        return 2
    try:
        accion(*argv[1:])
        return 0
    except Alto as e:
        print(f"\nALTO: {e}")
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado. Lo que ya se hizo se conserva: vuelve a correrlo cuando quieras.")
    return 1


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    sys.exit(main())
