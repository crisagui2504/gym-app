"""Tu config_usuario.json tambien en MySQL (InfinityFree), para correr el motor
sin VM.

GitHub Actions (nube.py) arranca cada vez en una maquina nueva y no conserva
archivos, pero la config cambia sola: el "Aplicar" del check-in de calorias
(kcal_ajuste) y tu ultimo pesaje (peso_corporal). Por eso tambien vive en la API
(get_config_motor.php / guardar_config_motor.php): se baja antes de correr el
motor y, si cambio, se sube al terminar.

La laptop (respaldo_semanal.py) usa la misma regla. Si editaste la config en el
dashboard local desde la ultima sincronizacion, gana la tuya y se sube; si no,
gana la del servidor (la que actualiza la nube). La marca `.config_sincronizada`
guarda el hash de lo ultimo que se sincronizo.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
MARCA = AQUI / ".config_sincronizada"


def _ruta_config() -> pathlib.Path:
    import config_usuario
    return config_usuario.CONFIG_PATH


def huella(cfg: dict) -> str:
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def local() -> dict | None:
    """La config del disco TAL CUAL (sin mezclar con los defaults)."""
    ruta = _ruta_config()
    try:
        cfg = json.loads(ruta.read_text(encoding="utf-8"))
        return cfg if isinstance(cfg, dict) and cfg else None
    except (OSError, ValueError):
        return None


def _escribir_local(cfg: dict) -> None:
    _ruta_config().write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


def _marca() -> str | None:
    try:
        return MARCA.read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def _marcar(cfg: dict) -> None:
    MARCA.write_text(huella(cfg), encoding="utf-8")


def bajar(sesion, base_url: str, token: str) -> tuple[bool, dict | None]:
    """(respondio, config). (True, None): el servidor aun no tiene config."""
    try:
        r = sesion.get(f"{base_url}/get_config_motor.php", headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
        j = r.json()
        if not j.get("ok"):
            return False, None
        cfg = j.get("config")
        return True, (cfg if isinstance(cfg, dict) and cfg else None)
    except Exception:  # noqa: BLE001
        return False, None


def subir(sesion, base_url: str, token: str, cfg: dict) -> bool:
    try:
        r = sesion.post(f"{base_url}/guardar_config_motor.php", json={"config": cfg},
                        headers={"X-API-Token": token}, timeout=30)
        r.raise_for_status()
        return bool(r.json().get("ok"))
    except Exception:  # noqa: BLE001
        return False


def sincronizar(sesion, base_url: str, token: str) -> str:
    """Antes de correr el motor. Devuelve que paso:
    'servidor' (se bajo), 'local' (se subio la tuya), 'igual', 'sin_servidor'
    (no respondio: se usa la del disco) o 'sin_config' (no hay en ningun lado)."""
    respondio, srv = bajar(sesion, base_url, token)
    loc = local()
    if not respondio:
        return "sin_servidor"
    if srv is None and loc is None:
        return "sin_config"
    if srv is None:                                     # primera vez: el servidor aun no tiene
        if not subir(sesion, base_url, token, loc):
            return "sin_servidor"
        _marcar(loc)
        return "local"
    if loc is not None and huella(loc) == huella(srv):
        _marcar(loc)
        return "igual"
    marca = _marca()
    if loc is not None and marca is not None and marca != huella(loc):
        # la editaste aqui (dashboard) despues de la ultima sincronizacion: gana la tuya
        if not subir(sesion, base_url, token, loc):
            return "sin_servidor"
        _marcar(loc)
        return "local"
    _escribir_local(srv)                                # sin cambios locales: manda el servidor
    _marcar(srv)
    return "servidor"


def subir_si_cambio(sesion, base_url: str, token: str) -> bool:
    """Despues de correr el motor: si la config del disco cambio (kcal, peso), se sube."""
    loc = local()
    if loc is None or huella(loc) == _marca():
        return False
    if subir(sesion, base_url, token, loc):
        _marcar(loc)
        return True
    return False
