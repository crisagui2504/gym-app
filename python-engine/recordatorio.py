"""Recordatorio diario: si hoy toca gym y todavia no registraste el entreno.

Corre cada hora en la VM (gymtracker-recordatorio.timer) o en cada corrida de
GitHub Actions (nube.py auto). Actua desde la hora de config_usuario.json ->
"recordatorio_hora" (por defecto 18 = 6 pm, hora de Mexico) hasta VENTANA_H
horas despues: GitHub lanza las corridas tarde (hasta 14 h, dic 2026), y con la
hora exacta el aviso no salia nunca. Asi la hora se cambia en la config sin
volver a desplegar nada.
No avisa en descanso ni en dias de deporte, ni dos veces el mismo dia: la marca
va en un archivo y tambien en la config, porque Actions no guarda archivos.
Respeta el reacomodo semanal de la app (`get_horario.php`): si moviste el
descanso a hoy, no avisa; si pasaste una sesion de gym a hoy, avisa con esa.
"""
from __future__ import annotations

import pathlib
import sys
from datetime import date, datetime, timedelta

AQUI = pathlib.Path(__file__).resolve().parent
ESTADO = AQUI / ".recordatorio_enviado"
VENTANA_H = 4        # de las 18:00 a las 21:59 (mas tarde ya no sirve)


def toca_ahora(ahora: datetime, hora: int) -> bool:
    return hora <= ahora.hour < min(24, hora + VENTANA_H)


def ya_enviado(hoy: date, cfg: dict) -> bool:
    if cfg.get("recordatorio_enviado") == hoy.isoformat():
        return True
    return ESTADO.exists() and ESTADO.read_text().strip() == hoy.isoformat()


def fecha_sesion_de_hoy(sesion, base: str, token: str, hoy: date) -> date:
    """Fecha del plan cuya sesion toca HOY tras aplicar el reacomodo de `horario_semana`.
    Sin override o sin endpoint, devuelve `hoy`."""
    lunes = hoy - timedelta(days=hoy.weekday())
    try:
        r = sesion.get(f"{base}/get_horario.php", params={"semana_inicio": lunes.isoformat()},
                       headers={"X-API-Token": token}, timeout=15)
        r.raise_for_status()
        orden = r.json().get("orden")
        if (isinstance(orden, list) and len(orden) == 7
                and sorted(int(x) for x in orden) == [1, 2, 3, 4, 5, 6, 7]):
            sesion_num = int(orden[hoy.weekday()])
            return lunes + timedelta(days=sesion_num - 1)
    except Exception:  # noqa: BLE001
        pass
    return hoy


def main(ahora: datetime | None = None, forzar: bool = False) -> int:
    from dotenv import load_dotenv
    load_dotenv(AQUI / ".env", override=True)
    from config_usuario import cargar_config, guardar_config

    ahora = ahora or datetime.now()
    hoy = ahora.date()
    cfg = cargar_config()
    if not forzar and not toca_ahora(ahora, int(cfg.get("recordatorio_hora", 18) or 18)):
        return 0
    if not forzar and ya_enviado(hoy, cfg):
        return 0

    import avisos
    import planificar as pl
    base, token = pl.api_config()
    sesion = pl.sesion_infinityfree(base)
    fecha_rutina = fecha_sesion_de_hoy(sesion, base, token, hoy)
    rutina = sesion.get(f"{base}/get_rutina_hoy.php", params={"fecha": fecha_rutina.isoformat()},
                        headers={"X-API-Token": token}, timeout=30).json().get("rutina") or []
    if not debe_avisar(rutina, _series_de_hoy(sesion, base, token, hoy)):
        print("recordatorio: hoy no toca o ya entrenaste")
        return 0
    nombre = rutina[0]["nombre_dia"]
    n = len({f["ejercicio"] for f in rutina})
    avisos.enviar(f"💪 Hoy toca {nombre}", f"{n} ejercicios esperando. Si ya entrenaste, guarda el entreno en la app.",
                  etiqueta="recordatorio")
    ESTADO.write_text(hoy.isoformat())
    guardar_config({"recordatorio_enviado": hoy.isoformat()})
    return 0


def _series_de_hoy(sesion, base: str, token: str, hoy: date) -> int:
    r = sesion.get(f"{base}/get_historial.php", params={"dias": 1},
                   headers={"X-API-Token": token}, timeout=30)
    return sum(1 for s in r.json().get("series") or [] if str(s.get("fecha_entreno", ""))[:10] == hoy.isoformat())


def debe_avisar(rutina: list[dict], series_hoy: int) -> bool:
    """Solo si hoy hay pesas en el plan y no hay ninguna serie registrada hoy."""
    if not rutina or series_hoy > 0:
        return False
    nombre = str(rutina[0].get("nombre_dia", ""))
    bloques = " ".join(str(f.get("bloque") or "") for f in rutina).lower()
    return "descanso" not in nombre.lower() and "deporte" not in bloques


if __name__ == "__main__":
    sys.exit(main(forzar="--forzar" in sys.argv))
