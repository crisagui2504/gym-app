"""Genera la rutina de la semana SOLO si todavia no esta subida.

La usan:
  - la nube (GitHub Actions, nube.py): cada hora, desde el domingo 22:00;
  - esta laptop, de respaldo: domingo 23:30 o al encenderse (Programador de
    tareas de Windows, respaldo_semanal.bat);
  - a mano: generar_rutina_manual.bat.
En domingo se genera la semana que empieza el lunes; cualquier otro dia, la
semana en curso (planificar.lunes_objetivo).

InfinityFree es la unica fuente de la verdad Y el punto de coordinacion: antes
de generar se le pregunta si la rutina ya esta, asi que los tres caminos no se
pisan ni rehacen a media semana una rutina ya subida. La config tambien se
sincroniza con MySQL (config_nube.py), haya o no que generar.

Registro en respaldo.log. Uso:  python respaldo_semanal.py [--forzar]
"""
from __future__ import annotations

import datetime as dt
import os
import pathlib
import sys
from datetime import date, timedelta

AQUI = pathlib.Path(__file__).resolve().parent
LOG = AQUI / "respaldo.log"


def registrar(msg: str) -> None:
    linea = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(linea)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linea + "\n")


def plan_de_la_semana_subido(lunes: date) -> bool:
    """True si InfinityFree ya tiene la rutina de la semana que empieza en `lunes`.

    Ojo: get_rutina_hoy.php NO filtra por la semana pedida, devuelve el plan
    mas reciente con semana_inicio <= esa semana. Si aun no hay, devolveria el
    plan de la SEMANA PASADA, y mirar solo "hay filas" diria que todo fue bien.
    Por eso se compara el semana_inicio de cada fila con el lunes buscado."""
    import planificar as pl
    base, token = pl.api_config()
    sesion = pl.sesion_infinityfree(base)
    for i in range(7):
        fecha = lunes + timedelta(days=i)
        r = sesion.get(f"{base}/get_rutina_hoy.php", params={"fecha": fecha.isoformat()},
                       headers={"X-API-Token": token}, timeout=60)
        r.raise_for_status()
        for fila in r.json().get("rutina") or []:
            if str(fila.get("semana_inicio", ""))[:10] == lunes.isoformat():
                return True
    return False


def sincronizar_config() -> None:
    """Tu config, igual aqui y en MySQL (config_nube.py). Sin internet se usa la del disco."""
    if os.getenv("GYM_INSTANCIA"):
        # copia de OTRA persona: su config es la suya
        registrar("instancia de otra persona: se usa su config local")
        return
    import config_nube
    registrar(f"config: {config_nube.alinear()}")


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(AQUI / ".env", override=True)
    import planificar as pl

    lunes = pl.lunes_objetivo()
    forzar = "--forzar" in sys.argv
    try:
        if not forzar and plan_de_la_semana_subido(lunes):
            registrar(f"semana {lunes}: la rutina ya esta subida, no hago nada")
            sincronizar_config()       # lo que editaste en el dashboard llega a la nube
            return 0
    except Exception as e:  # noqa: BLE001
        # si ni siquiera se puede consultar InfinityFree, generar tampoco servira
        registrar(f"no se pudo consultar InfinityFree: {e!r}")
        return 1

    registrar(f"semana {lunes}: " + ("regenerando a peticion (--forzar)" if forzar
                                     else "la rutina NO esta subida -> la genero aqui"))
    sincronizar_config()
    import motor_semanal
    try:
        motor_semanal.main()
    except SystemExit as e:
        registrar(f"motor_semanal termino con codigo {e.code}")
        return int(e.code or 0)
    ok = plan_de_la_semana_subido(lunes)
    registrar("OK: rutina subida" if ok else "FALLO: la rutina sigue sin estar")
    sincronizar_config()               # el motor pudo cambiarla (peso, ajuste de kcal)
    if ok:
        # aviso al telefono; si falla, la rutina ya esta subida igual
        import avisos
        registrar(f"aviso push: {avisos.rutina_lista(lunes)} enviado(s)")
        # revision semanal de nutricion (proteina, peso y calorias); si falla, no pasa nada
        try:
            import nutricion
            from config_usuario import cargar_config
            # peso_corporal.csv: lo acaba de refrescar exportar_local desde MySQL (app + dashboard)
            dfp = nutricion.leer_peso_csv(AQUI / nutricion.CSV_PESO)
            titulo, cuerpo = nutricion.resumen_semanal(cargar_config(), dfp, nutricion.leer_nutricion_csv(AQUI),
                                                       nutricion.tendencia_cintura(dfp),
                                                       pasos=nutricion.pasos_reloj(AQUI))
            registrar(f"revision de nutricion: {avisos.enviar(titulo, cuerpo, etiqueta='nutricion-semana')} enviada(s)")
        except Exception as e:  # noqa: BLE001
            registrar(f"revision de nutricion no enviada: {e!r}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
