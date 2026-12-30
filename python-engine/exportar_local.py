"""Descarga el historial de entrenos y lo guarda como historial.csv local.
Ese archivo es la fuente de datos del dashboard.
Reutiliza el solucionador de antibot de planificar.py.

Ademas guarda una copia fechada en backups/ (una por dia, se conservan las
ultimas 30): el historial vive en un hosting gratuito, asi que estas copias
locales son el verdadero respaldo de tus datos.

Tambien baja el peso corporal (MySQL, tabla peso_corporal) a peso_corporal.csv,
con su propio backup fechado (backups/peso-AAAA-MM-DD.csv).
"""
from __future__ import annotations

import pathlib
from datetime import date, timedelta

from planificar import api_config, sesion_infinityfree

# Cabeceras del CSV (esquema estable aunque no haya datos aun).
CABECERAS = (
    "id,fecha_entreno,ejercicio,tecnica,numero_serie,peso_kg,reps_hechas,rpe,"
    "tonelaje_serie,semana_inicio,dia_semana,nombre_dia,bloque,series_objetivo,"
    "reps_min,reps_max,peso_sugerido\n"
)

BACKUPS_MAX = 30
AQUI = pathlib.Path(__file__).resolve().parent


def _respaldar(texto: str, prefijo: str = "historial", raiz: pathlib.Path = AQUI) -> None:
    """Copia fechada en backups/ (sobrescribe la del dia; borra las mas viejas)."""
    carpeta = raiz / "backups"
    carpeta.mkdir(exist_ok=True)
    (carpeta / f"{prefijo}-{date.today().isoformat()}.csv").write_text(texto, encoding="utf-8")
    viejos = sorted(carpeta.glob(f"{prefijo}-*.csv"))[:-BACKUPS_MAX]
    for v in viejos:
        v.unlink(missing_ok=True)


def main() -> None:
    base_url, token = api_config()
    sesion = sesion_infinityfree(base_url)
    respuesta = sesion.get(f"{base_url}/exportar_csv.php", headers={"X-API-Token": token}, timeout=30)
    respuesta.raise_for_status()

    texto = respuesta.text if respuesta.text.strip() else CABECERAS
    destino = pathlib.Path(__file__).resolve().parent / "historial.csv"
    destino.write_text(texto, encoding="utf-8")
    _respaldar(texto)
    filas = max(0, texto.strip().count("\n"))
    print(f"historial.csv actualizado: {destino} ({filas} filas de datos) + backup fechado")

    # encuesta de la sesion: el dashboard la lee de aqui para mostrar el MISMO
    # plan que el motor sube (sin pedirla a InfinityFree en cada visita)
    import feedback
    fb = feedback.descargar_feedback(sesion, base_url, token, dias=730)
    fb.to_csv(destino.parent / feedback.CSV_FEEDBACK, index=False)
    print(f"{feedback.CSV_FEEDBACK} actualizado ({len(fb)} respuestas)")
    # reloj (Amazfit via Salud): copia local para el dashboard y para los pasos
    # del check-in; lo usa el motor (reloj.py). Sin datos o sin endpoint: nada
    import reloj
    rel = reloj.descargar(sesion, base_url, token)
    if rel is not None:
        reloj.guardar_csv(*rel, carpeta=destino.parent)
        print(f"{reloj.CSV_DIAS} actualizado ({len(rel[0])} dias, {len(rel[1])} entrenos)")
    import pandas as pd
    prefs = feedback.descargar_preferencias(sesion, base_url, token)
    pd.DataFrame({"original": list(prefs), "reemplazo": list(prefs.values())}).to_csv(
        destino.parent / feedback.CSV_PREFERENCIAS, index=False)
    # proteina y peso: viven en la app de NUTRICION (otro dominio y otra base); sin
    # ella configurada (otras personas), en la misma API de GymTracker
    import nutricion
    from planificar import nutri_api_config
    base_n, token_n = nutri_api_config()
    sesion_n = sesion if base_n == base_url else sesion_infinityfree(base_n)
    if base_n != base_url:
        espejar_horario(sesion, base_url, token, sesion_n, base_n, token_n)
    nut = nutricion.descargar_nutricion(sesion_n, base_n, token_n)
    nut.to_csv(destino.parent / nutricion.CSV_NUTRICION, index=False)
    print(f"{nutricion.CSV_NUTRICION} actualizado ({len(nut)} dias)")
    # el peso del reloj (Zepp) pasa a Nutri solo en dias SIN pesaje tuyo
    if rel is not None:
        n = reloj.pasar_pesos(sesion_n, base_n, token_n, rel[0])
        if n:
            print(f"{n} pesaje(s) del reloj pasados a Nutri")
    exportar_peso(sesion_n, base_n, token_n)
    from config_usuario import aplicar_cambios_vencidos
    activados = aplicar_cambios_vencidos()
    for msg in activados:
        print(msg)
    if activados:
        nutricion.subir_meta()
    # check-in semanal de la app: aplica el "Aplicar" pendiente, regenera menu y sube evaluacion
    ev = nutricion.sincronizar_checkin(sesion_n, base_n, token_n, destino.parent, regenerar_menu=True)
    if ev is not None:
        extra = f" · ajuste {ev['aplicado']['delta']:+d} kcal aplicado" if ev.get("aplicado") else ""
        print(f"check-in actualizado ({ev['estado']}{extra})")


def espejar_horario(sesion_gym, base_gym: str, token_gym: str,
                    sesion_nutri, base_nutri: str, token_nutri: str, hoy: date | None = None) -> list[int] | None:
    """Copia a Nutri los dias que moviste en "Mi semana" de GymTracker, para que cada
    dia lleve las calorias de lo que de verdad te toca (pesas o descanso). Son dos
    sitios con dos bases y el antibot no deja que una app llame a la otra.
    El domingo tambien copia la semana que empieza manana. Nunca lanza: sin esto,
    Nutri solo sigue el plan original. Devuelve el orden de la semana en curso."""
    hoy = hoy or date.today()
    lunes = hoy - timedelta(days=hoy.weekday())
    actual = None
    for sem in [lunes] + ([lunes + timedelta(days=7)] if hoy.weekday() == 6 else []):
        try:
            r = sesion_gym.get(f"{base_gym}/get_horario.php", params={"semana_inicio": sem.isoformat()},
                               headers={"X-API-Token": token_gym}, timeout=20)
            r.raise_for_status()
            j = r.json()
            if not j.get("ok"):
                continue
            orden = j.get("orden")
            cuerpo = {"semana_inicio": sem.isoformat(), **({"orden": orden} if orden else {"restaurar": True})}
            sesion_nutri.post(f"{base_nutri}/guardar_horario.php", json=cuerpo,
                              headers={"X-API-Token": token_nutri}, timeout=20).raise_for_status()
            if sem == lunes:
                actual = orden
        except Exception as e:  # noqa: BLE001
            print(f"Horario de la semana no copiado a Nutri ({e.__class__.__name__}).")
    return actual


def exportar_peso(sesion, base_url: str, token: str, raiz: pathlib.Path = AQUI):
    """Peso corporal: la fuente es MySQL (app y dashboard). Lo que solo este en el
    CSV local se sube antes de reescribirlo (la migracion de la primera vez, o un
    envio del dashboard que fallo). Devuelve los pesajes, o None sin servidor."""
    import nutricion
    ruta = raiz / nutricion.CSV_PESO
    dfp, subidos = nutricion.sincronizar_peso(sesion, base_url, token, ruta)
    if dfp is None:
        print(f"{nutricion.CSV_PESO} sin cambios (el servidor no respondio)")
        return None
    _respaldar(ruta.read_text(encoding="utf-8"), "peso", raiz)
    print(f"{nutricion.CSV_PESO} actualizado ({len(dfp)} pesajes, {subidos} subidos del CSV local) + backup fechado")
    # el ultimo pesaje manda (macros y meta de proteina de la app)
    if nutricion.alinear_peso_config(dfp):
        print(f"peso_corporal de tu config -> {dfp['peso'].iloc[-1]:.1f} kg (meta de nutricion resubida)")
    return dfp


if __name__ == "__main__":
    main()
