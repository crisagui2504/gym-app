"""Configuracion del usuario, persistida en config_usuario.json.

Esto es lo que hace la app "permanente": el enfoque elegido desde el dashboard
se guarda en disco y tanto el dashboard como planificar.py lo leen al arrancar.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import threading
from datetime import date, timedelta

CONFIG_PATH = pathlib.Path(__file__).resolve().parent / "config_usuario.json"

DEFAULT_CONFIG: dict = {
    "enfoque": "recomposicion",
    "split": "upper_lower",
    "prioridades": ["hombros", "cuadriceps"],
    "peso_corporal": 75,
    "duracion_min": 90,  # 60 | 75 | 90 | 120 -> ajusta cuantos ejercicios por dia
    "tema": "oscuro",    # "oscuro" | "claro"
    "equipo_excluido": [],  # equipo que tu gym NO tiene: "barra" | "mancuerna" | "polea" | "maquina"
    # Deporte fuera del gym (basquet, futbol...). Es un dato de tu semana, no del
    # split, asi que vive aqui. El generador lo pinta como dia propio y NO manda
    # cardio encima: el deporte ya es el acondicionamiento. dias: 1=Lun..7=Dom.
    "deporte": None,     # p.ej. {"nombre": "Basquetbol", "dias": [2, 4], "minutos": 90}
    # Mancuernas que HAY en tu gym (kg de UNA). El motor solo prescribe pesos de
    # esta lista (registrados como la SUMA de las dos). None = de 1 en 1 kg hasta
    # 10 y de 2.5 en 2.5 despues.
    "mancuernas_kg": None,
    # Ejercicios que haces en MAQUINA ASISTIDA: lo que registras es la AYUDA
    # (mas kg = mas facil). El motor trabaja con la carga real (peso corporal -
    # ayuda) y te devuelve la ayuda. p.ej. ["Dominadas", "Fondos en Paralelas"]
    "asistidas": [],
    "paso_asistencia_kg": 5,   # salto de la placa de la maquina asistida
    # Calorias adaptativas (nutricion.py): ajustes que ACEPTASTE en el dashboard
    # sobre el punto de partida del enfoque, y cuando (se reevalua a las 2 semanas).
    "kcal_ajuste": 0,
    "kcal_ajuste_fecha": None,
    # Menu semanal (menu.py): lo que no comes (ids de alimentos_mx o grupos:
    # "carnes", "pescado", "lacteos", "huevo"), si se permite proteina en polvo,
    # el tipo de dieta y si se carga a proteina o a carbohidratos.
    "alimentos_excluidos": [],
    "menu_suplementos": False,
    "menu_presupuesto": None,   # $ por semana para todo el hogar (None = sin tope)
    "menu_adultos": 1,          # para cuantos cocinas (contandote)
    "menu_ninos": 0,
    "menu_dieta": "mexicana",   # mexicana | dash | mediterranea
    "menu_sodio_max": 2300,     # solo DASH: 2300 o 1500 mg
    "menu_enfasis": "equilibrado",  # equilibrado | proteina | carbohidratos
    "menu_estrategia": "auto",  # auto (segun tu enfoque) | musculo | saciedad | ninguna
    "menu_sobras": True,        # la comida se cocina para 2 dias (lo que sobra es la comida de manana)
    "menu_tiendas": [],         # donde compras (productos_mx.TIENDAS); [] = todas
    "mes_inicio": None,         # lunes de la S1 si reiniciaste el mesociclo en el dashboard (manda sobre MES_INICIO del .env)
    "menu_refrigerador": [],    # ids de alimentos que YA tienes abiertos en el refri (el menu los usa primero)
    "menu_comidas_libres": [],  # ej. ["6:cena", "7:comida"]: comes fuera; lo demas de ese dia se ajusta (una por dia)
    # Ligas de resistencia (kit clasico de tubos apilables en lb: 10 lb = 4.5 kg)
    "ligas_lb": [10, 20, 30, 40, 50],
    "incluir_ligas": False,     # True = incluye ligas aunque no excluyas todo el gym
    "sin_estacion_gym": None,   # True = filtra dominadas/paralelas/banco lumbar/discos; None = auto si excluyes todo el gym
    "cardio_modo": "auto",      # "auto" | "carrera_cuerda" | "maquinas"
    "cardio_nivel": "empezando",  # de donde parte la carrera sin registros: "empezando" | "medio" | "corredor" (cardio.py)
    "cardio_objetivo": "general",  # "general" | "velocidad_resistencia" (sprints + trote que crece; cardio.py)
    # Cambios programados por fecha: [{"id": "...", "desde": "YYYY-MM-DD", "hasta": "YYYY-MM-DD", "aplicado": False, "config": {...}}]
    "cambios_programados": [],
    "config_anterior": None,
}


_VISTA = threading.local()


@contextlib.contextmanager
def vista(cfg: dict):
    """Dentro del bloque cargar_config() devuelve `cfg` (por ejemplo, la config que
    rige la semana que se planea, con su cambio programado) SIN escribirla en el
    disco. guardar_config sigue escribiendo en el archivo real."""
    previa = getattr(_VISTA, "cfg", None)
    _VISTA.cfg = dict(cfg)
    try:
        yield
    finally:
        _VISTA.cfg = previa


def cargar_config() -> dict:
    """La config (la de `vista` si hay una activa; si no, la del disco)."""
    v = getattr(_VISTA, "cfg", None)
    return dict(v) if v is not None else _leer_disco()


def _leer_disco() -> dict:
    """Lee la config del disco; completa con defaults los campos faltantes."""
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            cfg.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            pass  # config corrupta -> usa defaults
    return cfg


def guardar_config(cfg: dict) -> None:
    """Persiste la config (mezclada con la del DISCO, nunca con una vista)."""
    actual = _leer_disco()
    actual.update(cfg)
    v = getattr(_VISTA, "cfg", None)
    if v is not None:
        v.update(cfg)
    CONFIG_PATH.write_text(json.dumps(actual, indent=2, ensure_ascii=False), encoding="utf-8")


def cardio_de_carrera(cfg: dict) -> bool:
    """El cardio es de carrera + cuerda (no maquinas) si se pide, o en automatico
    con el enfoque de cardio o entrenando en casa sin el equipo del gym.
    La usan el generador (que dias) y nutricion (cuanto gastas): una sola regla."""
    modo = str(cfg.get("cardio_modo") or "auto").strip().lower()
    if modo in ("carrera_cuerda", "maquinas"):
        return modo == "carrera_cuerda"
    gym = {"barra", "mancuerna", "polea", "maquina"}
    return cfg.get("enfoque") == "cardio_recomposicion" or gym <= set(cfg.get("equipo_excluido") or [])


def _fecha_iso(valor) -> date | None:
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor)[:10]) if valor else None
    except (TypeError, ValueError):
        return None


def _restaurar(anterior: dict, hasta: date) -> dict:
    """La config de antes, pero con una S1 nueva el lunes de `hasta`: devolver
    tambien la fecha de inicio vieja retomaria un ciclo de hace semanas."""
    out = dict(anterior)
    if "mes_inicio" in out:
        out["mes_inicio"] = (hasta - timedelta(days=hasta.weekday())).isoformat()
    return out


def cambio_en_ventana(cfg: dict, fecha: date) -> dict | None:
    """Devuelve el cambio programado activo en `fecha` (desde <= fecha < hasta), si existe."""
    for c in cfg.get("cambios_programados") or []:
        if not isinstance(c, dict) or c.get("cancelado"):
            continue
        desde = _fecha_iso(c.get("desde"))
        hasta = _fecha_iso(c.get("hasta"))
        if desde and fecha >= desde and (hasta is None or fecha < hasta):
            return c
    return None


def config_para_fecha(fecha: date | None = None, cfg: dict | None = None) -> dict:
    """Config efectiva para una fecha dada (superpone cambios_programados si ya entraron
    en vigor en `fecha`, o restaura config_anterior si el periodo `hasta` ya concluyo)."""
    base = dict(DEFAULT_CONFIG)
    base.update(cfg if cfg is not None else _leer_disco())
    if fecha is None:
        return base
    activo = cambio_en_ventana(base, fecha)
    if activo and isinstance(activo.get("config"), dict):
        out = dict(base)
        out.update(activo["config"])
        return out
    # Si un cambio temporal ya estaba aplicado en disco y `fecha >= hasta`, vuelve a config_anterior
    for c in base.get("cambios_programados") or []:
        if not isinstance(c, dict) or c.get("cancelado"):
            continue
        hasta = _fecha_iso(c.get("hasta"))
        if c.get("aplicado") and not c.get("finalizado") and hasta and fecha >= hasta:
            ant = base.get("config_anterior")
            if isinstance(ant, dict):
                out = dict(base)
                out.update(_restaurar(ant, hasta))
                return out
    return base


def aplicar_cambios_vencidos(hoy: date | None = None) -> list[str]:
    """Promueve a config_usuario.json cualquier cambio_programado cuya fecha `desde`
    ya llego (o restaura `config_anterior` si `hasta` ya vencio). Idempotente."""
    ref = hoy or date.today()
    actual = _leer_disco()
    cambios = actual.get("cambios_programados")
    if not isinstance(cambios, list) or not cambios:
        return []
    mensajes: list[str] = []
    modificado = False
    for c in cambios:
        if not isinstance(c, dict) or c.get("cancelado"):
            continue
        desde = _fecha_iso(c.get("desde"))
        hasta = _fecha_iso(c.get("hasta"))
        nuevo = c.get("config")
        if (desde and ref >= desde and (hasta is None or ref < hasta)
                and not c.get("aplicado") and isinstance(nuevo, dict)):
            # si ya esta puesta (la marca "aplicado" se perdio al mezclar laptop y
            # nube) solo se marca: respaldar ahora guardaria la config NUEVA como
            # "anterior" y ya no habria a donde volver
            if not all(actual.get(k) == v for k, v in nuevo.items()):
                actual["config_anterior"] = {k: actual.get(k) for k in nuevo if k != "cambios_programados"}
                actual.update(nuevo)
            c["aplicado"] = True
            modificado = True
            mensajes.append(f"CAMBIO PROGRAMADO ACTIVADO ({c.get('desde')}): {c.get('nombre') or c.get('id') or 'nueva configuracion'}")
        elif c.get("aplicado") and not c.get("finalizado") and hasta and ref >= hasta:
            ant = actual.get("config_anterior")
            if isinstance(ant, dict):
                actual.update(_restaurar(ant, hasta))
            c["finalizado"] = True
            modificado = True
            mensajes.append(f"CAMBIO PROGRAMADO FINALIZADO ({c.get('hasta')}): restaurada configuracion anterior")
    if modificado:
        CONFIG_PATH.write_text(json.dumps(actual, indent=2, ensure_ascii=False), encoding="utf-8")
    return mensajes
