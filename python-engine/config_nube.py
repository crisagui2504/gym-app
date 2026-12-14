"""Tu config_usuario.json tambien en MySQL: la nube y la laptop usan la misma.

El motor corre en GitHub Actions (nube.py), que arranca cada vez en una maquina
nueva y no conserva archivos. Pero la config cambia sola: el "Aplicar" del
check-in de calorias (kcal_ajuste), tu ultimo pesaje (peso_corporal) y la marca
del recordatorio. Por eso vive en la API (get_config_motor.php /
guardar_config_motor.php) y todos la sincronizan:
  - la nube, antes y despues de cada corrida;
  - el dashboard de la laptop, al abrirlo y despues de cada cambio;
  - el respaldo de la laptop (respaldo_semanal.py), cada vez que corre.

Si los dos lados cambiaron algo, se MEZCLA campo por campo: lo que editaste aqui
desde la ultima sincronizacion gana y lo demas queda como en el servidor. Asi,
cambiar la duracion en el dashboard no borra el ajuste de calorias que aplico la
nube. `.config_sincronizada` guarda la ultima config en la que coincidieron.
"""
from __future__ import annotations

import json
import pathlib
import threading

AQUI = pathlib.Path(__file__).resolve().parent
BASE = AQUI / ".config_sincronizada"
_CANDADO = threading.Lock()         # dos cambios seguidos en el dashboard no se cruzan


def _ruta_config() -> pathlib.Path:
    import config_usuario
    return config_usuario.CONFIG_PATH


def _leer(ruta: pathlib.Path) -> dict | None:
    try:
        cfg = json.loads(ruta.read_text(encoding="utf-8"))
        return cfg if isinstance(cfg, dict) and cfg else None
    except (OSError, ValueError):
        return None


def _escribir(ruta: pathlib.Path, cfg: dict) -> None:
    ruta.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")


def local() -> dict | None:
    """La config del disco TAL CUAL (sin mezclar con los defaults)."""
    return _leer(_ruta_config())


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


def mezclar(loc: dict, srv: dict, base: dict | None) -> dict:
    """La del servidor + lo que se edito aqui desde `base` (la ultima en comun).
    Sin `base` no se sabe que se edito: manda el servidor."""
    if base is None:
        return dict(srv)
    editado = {k: v for k, v in loc.items() if (k in base and v != base[k]) or k not in srv}
    return {**srv, **editado}


def sincronizar(sesion, base_url: str, token: str) -> str:
    """Deja igual la del disco y la del servidor. Devuelve que paso:
    'servidor' (se bajo), 'local' (se subio lo editado aqui), 'igual',
    'sin_servidor' (no respondio: el disco no se toca) o 'sin_config'."""
    with _CANDADO:
        respondio, srv = bajar(sesion, base_url, token)
        loc = local()
        if not respondio:
            return "sin_servidor"
        if srv is None and loc is None:
            return "sin_config"
        if loc is None:                                 # maquina nueva (siempre en la nube)
            _escribir(_ruta_config(), srv)
            _escribir(BASE, srv)
            return "servidor"
        final = loc if srv is None else mezclar(loc, srv, _leer(BASE))
        if final != srv and not subir(sesion, base_url, token, final):
            return "sin_servidor"
        estado = "igual" if loc == srv else "local" if final != srv else "servidor"
        if final != loc:
            _escribir(_ruta_config(), final)
        _escribir(BASE, final)
        return estado


def subir_si_cambio(sesion, base_url: str, token: str) -> bool:
    """Despues de correr el motor: si cambio la config del disco (kcal, peso), se sube."""
    loc = local()
    if loc is None or loc == _leer(BASE):
        return False
    return sincronizar(sesion, base_url, token) == "local"


def alinear() -> str:
    """sincronizar() abriendo la sesion. Nunca lanza: la usan el dashboard y el
    respaldo de la laptop, que deben funcionar tambien sin internet."""
    try:
        import planificar as pl
        base_url, token = pl.api_config()
        return sincronizar(pl.sesion_infinityfree(base_url), base_url, token)
    except Exception:  # noqa: BLE001
        return "sin_servidor"
