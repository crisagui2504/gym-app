"""Genera la rutina de la semana SOLO si todavia no esta subida.

Lo usan estos caminos, en este orden:
  - VM de Azure (principal): domingo 22:00 (gymtracker-motor.timer). Sin
    creditos de Azure (dic 2026 - feb 2027) la reemplaza GitHub Actions:
    domingo 22:00 y lunes 6:00 (nube.py, .github/workflows/motor-nube.yml).
  - Este PC (respaldo): domingo 23:30, o al encenderse si estaba apagado.
  - A mano: generar_rutina_manual.bat, si ninguno de los dos estaba encendido.
En domingo se genera la semana que empieza el lunes; cualquier otro dia, la
semana en curso (planificar.lunes_objetivo). Si la rutina ya esta, no hace nada.

InfinityFree es la unica fuente de la verdad Y el punto de coordinacion: el
respaldo no necesita hablar con la VM para decidir, que es justo lo que hace
falta cuando la VM esta caida. Comprobar antes de generar tambien evita que un
arranque tardio (p.ej. la VM encendida el miercoles) rehaga a media semana una
rutina ya subida con el historial de esos dias.

Registro en respaldo.log. Uso:  python respaldo_semanal.py [--forzar]
"""
from __future__ import annotations

import datetime as dt
import os
import pathlib
import subprocess
import sys
from datetime import date, timedelta

AQUI = pathlib.Path(__file__).resolve().parent
LOG = AQUI / "respaldo.log"

# VM principal: desde ella se trae la config mas reciente (el dashboard publico
# vive alli, asi que los cambios de enfoque/split se hacen alli).
VM_HOST = os.getenv("GYM_VM_HOST", "azureuser@20.150.209.104")
VM_CLAVE = pathlib.Path.home() / ".ssh" / "id_gymvm"
VM_CONFIG = "~/gym/python-engine/config_usuario.json"


def registrar(msg: str) -> None:
    linea = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(linea)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linea + "\n")


def plan_de_la_semana_subido(lunes: date) -> bool:
    """True si InfinityFree ya tiene la rutina de la semana que empieza en `lunes`.

    Ojo: get_rutina_hoy.php NO filtra por la semana pedida, devuelve el plan
    mas reciente con semana_inicio <= esa semana. Si la VM fallo, devolveria el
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


def traer_config_de_la_vm() -> None:
    """Copia la config_usuario.json de la VM (si responde). Si la VM esta caida
    —el caso en que este respaldo importa— se usa la ultima copia local."""
    if os.getenv("GYM_INSTANCIA"):
        # copia de OTRA persona en la VM: su config es la suya, nunca la tuya
        registrar("instancia de otra persona: se usa su config local")
        return
    if not VM_CLAVE.exists():
        registrar("sin clave SSH de la VM (o esto ES la VM): se usa la config local")
        return
    destino = AQUI / "config_usuario.json"
    tmp = AQUI / "config_usuario.vm.json"
    cmd = ["scp", "-q", "-i", str(VM_CLAVE), "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
           "-o", "StrictHostKeyChecking=accept-new", f"{VM_HOST}:{VM_CONFIG}", str(tmp)]
    try:
        ok = subprocess.run(cmd, capture_output=True, timeout=40).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        ok = False
    if ok and tmp.exists() and tmp.stat().st_size > 0:
        tmp.replace(destino)
        registrar("config traida de la VM")
    else:
        tmp.unlink(missing_ok=True)
        registrar("la VM no responde: se usa la ultima config local")


def sincronizar_config() -> None:
    """La config mas reciente: primero la de MySQL (config_nube.py, la que
    mantiene al dia la nube; si la editaste aqui en el dashboard, se sube la
    tuya). Si el servidor no responde, la de la VM; si tampoco, la local."""
    if os.getenv("GYM_INSTANCIA"):
        registrar("instancia de otra persona: se usa su config local")
        return
    try:
        import config_nube
        import planificar as pl
        base, token = pl.api_config()
        estado = config_nube.sincronizar(pl.sesion_infinityfree(base), base, token)
    except Exception:  # noqa: BLE001
        estado = "sin_servidor"
    if estado in ("servidor", "local", "igual"):
        registrar(f"config sincronizada con MySQL ({estado})")
        return
    traer_config_de_la_vm()


def subir_config() -> None:
    """Si el motor cambio la config (peso, ajuste de kcal), queda tambien en MySQL."""
    if os.getenv("GYM_INSTANCIA"):
        return
    try:
        import config_nube
        import planificar as pl
        base, token = pl.api_config()
        if config_nube.subir_si_cambio(pl.sesion_infinityfree(base), base, token):
            registrar("config actualizada en MySQL")
    except Exception:  # noqa: BLE001
        pass


def main() -> int:
    from dotenv import load_dotenv
    load_dotenv(AQUI / ".env", override=True)
    import planificar as pl

    lunes = pl.lunes_objetivo()
    forzar = "--forzar" in sys.argv
    try:
        if not forzar and plan_de_la_semana_subido(lunes):
            registrar(f"semana {lunes}: la rutina ya esta subida, no hago nada")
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
    subir_config()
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
