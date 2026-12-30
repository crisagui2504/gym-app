"""Migra el perfil principal (rodrigo) de InfinityFree a Cloudflare Workers + D1.

    python migrar_principal.py respaldo       descarga todo de ambas APIs de InfinityFree
    python migrar_principal.py probar_local   importa y verifica el respaldo en D1 local (SQLite)
    python migrar_principal.py migrar         conecta Cloudflare, publica, importa, verifica y cambia MOTOR_ENV

Todos los datos reales viven en instancias/rodrigo/ (ignorado por git).
"""
from __future__ import annotations

import csv
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from datetime import date, timedelta

import persona as pe
import planificar as pl
import requests

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
NOMBRE = "rodrigo"
CARPETA = pe.PERSONAS / NOMBRE
RUTA_ENV_BAK = CARPETA / "env_infinityfree.bak"
RUTA_RESPALDO = CARPETA / "respaldo_infinityfree.json"
RUTA_ENV = CARPETA / "motor.env"
RUTA_ENV_ACTUAL = AQUI / ".env"


def _lunes_de(f: date) -> date:
    return f - timedelta(days=f.weekday())


def _num(v: object) -> float | None:
    try:
        if v is None or str(v).strip() == "":
            return None
        return float(v)
    except (TypeError, ValueError):
        return None


def _ent(v: object) -> int | None:
    n = _num(v)
    return int(round(n)) if n is not None else None


def _objetivo(r: dict) -> tuple:
    """Lo que distingue dos filas del mismo ejercicio en un dia (Top Set y Back-off)."""
    return (_num(r.get("series_objetivo")), _num(r.get("reps_min")), _num(r.get("reps_max")), _num(r.get("peso_sugerido")), (r.get("bloque") or "").strip())


def _comparable(r: dict) -> tuple:
    """Una serie del CSV con todos sus datos menos el id, que cambia al importar."""
    return tuple(str(n if (n := _num(v)) is not None else (v or "").strip()) for k, v in sorted(r.items()) if k not in ("id", "notas"))


def _leer_env_completo(ruta: pathlib.Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not ruta.exists():
        return out
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Z_][A-Z0-9_]*)=(.*)$", linea.strip())
        if m:
            out[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return out


def _req(sesion: requests.Session, metodo: str, base: str, token: str, ep: str, **kw) -> requests.Response:
    r = sesion.request(metodo, f"{base.rstrip('/')}/{ep}.php", headers={"X-API-Token": token}, timeout=60, **kw)
    if r.status_code >= 400:
        raise pe.Alto(f"{ep}.php respondió HTTP {r.status_code}: {r.text[:200]}")
    return r


def _leer_csv_si_existe(ruta: pathlib.Path) -> list[dict]:
    if not ruta.exists():
        return []
    try:
        with ruta.open("r", encoding="utf-8", errors="replace", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def respaldo() -> dict:
    CARPETA.mkdir(parents=True, exist_ok=True)
    if RUTA_ENV_ACTUAL.exists():
        actual_txt = RUTA_ENV_ACTUAL.read_text(encoding="utf-8")
        if not RUTA_ENV_BAK.exists() or "infinityfree" in actual_txt.lower():
            shutil.copy2(RUTA_ENV_ACTUAL, RUTA_ENV_BAK)
    env = _leer_env_completo(RUTA_ENV_BAK)
    b1 = (env.get("API_BASE_URL") or "").rstrip("/")
    t1 = env.get("API_TOKEN") or ""
    b2 = (env.get("NUTRI_API_BASE_URL") or b1).rstrip("/")
    t2 = env.get("NUTRI_API_TOKEN") or t1
    if not b1 or not t1:
        raise pe.Alto(f"Faltan API_BASE_URL o API_TOKEN en {RUTA_ENV_BAK}")

    s1 = pl.sesion_infinityfree(b1)
    s2 = s1 if b2 == b1 else pl.sesion_infinityfree(b2)

    # Config
    cfg = _req(s1, "GET", b1, t1, "get_config_motor").json().get("config")
    if cfg is None and (AQUI / "config_usuario.json").exists():
        cfg = json.loads((AQUI / "config_usuario.json").read_text(encoding="utf-8"))
    if not isinstance(cfg, dict) or not cfg:
        raise pe.Alto("No se pudo obtener config_usuario.json ni config_motor")
    (CARPETA / "config_usuario.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

    # Series (exportar_csv) + notas
    csv_txt = _req(s1, "GET", b1, t1, "exportar_csv").text
    series = list(csv.DictReader(io.StringIO(csv_txt))) if csv_txt.strip() else []
    notas_raw = _req(s1, "GET", b1, t1, "get_notas").json().get("notas") or []
    mapa_notas: dict[tuple[str, str], str] = {}
    for n in notas_raw:
        ej = str(n.get("ejercicio") or "").strip()
        fe = str(n.get("fecha_entreno") or "").strip()
        tx = str(n.get("notas") or "").strip()
        if ej and fe and tx:
            mapa_notas[(ej, fe)] = tx
    ult_idx: dict[tuple[str, str], int] = {}
    for i, r in enumerate(series):
        ej = str(r.get("ejercicio") or "").strip()
        fe = str(r.get("fecha_entreno") or "").strip()
        r["notas"] = None
        ult_idx[(ej, fe)] = i
    for k, tx in mapa_notas.items():
        if k in ult_idx:
            series[ult_idx[k]]["notas"] = tx

    # Semanas de plan y horarios
    hoy = date.today()
    lunes_act = _lunes_de(hoy)
    semanas_a_ver: set[str] = {(lunes_act + timedelta(weeks=1 - w)).isoformat() for w in range(25)}
    for r in series:
        sem = (r.get("semana_inicio") or "").strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", sem):
            semanas_a_ver.add(sem)

    semanas_plan: dict[str, list[dict]] = {}
    horarios: dict[str, list[int]] = {}
    for sem in sorted(semanas_a_ver):
        sem_dt = date.fromisoformat(sem)
        filas_sem: list[dict] = []
        for d in range(7):
            f_str = (sem_dt + timedelta(days=d)).isoformat()
            resp = _req(s1, "GET", b1, t1, "get_rutina_hoy", params={"fecha": f_str}).json()
            rut = resp.get("rutina") or []
            if rut and all((x.get("semana_inicio") or sem) == sem for x in rut):
                filas_sem.extend(rut)
        if filas_sem:
            semanas_plan[sem] = filas_sem
        hor = _req(s1, "GET", b1, t1, "get_horario", params={"semana_inicio": sem}).json()
        orden = hor.get("orden")
        if isinstance(orden, list) and len(orden) == 7:
            horarios[sem] = [int(x) for x in orden]

    # Reconstruir filas históricas de plan_rutina para series viejas cuyo plan ya no está en el servidor
    existentes: dict[str, set[tuple]] = {}
    max_orden: dict[tuple[str, int], int] = defaultdict(int)
    for sem, filas in semanas_plan.items():
        existentes[sem] = set()
        for f in filas:
            ds = int(f["dia_semana"])
            ej = str(f["ejercicio"]).strip()
            existentes[sem].add((ds, ej, _objetivo(f)))
            max_orden[(sem, ds)] = max(max_orden[(sem, ds)], int(f.get("orden") or 0))
    for r in series:
        sem = (r.get("semana_inicio") or "").strip()
        ds_raw = _ent(r.get("dia_semana"))
        ej = str(r.get("ejercicio") or "").strip()
        if not (re.fullmatch(r"\d{4}-\d{2}-\d{2}", sem) and ds_raw and 1 <= ds_raw <= 7 and ej):
            continue
        existentes.setdefault(sem, set())
        if (ds_raw, ej, _objetivo(r)) in existentes[sem]:
            continue
        max_orden[(sem, ds_raw)] += 1
        semanas_plan.setdefault(sem, []).append({
            "semana_inicio": sem,
            "dia_semana": ds_raw,
            "nombre_dia": (r.get("nombre_dia") or "Rutina").strip() or "Rutina",
            "bloque": (r.get("bloque") or "").strip() or None,
            "orden": max_orden[(sem, ds_raw)],
            "ejercicio": ej,
            "tecnica": (r.get("tecnica") or "").strip() or None,
            "series_objetivo": _num(r.get("series_objetivo")) or 1.0,
            "reps_min": _ent(r.get("reps_min")),
            "reps_max": _ent(r.get("reps_max")),
            "descanso_seg": None,
            "peso_sugerido": _num(r.get("peso_sugerido")),
            "notas": None,
        })
        existentes[sem].add((ds_raw, ej, _objetivo(r)))

    feedback = _req(s1, "GET", b1, t1, "get_feedback", params={"dias": 730}).json().get("feedback") or []
    preferencias = _req(s1, "GET", b1, t1, "get_preferencias").json().get("preferencias") or []
    reloj = _req(s1, "GET", b1, t1, "get_reloj", params={"dias": 400}).json()
    reloj_dias_map: dict[str, dict] = {x["fecha"]: x for x in (reloj.get("dias") or []) if x.get("fecha")}
    for r in _leer_csv_si_existe(AQUI / "reloj_dias.csv"):
        f = (r.get("fecha") or "").strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f) and f not in reloj_dias_map:
            reloj_dias_map[f] = {
                "fecha": f,
                "sueno_min": _num(r.get("sueno_min")),
                "pulso_noche": _num(r.get("pulso_noche")),
                "pulso_reposo": _num(r.get("pulso_reposo")),
                "hrv": _num(r.get("hrv")),
                "pasos": _num(r.get("pasos")),
                "peso": _num(r.get("peso")),
            }
    reloj_ent_map: dict[tuple[str, str], dict] = {
        (x["inicio"], x["tipo"]): x for x in (reloj.get("entrenos") or []) if x.get("inicio") and x.get("tipo")
    }
    for r in _leer_csv_si_existe(AQUI / "reloj_entrenos.csv"):
        ini, tip, fin, mins = (r.get("inicio") or "").strip(), (r.get("tipo") or "").strip(), (r.get("fin") or "").strip(), _num(r.get("minutos"))
        if ini and tip and fin and mins is not None and (ini, tip) not in reloj_ent_map:
            reloj_ent_map[(ini, tip)] = {"inicio": ini, "fin": fin, "tipo": tip, "minutos": mins, "pulso_prom": _num(r.get("pulso_prom"))}

    pesos_gym = _req(s1, "GET", b1, t1, "get_peso", params={"dias": 3650}).json().get("pesos") or []

    # Nutri
    nutri = _req(s2, "GET", b2, t2, "get_nutricion", params={"dias": 180}).json()
    checkin = _req(s2, "GET", b2, t2, "get_checkin").json()
    menus: dict[str, dict] = {}
    for w in range(17):
        f_str = (lunes_act + timedelta(weeks=1 - w)).isoformat()
        m = _req(s2, "GET", b2, t2, "get_menu", params={"fecha": f_str}).json().get("menu")
        if isinstance(m, dict) and m.get("semana_inicio") and isinstance(m.get("dias"), list):
            menus[m["semana_inicio"]] = m
    if (AQUI / "menu_semana.json").exists():
        m_loc = json.loads((AQUI / "menu_semana.json").read_text(encoding="utf-8"))
        if isinstance(m_loc, dict) and m_loc.get("semana_inicio") and m_loc["semana_inicio"] not in menus and isinstance(m_loc.get("dias"), list):
            menus[m_loc["semana_inicio"]] = m_loc

    favs = _req(s2, "GET", b2, t2, "get_favoritos").json().get("recetas") or []
    nmg = _req(s2, "GET", b2, t2, "get_no_me_gusta").json()
    pesos_nutri = _req(s2, "GET", b2, t2, "get_peso", params={"dias": 3650}).json().get("pesos") or []

    pesos_map: dict[str, dict] = {}
    for p in (*pesos_gym, *pesos_nutri):
        f = str(p.get("fecha") or "").strip()
        w = _num(p.get("peso"))
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f) and w is not None and 30 <= w <= 250:
            prev = pesos_map.get(f, {})
            cin = _num(p.get("cintura"))
            pesos_map[f] = {"fecha": f, "peso": w, "cintura": cin if cin is not None else prev.get("cintura")}
    for r in _leer_csv_si_existe(AQUI / "peso_corporal.csv"):
        f = str(r.get("fecha") or "").strip()
        w = _num(r.get("peso"))
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f) and w is not None and 30 <= w <= 250 and f not in pesos_map:
            pesos_map[f] = {"fecha": f, "peso": w, "cintura": _num(r.get("cintura"))}

    datos = {
        "config": cfg,
        "series": series,
        "semanas_plan": semanas_plan,
        "horarios": horarios,
        "feedback": feedback,
        "preferencias": preferencias,
        "reloj": {"dias": list(reloj_dias_map.values()), "entrenos": list(reloj_ent_map.values())},
        "nutricion": {"meta": nutri.get("meta"), "dias": nutri.get("dias") or []},
        "checkin": {"evaluacion": checkin.get("evaluacion"), "pendiente": checkin.get("pendiente")},
        "menus": menus,
        "favoritos": favs,
        "no_me_gusta": {"recetas": nmg.get("recetas") or [], "alimentos": nmg.get("alimentos") or []},
        "pesos": [pesos_map[k] for k in sorted(pesos_map)],
    }
    RUTA_RESPALDO.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    print(f"Respaldo guardado en {RUTA_RESPALDO}")
    print(f"  series:        {len(series)} (con semana_inicio: {sum(1 for r in series if (r.get('semana_inicio') or '').strip())})")
    print(f"  semanas_plan:  {len(semanas_plan)} ({sum(len(v) for v in semanas_plan.values())} filas)")
    print(f"  horarios:      {len(horarios)}")
    print(f"  feedback:      {len(feedback)}")
    print(f"  preferencias:  {len(preferencias)}")
    print(f"  reloj:         {len(datos['reloj']['dias'])} dias, {len(datos['reloj']['entrenos'])} entrenos")
    print(f"  nutricion:     meta={'si' if datos['nutricion']['meta'] else 'no'}, {len(datos['nutricion']['dias'])} dias")
    print(f"  checkin:       {'si' if datos['checkin']['evaluacion'] else 'no'}")
    print(f"  menus:         {len(menus)} ({', '.join(sorted(menus))})")
    print(f"  favoritos:     {len(favs)}")
    print(f"  no_me_gusta:   {len(datos['no_me_gusta']['recetas'])} recetas, {len(datos['no_me_gusta']['alimentos'])} alimentos")
    print(f"  pesos:         {len(datos['pesos'])}")
    return datos


def importar_y_verificar(base_api: str, clave: str, datos: dict) -> None:
    base = base_api.rstrip("/")
    s = pl.sesion_infinityfree(base)

    # 1. Config
    _req(s, "POST", base, clave, "guardar_config_motor", json={"config": datos["config"]})

    # 2. Planes semanales y horarios
    for sem in sorted(datos["semanas_plan"]):
        filas = datos["semanas_plan"][sem]
        if filas:
            _req(s, "POST", base, clave, "actualizar_plan", json={"semana_inicio": sem, "rutina": filas})
    for sem, orden in sorted(datos["horarios"].items()):
        if isinstance(orden, list) and len(orden) == 7:
            _req(s, "POST", base, clave, "guardar_horario", json={"semana_inicio": sem, "orden": orden})

    # 3. Mapa (semana, dia, ejercicio, objetivo) -> nuevo plan_id
    pares_sem_dia: set[tuple[str, int]] = set()
    for r in datos["series"]:
        sem = (r.get("semana_inicio") or "").strip()
        ds = _ent(r.get("dia_semana"))
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", sem) and ds and 1 <= ds <= 7:
            pares_sem_dia.add((sem, ds))
    mapa_id: dict[tuple, int] = {}
    for sem, ds in sorted(pares_sem_dia):
        fecha_dia = (date.fromisoformat(sem) + timedelta(days=ds - 1)).isoformat()
        rut = _req(s, "GET", base, clave, "get_rutina_hoy", params={"fecha": fecha_dia}).json().get("rutina") or []
        for f in rut:
            if (f.get("semana_inicio") or "") == sem:
                mapa_id[(sem, int(f["dia_semana"]), str(f["ejercicio"]).strip(), _objetivo(f))] = int(f["id"])

    # 4. Series agrupadas por fecha_entreno
    por_fecha: dict[str, list[dict]] = defaultdict(list)
    for r in datos["series"]:
        fe = str(r.get("fecha_entreno") or "").strip()
        sem = (r.get("semana_inicio") or "").strip()
        ds = _ent(r.get("dia_semana"))
        ej = str(r.get("ejercicio") or "").strip()
        pid = mapa_id.get((sem, ds, ej, _objetivo(r)), 0) if (sem and ds) else 0
        por_fecha[fe].append({
            "plan_id": pid,
            "ejercicio": ej,
            "tecnica": (r.get("tecnica") or "").strip() or None,
            "numero_serie": _ent(r.get("numero_serie")) or 1,
            "peso_kg": _num(r.get("peso_kg")) or 0.0,
            "repeticiones": _ent(r.get("reps_hechas")) or 0,
            "rpe": _ent(r.get("rpe")),
            "notas": r.get("notas") or None,
        })
    for fe in sorted(por_fecha):
        _req(s, "POST", base, clave, "guardar_entreno", json={"fecha_entreno": fe, "reemplazar": True, "items": por_fecha[fe]})

    # 5. Feedback
    fb_por_fecha: dict[str, list[dict]] = defaultdict(list)
    for it in datos["feedback"]:
        fe = str(it.get("fecha") or "").strip()
        if fe:
            fb_por_fecha[fe].append({
                "tipo": it.get("tipo"),
                "clave": it.get("clave"),
                "bombeo": it.get("bombeo"),
                "carga": it.get("carga"),
                "agujetas": it.get("agujetas"),
                "dolor": it.get("dolor"),
            })
    for fe in sorted(fb_por_fecha):
        items = fb_por_fecha[fe]
        for i in range(0, len(items), 50):
            _req(s, "POST", base, clave, "guardar_feedback", json={"fecha": fe, "items": items[i : i + 50]})

    # 6. Preferencias
    for p in datos["preferencias"]:
        _req(s, "POST", base, clave, "guardar_preferencia", json={"original": p["original"], "reemplazo": p["reemplazo"]})

    # 7. Reloj
    rd = datos["reloj"].get("dias") or []
    re_list = datos["reloj"].get("entrenos") or []
    for i in range(0, max(len(rd), len(re_list)), 350):
        chunk_d = rd[i : i + 350]
        chunk_e = re_list[i : i + 350]
        if chunk_d or chunk_e:
            _req(s, "POST", base, clave, "guardar_reloj", json={"dias": chunk_d, "entrenos": chunk_e})

    # 8. Nutrición
    meta = datos["nutricion"].get("meta")
    if meta:
        _req(s, "POST", base, clave, "guardar_meta_nutricion", json={
            "proteina_min": _ent(meta.get("proteina_min")),
            "proteina_max": _ent(meta.get("proteina_max")),
            "kcal": _ent(meta.get("kcal")) if meta.get("kcal") is not None else None,
            "peso": _num(meta.get("peso")),
            "enfoque": meta.get("enfoque"),
        })
    for d in datos["nutricion"].get("dias") or []:
        _req(s, "POST", base, clave, "guardar_proteina", json={
            "fecha": d["fecha"],
            "proteina_g": _num(d.get("proteina_g")) or 0,
            "porciones": d.get("porciones") or {},
        })

    # 9. Check-in
    ck = datos.get("checkin") or {}
    if ck.get("evaluacion"):
        _req(s, "POST", base, clave, "guardar_checkin", json={"evaluacion": ck["evaluacion"], "aplicado": False})
        pend = ck.get("pendiente") or {}
        if pend.get("delta") is not None:
            _req(s, "POST", base, clave, "aplicar_ajuste", json={"kcal_delta": int(pend["delta"])})

    # 10. Menús
    for sem in sorted(datos.get("menus") or {}):
        _req(s, "POST", base, clave, "guardar_menu", json={"semana_inicio": sem, "menu": datos["menus"][sem]})

    # 11. Favoritos, no me gusta y pesos
    for fid in datos.get("favoritos") or []:
        _req(s, "POST", base, clave, "guardar_favorito", json={"id": fid})
    for rid in (datos.get("no_me_gusta") or {}).get("recetas") or []:
        _req(s, "POST", base, clave, "guardar_no_me_gusta", json={"tipo": "receta", "id": rid})
    for aid in (datos.get("no_me_gusta") or {}).get("alimentos") or []:
        _req(s, "POST", base, clave, "guardar_no_me_gusta", json={"tipo": "alimento", "id": aid})
    for p in datos.get("pesos") or []:
        _req(s, "POST", base, clave, "guardar_peso", json={"fecha": p["fecha"], "peso": p["peso"], "cintura": p.get("cintura")})

    # ── Verificación estricta ────────────────────────────────────────────────
    csv_despues = _req(s, "GET", base, clave, "exportar_csv").text
    filas_despues = list(csv.DictReader(io.StringIO(csv_despues))) if csv_despues.strip() else []
    antes_con_sem = sum(1 for r in datos["series"] if (r.get("semana_inicio") or "").strip())
    despues_con_sem = sum(1 for r in filas_despues if (r.get("semana_inicio") or "").strip())
    ton_antes = sum((_num(r.get("peso_kg")) or 0) * (_num(r.get("reps_hechas")) or 0) for r in datos["series"])
    ton_despues = sum((_num(r.get("peso_kg")) or 0) * (_num(r.get("reps_hechas")) or 0) for r in filas_despues)
    if len(filas_despues) != len(datos["series"]):
        raise pe.Alto(f"Series no coinciden: origen={len(datos['series'])}, destino={len(filas_despues)}")
    if despues_con_sem != antes_con_sem:
        raise pe.Alto(f"Series con semana_inicio no coinciden: origen={antes_con_sem}, destino={despues_con_sem}")
    if abs(ton_antes - ton_despues) >= 0.1:
        raise pe.Alto(f"Tonelaje total no coincide: origen={ton_antes:.2f}, destino={ton_despues:.2f}")

    distintas = len(set(map(_comparable, datos["series"])) ^ set(map(_comparable, filas_despues)))
    if distintas:
        raise pe.Alto(f"{distintas} series no quedaron idénticas en el destino")

    fb_despues = _req(s, "GET", base, clave, "get_feedback", params={"dias": 730}).json().get("feedback") or []
    if len(fb_despues) != len(datos["feedback"]):
        raise pe.Alto(f"Feedback no coincide: origen={len(datos['feedback'])}, destino={len(fb_despues)}")

    pref_despues = _req(s, "GET", base, clave, "get_preferencias").json().get("preferencias") or []
    if len(pref_despues) != len(datos["preferencias"]):
        raise pe.Alto(f"Preferencias no coinciden: origen={len(datos['preferencias'])}, destino={len(pref_despues)}")

    nu_despues = _req(s, "GET", base, clave, "get_nutricion", params={"dias": 180}).json()
    if len(nu_despues.get("dias") or []) != len(datos["nutricion"].get("dias") or []):
        raise pe.Alto(f"Días de nutrición no coinciden: origen={len(datos['nutricion']['dias'])}, destino={len(nu_despues.get('dias') or [])}")
    if bool(datos["nutricion"].get("meta")) and nu_despues.get("meta") is None:
        raise pe.Alto("Falta la meta de nutrición en el destino")

    for sem in sorted(datos.get("menus") or {}):
        m = _req(s, "GET", base, clave, "get_menu", params={"fecha": sem}).json().get("menu")
        if m is None or m.get("semana_inicio") != sem:
            raise pe.Alto(f"Falta o no coincide el menú de la semana {sem}")

    cfg_despues = _req(s, "GET", base, clave, "get_config_motor").json().get("config")
    if cfg_despues != datos["config"]:
        raise pe.Alto("La configuración del motor en el destino no coincide con el origen")

    print(f"Verificación OK: {len(filas_despues)} series (tonelaje {ton_despues:.2f}), {len(fb_despues)} feedback, "
          f"{len(pref_despues)} prefs, {len(nu_despues.get('dias') or [])} días nutri, {len(datos.get('menus') or {})} menús, config idéntica.")


def probar_local() -> None:
    if not RUTA_RESPALDO.exists():
        raise pe.Alto(f"Falta {RUTA_RESPALDO}; corre primero: python migrar_principal.py respaldo")
    datos = json.loads(RUTA_RESPALDO.read_text(encoding="utf-8"))
    clave = "clave-prueba-local"
    puerto = 4329
    with tempfile.TemporaryDirectory() as tmp:
        sqlite_path = pathlib.Path(tmp) / "rodrigo.sqlite"
        env = {**os.environ, "API_TOKEN": clave}
        proc = subprocess.Popen(
            ["node", "--no-warnings", str(RAIZ / "cloudflare" / "tests" / "servidor.mjs"), tmp, str(sqlite_path), str(puerto)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            listo = False
            for _ in range(40):
                try:
                    r = requests.get(f"http://127.0.0.1:{puerto}/api/get_menu.php", timeout=2)
                    if r.status_code == 401:
                        listo = True
                        break
                except requests.RequestException:
                    time.sleep(0.25)
            if not listo:
                raise pe.Alto("El simulador local de Cloudflare no arrancó a tiempo")
            importar_y_verificar(f"http://127.0.0.1:{puerto}/api", clave, datos)
            print("PRUEBA LOCAL EN CLOUDFLARE D1: OK")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def _armar_motor_env(sitio: str, clave: str, env_bak: str) -> str:
    extras = [ln.strip() for ln in env_bak.splitlines() if re.match(r"^(?:MES_INICIO|VAPID_PRIVADA|VAPID_PUBLICA)=", ln.strip())]
    return "\n".join([
        "# Perfil principal en Cloudflare. NUNCA en GitHub.",
        f"API_BASE_URL={sitio}/api",
        f"API_TOKEN={clave}",
        *extras,
        "",
    ])


def migrar() -> None:
    pe.titulo(f"Migrar perfil principal ({NOMBRE}) a Cloudflare")
    pe.revisar_equipo()
    if ".workers.dev/" in _leer_env_completo(RUTA_ENV_ACTUAL).get("API_BASE_URL", ""):
        # importar otra vez pisaria lo nuevo con lo viejo de InfinityFree
        raise pe.Alto("tu perfil ya está en Cloudflare. Tu enlace y tu clave están en instancias/rodrigo/para_compartir.txt")

    pe.titulo("1/4  Tu cuenta de Cloudflare")
    sub = pe.conectar_cuenta(NOMBRE)
    sitio = f"https://gym-{NOMBRE}.{sub}.workers.dev"
    clave = pe.lee_env(RUTA_ENV).get("API_TOKEN") or pe.nueva_clave()
    env_bak_txt = RUTA_ENV_BAK.read_text(encoding="utf-8") if RUTA_ENV_BAK.exists() else (RUTA_ENV_ACTUAL.read_text(encoding="utf-8") if RUTA_ENV_ACTUAL.exists() else "")
    RUTA_ENV.write_text(_armar_motor_env(sitio, clave, env_bak_txt), encoding="utf-8")

    pe.titulo("2/4  Publicar GymTracker + Nutri en Cloudflare (unos 5-8 minutos)")
    pe.guardar_secreto(f"MOTOR_ENV_{NOMBRE.upper()}", RUTA_ENV.read_text(encoding="utf-8"))
    commit = pe.publicar(NOMBRE, sitio, principal=True)
    corrida = pe.esperar(pe.PUBLICAR, "--event", "push", "--commit", commit) if commit else pe.correr_en_github(pe.PUBLICAR)
    if corrida["conclusion"] != "success":
        raise pe.Alto(f"Algo falló al publicar: {corrida['url']}\nInfinityFree sigue intacto.")

    pe.titulo("3/4  Importar y verificar todo tu historial en D1")
    datos = respaldo()                       # recien bajado: nada de lo que hayas registrado hoy se queda atras
    importar_y_verificar(f"{sitio}/api", clave, datos)

    pe.titulo("4/4  Activar motor en la nube sobre Cloudflare")
    nuevo_env = RUTA_ENV.read_text(encoding="utf-8")
    pe.guardar_secreto("MOTOR_ENV", nuevo_env)
    RUTA_ENV_ACTUAL.write_text(nuevo_env, encoding="utf-8")
    mensaje = (
        f"Tu app principal (GymTracker + Nutri): {sitio}\n"
        f"Tu clave: {clave}\n\n"
        "1. Abre el enlace en tu celular (iPhone: Safari; Android: Chrome) y pega tu clave.\n"
        "2. Compartir (en Android, los tres puntos) -> Agregar a inicio.\n"
        "3. Abre la app desde ese icono. Si te pide la clave otra vez, pégala: es la última.\n"
        "Tu comida está abajo, en el botón Comida.\n"
        "Nota: tus sitios viejos de InfinityFree quedaron sin cambios como respaldo. No registres nada ahí: ya no se copia.\n"
    )
    (CARPETA / "para_compartir.txt").write_text(mensaje, encoding="utf-8")
    corrida_m = pe.correr_en_github("motor-nube.yml", "-f", "tarea=auto")
    if corrida_m["conclusion"] != "success":
        raise pe.Alto(f"Tus datos ya están en Cloudflare, pero el motor no terminó en verde: {corrida_m['url']}")
    pe.titulo("LISTO. Perfil principal (rodrigo) migrado y verificado en Cloudflare")
    print(mensaje)
    print("Siguiente paso: para dar de alta otra copia, abre 'Nuevo usuario.bat' (ya no te pedirá la llave de Cloudflare).")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cmd = argv[0] if argv else "migrar"
    try:
        if cmd == "respaldo":
            respaldo()
        elif cmd == "probar_local":
            probar_local()
        elif cmd == "migrar":
            migrar()
        else:
            print(__doc__)
            return 2
        return 0
    except pe.Alto as e:
        print(f"\nALTO: {e}")
    except (KeyboardInterrupt, EOFError):
        print("\nCancelado. Lo que ya se hizo se conserva.")
    return 1


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    sys.exit(main())
