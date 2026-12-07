"""El motor en GitHub Actions (.github/workflows/motor-nube.yml), sin VM.

    python nube.py semanal       rutina de la semana si falta (respaldo_semanal.py)
    python nube.py datos         refresco cada 3 h (exportar_local.py: check-in, reloj, peso)
    python nube.py recordatorio  aviso de las 18:00 si hoy toca gym (recordatorio.py)
    python nube.py prueba        InfinityFree acepta a GitHub? (sin datos tuyos)

EL REPO ES PUBLICO: cualquiera puede ver los registros de Actions. Por eso aqui
nada imprime tus datos (pesos, sueno, plan): la salida del motor va a un archivo
del runner, que se borra al terminar, y solo se muestra "OK" o el TIPO de error
con archivo y linea (nunca su mensaje, que podria traer un dato).

La config (config_usuario.json) se baja de MySQL al empezar y se sube si cambio
(config_nube.py): Actions no conserva archivos entre corridas.
"""
from __future__ import annotations

import contextlib
import os
import pathlib
import sys
import tempfile
import time
import traceback

AQUI = pathlib.Path(__file__).resolve().parent
API_PUBLICA = "https://aguilarmunoz.infinityfree.me/api"   # la misma que trae la app (no es secreta)


def aviso(nivel: str, texto: str) -> None:
    """Linea visible en el resumen de Actions (::notice:: / ::error::)."""
    print(f"::{nivel}::{texto}", flush=True)


def resumen_error(e: BaseException) -> str:
    """Tipo de error y donde paso, SIN el mensaje (puede traer datos tuyos)."""
    marcos = [f"{pathlib.Path(m.filename).name}:{m.lineno} {m.name}"
              for m in traceback.extract_tb(e.__traceback__)
              if "site-packages" not in m.filename][-4:]
    return f"{type(e).__name__} en " + " <- ".join(reversed(marcos)) if marcos else type(e).__name__


def prueba() -> int:
    """InfinityFree tiene un antibot; desde la VM de Azure se pasaba. Aqui se
    comprueba desde GitHub: sin token la API debe contestar 401 en JSON."""
    from dotenv import load_dotenv
    load_dotenv(AQUI / ".env", override=True)
    import planificar as pl
    base = (os.getenv("API_BASE_URL") or API_PUBLICA).rstrip("/")
    sesion = pl.sesion_infinityfree(base)

    def _json(r):
        try:
            j = r.json()
            return j if isinstance(j, dict) else None
        except ValueError:
            return None

    # el antibot, con un endpoint que existe desde siempre (sin token: 401 en JSON)
    r = sesion.get(f"{base}/get_rutina_hoy.php", timeout=30)
    if _json(r) is None:
        reto = "aes.js" in r.text or "__test" in r.text
        aviso("error", "InfinityFree NO deja pasar a GitHub: " + ("su antibot no se resolvio" if reto else f"HTTP {r.status_code} en HTML"))
        return 1
    aviso("notice", f"InfinityFree deja pasar a GitHub (sin token: HTTP {r.status_code} en JSON)")
    token = os.getenv("API_TOKEN")
    if not token:
        return 0
    r = sesion.get(f"{base}/get_rutina_hoy.php", headers={"X-API-Token": token}, timeout=30)
    ok = r.status_code == 200 and bool((_json(r) or {}).get("ok"))
    aviso("notice" if ok else "error", "token del secreto MOTOR_ENV: " + ("valido" if ok else f"rechazado (HTTP {r.status_code})"))
    if not ok:
        return 1
    r = sesion.get(f"{base}/get_config_motor.php", headers={"X-API-Token": token}, timeout=30)
    j = _json(r)
    if j is None:
        aviso("error", f"get_config_motor.php no responde (HTTP {r.status_code}): falta que termine el despliegue")
        return 1
    aviso("notice", "config en MySQL: " + ("si" if j.get("config") is not None else "todavia no (subela desde la laptop)"))
    return 0


def _correr(tarea: str) -> int:
    from dotenv import load_dotenv
    load_dotenv(AQUI / ".env", override=True)
    import config_nube
    import planificar as pl
    base, token = pl.api_config()
    sesion = pl.sesion_infinityfree(base)
    estado = config_nube.sincronizar(sesion, base, token)
    print(f"config: {estado}")
    if estado in ("sin_config", "sin_servidor"):
        # sin tu config el motor usaria los valores por defecto: mejor no hacer nada
        raise RuntimeError("config no disponible")
    if tarea == "semanal":
        import respaldo_semanal
        codigo = respaldo_semanal.main()
    elif tarea == "datos":
        import exportar_local
        exportar_local.main()
        codigo = 0
    elif tarea == "recordatorio":
        import recordatorio
        codigo = recordatorio.main()
    else:
        raise ValueError("tarea desconocida")
    print("config subida" if config_nube.subir_si_cambio(sesion, base, token) else "config sin cambios")
    return int(codigo or 0)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    tarea = argv[0] if argv else ""
    if tarea not in ("semanal", "datos", "recordatorio", "prueba"):
        print(__doc__)
        return 2
    os.chdir(AQUI)
    inicio = time.time()
    registro = pathlib.Path(tempfile.gettempdir()) / f"motor-{tarea}.log"
    try:
        # todo lo que imprime el motor va al archivo del runner, nunca al registro publico
        with registro.open("w", encoding="utf-8") as f, contextlib.redirect_stdout(f), contextlib.redirect_stderr(f):
            codigo = prueba() if tarea == "prueba" else _correr(tarea)
    except Exception as e:  # noqa: BLE001
        aviso("error", f"{tarea}: {resumen_error(e)}")
        return 1
    if tarea == "prueba":                     # sus avisos no llevan datos: se muestran
        print(registro.read_text(encoding="utf-8"), end="")
    segundos = round(time.time() - inicio)
    if codigo == 0:
        aviso("notice", f"{tarea}: OK ({segundos} s)")
    else:
        aviso("error", f"{tarea}: termino con codigo {codigo} ({segundos} s)")
    return codigo


if __name__ == "__main__":
    sys.exit(main())
