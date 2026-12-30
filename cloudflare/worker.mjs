// La API de GymTracker y Nutri en Cloudflare Workers + D1, para las copias de OTRAS personas.
// Guia: docs/NUEVO_USUARIO.md.
//
// Mismas direcciones y mismas respuestas que infinityfree/api/*.php, asi las apps y el motor
// no notan la diferencia (cloudflare/tests/contrato.mjs manda lo mismo a las dos y compara).
// Dos cosas cambian a proposito: la clave solo se acepta en el encabezado X-API-Token (en la
// direccion quedaria en los registros) y nada se guarda en caches (son datos de salud).

class Mal extends Error {
  constructor(mensaje, estado = 400) {
    super(mensaje);
    this.estado = estado;
  }
}

const respuesta = (texto, estado = 200, tipo = 'application/json') =>
  new Response(texto, { status: estado, headers: { 'Content-Type': `${tipo}; charset=utf-8`, 'Cache-Control': 'no-store' } });

// ── fechas (hora de la Ciudad de Mexico: UTC-6 todo el ano) ──────────────────
const dia0 = (f) => new Date(`${f}T00:00:00Z`);
const hoy = () => new Date(Date.now() - 6 * 3600e3).toISOString().slice(0, 10);
const masDias = (f, n) => new Date(dia0(f).getTime() + n * 864e5).toISOString().slice(0, 10);
const diaSemana = (f) => dia0(f).getUTCDay() || 7;
const lunesDe = (f) => masDias(f, 1 - diaSemana(f));

function esFecha(f) {
  const d = typeof f === 'string' && /^\d{4}-\d\d-\d\d$/.test(f) ? dia0(f) : null;
  return !!d && !Number.isNaN(d.getTime()) && d.toISOString().startsWith(f);
}
const esFechaHora = (t) => typeof t === 'string' && /^.{10} ([01]\d|2[0-3])(:[0-5]\d){2}$/.test(t) && esFecha(t.slice(0, 10));

function fecha(f, defecto) {
  const v = f ?? defecto;
  if (!esFecha(v)) throw new Mal('Fecha invalida');
  return v;
}
/** Primer dia de "los ultimos N dias" que pide la app. */
const desde = (q, defecto, tope) => masDias(hoy(), -dias(q, defecto, tope));
const dias = (q, defecto, tope) => Math.max(1, Math.min(tope, parseInt(q.get('dias') ?? defecto, 10) || 0));

// ── valores ──────────────────────────────────────────────────────────────────
const ent = (v) => Math.trunc(Number(v)) || 0;
const redondo = (n, d = 1) => (n === null ? null : Math.round(n * 10 ** d) / 10 ** d);
/** Los decimales salen como texto ("62.50"), igual que los manda MySQL. */
const fijo = (n, d) => (n === null ? null : n.toFixed(d));
const recorta = (t, n) => [...t].slice(0, n).join('');
const lista = (v) => (Array.isArray(v) ? v : []);

/** Numero dentro del rango, o null. */
function numero(v, min, max) {
  const n = typeof v === 'number' ? v : typeof v === 'string' && v.trim() ? Number(v) : NaN;
  return Number.isFinite(n) && n >= min && n <= max ? n : null;
}
const entero = (v, min, max) => {
  const n = numero(v, min, max);
  return Number.isInteger(n) ? n : null;
};
const vacio = (v) => v === undefined || v === null || v === '';

/** Un solo INSERT para muchas filas: van en un JSON, porque D1 limita los parametros. */
function insertar(db, tabla, columnas, filas, siYaEsta = '') {
  return db.prepare(`INSERT INTO ${tabla} (${columnas.join(', ')}) SELECT ${columnas.map((c) => `value->>'${c}'`).join(', ')}
    FROM json_each(?1) WHERE true ORDER BY key ${siYaEsta}`).bind(JSON.stringify(filas));
}
const todas = async (db, sql, ...datos) => (await db.prepare(sql).bind(...datos).all()).results;

// ── plan ─────────────────────────────────────────────────────────────────────
const COLUMNAS_PLAN = ['semana_inicio', 'dia_semana', 'nombre_dia', 'bloque', 'orden', 'ejercicio', 'tecnica', 'series_objetivo',
  'reps_min', 'reps_max', 'descanso_seg', 'peso_sugerido', 'notas'];
const filaPlan = (f) => ({ ...f, series_objetivo: fijo(f.series_objetivo, 1), peso_sugerido: fijo(f.peso_sugerido, 2) });

async function get_rutina_hoy(db, q) {
  const f = fecha(q.get('fecha'), hoy());
  const [semana, dia] = [lunesDe(f), diaSemana(f)];
  const filas = await todas(db, `SELECT id, ${COLUMNAS_PLAN.join(', ')} FROM plan_rutina
    WHERE activo = 1 AND dia_semana = ?1
      AND semana_inicio = (SELECT MAX(semana_inicio) FROM plan_rutina WHERE activo = 1 AND semana_inicio <= ?2)
    ORDER BY orden, id`, dia, semana);
  return { ok: true, fecha: f, semana_inicio: semana, dia_semana: dia, rutina: filas.map(filaPlan) };
}

/** Los 7 dias, el orden y los accesorios movidos en una sola visita (antes eran 8). */
async function get_semana(db, q) {
  const semana = lunesDe(fecha(q.get('fecha'), hoy()));
  const filas = await todas(db, `SELECT id, ${COLUMNAS_PLAN.join(', ')} FROM plan_rutina
    WHERE activo = 1 AND semana_inicio = (SELECT MAX(semana_inicio) FROM plan_rutina WHERE activo = 1 AND semana_inicio <= ?1)
    ORDER BY dia_semana, orden, id`, semana);
  const dias = [1, 2, 3, 4, 5, 6, 7].map((d) => filas.filter((f) => f.dia_semana === d).map(filaPlan));
  return { ok: true, semana_inicio: semana, dias, horario: await get_horario(db, new URLSearchParams({ semana_inicio: semana })) };
}

/** Reemplaza la semana completa, o solo `solo_dias` (los demas conservan su id y sus series). */
async function actualizar_plan(db, _q, d) {
  const semana = d.semana_inicio ?? lunesDe(hoy());
  const rutina = lista(d.rutina);
  if (!rutina.length) throw new Mal('Payload sin rutina');
  let solo = null;
  if (!vacio(d.solo_dias)) {
    solo = [...new Set(lista(d.solo_dias).map(ent))];
    if (!solo.length) throw new Mal('solo_dias vacio');
    if (solo.some((x) => x < 1 || x > 7)) throw new Mal('solo_dias: dias de 1 a 7');
  }
  const opcional = (v) => (vacio(v) ? null : ent(v));
  const filas = rutina
    .filter((r) => String(r.ejercicio ?? '').trim() && !vacio(r.dia_semana) && !vacio(r.orden) && (!solo || solo.includes(ent(r.dia_semana))))
    .map((r) => ({
      semana_inicio: r.semana_inicio ?? semana, dia_semana: ent(r.dia_semana), nombre_dia: r.nombre_dia ?? 'Rutina', bloque: r.bloque ?? null,
      orden: ent(r.orden), ejercicio: String(r.ejercicio).trim(), tecnica: r.tecnica ?? null, series_objetivo: Number(r.series_objetivo ?? 1) || 0,
      reps_min: opcional(r.reps_min), reps_max: opcional(r.reps_max), descanso_seg: opcional(r.descanso_seg),
      peso_sugerido: vacio(r.peso_sugerido) ? null : redondo(Number(r.peso_sugerido), 2), notas: r.notas ?? null
    }));
  const semanas = [...new Set(rutina.map((r) => r.semana_inicio ?? semana))];
  await db.batch([
    db.prepare(`DELETE FROM plan_rutina WHERE semana_inicio IN (SELECT value FROM json_each(?1))
      AND (?2 IS NULL OR dia_semana IN (SELECT value FROM json_each(?2)))`).bind(JSON.stringify(semanas), solo && JSON.stringify(solo)),
    insertar(db, 'plan_rutina', COLUMNAS_PLAN, filas)
  ]);
  return { ok: true, procesados: filas.length, semana_inicio: semana, solo_dias: solo };
}

// ── "Mi semana": mover dias y sus accesorios (ver infinityfree/api/ajustes_plan.php) ──
/** Deshace los ajustes de la semana y aplica estos. Una fila ya entrenada no se toca. */
async function moverAccesorios(db, semana, cambios) {
  if (cambios.length > 100) throw new Mal('Demasiados cambios');
  const pedidos = new Map();
  for (const c of cambios) {
    const [id, dia, orden] = [ent(c?.id), ent(c?.dia), ent(c?.orden)];
    if (id < 1 || dia < 1 || dia > 7 || orden < 1 || orden > 60) throw new Mal('Cambio invalido: se espera {id, dia 1-7, orden 1-60, nota}');
    pedidos.set(id, { dia, orden, nota: c.nota == null ? null : recorta(String(c.nota).trim(), 255) });
  }
  const [plan, series, previas] = (await db.batch([
    db.prepare('SELECT id, dia_semana, nombre_dia, orden, notas FROM plan_rutina WHERE semana_inicio = ?1 AND activo = 1').bind(semana),
    db.prepare('SELECT DISTINCT r.plan_id AS id FROM registro_series r JOIN plan_rutina p ON p.id = r.plan_id WHERE p.semana_inicio = ?1').bind(semana),
    db.prepare('SELECT plan_id AS id, dia_semana, nombre_dia, orden, notas FROM plan_ajuste WHERE semana_inicio = ?1').bind(semana)
  ])).map((r) => r.results);
  const filas = new Map(plan.map((f) => [f.id, f]));
  const entrenadas = new Set(series.map((f) => f.id));
  const pasos = [];
  const poner = (id, f) => pasos.push(
    db.prepare('UPDATE plan_rutina SET dia_semana = ?2, nombre_dia = ?3, orden = ?4, notas = ?5 WHERE id = ?1').bind(id, f.dia_semana, f.nombre_dia, f.orden, f.notas));
  for (const o of previas) {
    if (entrenadas.has(o.id) || !filas.has(o.id)) continue;
    poner(o.id, o);
    pasos.push(db.prepare('DELETE FROM plan_ajuste WHERE plan_id = ?1').bind(o.id));
    filas.set(o.id, o);
  }
  // el nombre de cada dia es el de sus filas originales, no lo manda el telefono
  const nombres = new Map([...filas.values()].map((f) => [f.dia_semana, f.nombre_dia]));
  let aplicados = 0;
  for (const [id, c] of pedidos) {
    const f = filas.get(id);
    if (!f || entrenadas.has(id) || !nombres.has(c.dia)) continue;
    pasos.push(db.prepare('INSERT INTO plan_ajuste (plan_id, semana_inicio, dia_semana, nombre_dia, orden, notas) VALUES (?1, ?2, ?3, ?4, ?5, ?6)')
      .bind(id, semana, f.dia_semana, f.nombre_dia, f.orden, f.notas));
    poner(id, { dia_semana: c.dia, nombre_dia: nombres.get(c.dia), orden: c.orden, notas: c.nota ?? f.notas });
    aplicados++;
  }
  if (pasos.length) await db.batch(pasos);
  return aplicados;
}

async function get_horario(db, q) {
  const semana = lunesDe(fecha(q.get('semana_inicio') ?? q.get('fecha'), hoy()));
  const fila = await db.prepare('SELECT orden, actualizado_en FROM horario_semana WHERE semana_inicio = ?1').bind(semana).first();
  const originales = await todas(db, `SELECT a.plan_id AS id, a.semana_inicio, a.dia_semana, a.nombre_dia, p.bloque, a.orden, p.ejercicio, p.tecnica,
      p.series_objetivo, p.reps_min, p.reps_max, p.descanso_seg, p.peso_sugerido, a.notas
    FROM plan_ajuste a JOIN plan_rutina p ON p.id = a.plan_id WHERE a.semana_inicio = ?1 ORDER BY a.dia_semana, a.orden`, semana);
  return { ok: true, semana_inicio: semana, orden: fila ? JSON.parse(fila.orden) : null, actualizado_en: fila?.actualizado_en ?? null,
    originales: originales.map(filaPlan) };
}

async function guardar_horario(db, _q, d) {
  const semana = lunesDe(fecha(d.semana_inicio, hoy()));
  let orden = null;
  if (!d.restaurar && d.orden != null) {
    if (lista(d.orden).length !== 7) throw new Mal('Orden invalido: se esperan 7 dias');
    orden = d.orden.map(ent);
    if ([...orden].sort().join() !== '1,2,3,4,5,6,7') throw new Mal('Orden invalido: debe ser permutacion de 1..7');
    if (orden.join() === '1,2,3,4,5,6,7') orden = null;
  }
  await (orden
    ? db.prepare(`INSERT INTO horario_semana (semana_inicio, orden) VALUES (?1, ?2)
        ON CONFLICT DO UPDATE SET orden = excluded.orden, actualizado_en = CURRENT_TIMESTAMP`).bind(semana, JSON.stringify(orden))
    : db.prepare('DELETE FROM horario_semana WHERE semana_inicio = ?1').bind(semana)).run();
  const r = { ok: true, semana_inicio: semana, orden };
  if (!Array.isArray(d.cambios)) return r;
  // si los accesorios fallan, el orden de los dias ya quedo guardado: es lo que mas importa
  try {
    return { ...r, aplicados: await moverAccesorios(db, semana, d.cambios) };
  } catch (e) {
    return { ...r, aplicados: 0, error_cambios: e instanceof Mal ? e.message : 'No se pudieron mover los accesorios' };
  }
}

// ── entrenos ─────────────────────────────────────────────────────────────────
/** Con `reemplazar`, el envio trae TODAS las series del dia: reenviarlo no duplica nada. */
async function guardar_entreno(db, _q, d) {
  const f = d.fecha_entreno ?? hoy();
  const items = lista(d.items);
  if (!items.length) throw new Mal('No hay series para guardar');
  fecha(f);
  const filas = items.map((s) => {
    const rpe = ent(s.rpe);
    if (rpe < 1 || rpe > 10) throw new Mal('RPE debe estar entre 1 y 10');
    return {
      plan_id: ent(s.plan_id), ejercicio: String(s.ejercicio ?? '').trim(), tecnica: s.tecnica ?? null, numero_serie: ent(s.numero_serie ?? 1),
      peso_kg: redondo(Number(s.peso_kg) || 0, 2), repeticiones: ent(s.repeticiones), rpe, notas: recorta(String(s.notas ?? '').trim(), 200) || null
    };
  });
  const pasos = [
    // un plan_id que ya no existe (la semana se volvio a subir) se guarda sin enlace: mejor eso que perder el entreno
    db.prepare(`INSERT INTO registro_series (plan_id, fecha_entreno, ejercicio, tecnica, numero_serie, peso_kg, repeticiones, rpe, notas)
      SELECT (SELECT id FROM plan_rutina WHERE id = value->>'plan_id'), ?2, value->>'ejercicio', value->>'tecnica', value->>'numero_serie',
        value->>'peso_kg', value->>'repeticiones', value->>'rpe', value->>'notas' FROM json_each(?1) ORDER BY key`).bind(JSON.stringify(filas), f)
  ];
  if (d.reemplazar) pasos.unshift(db.prepare('DELETE FROM registro_series WHERE fecha_entreno = ?1').bind(f));
  await db.batch(pasos);
  return { ok: true, inserted: filas.length, reemplazado: !!d.reemplazar };
}

async function get_historial(db, q) {
  const series = await todas(db, `SELECT fecha_entreno, ejercicio, tecnica, numero_serie, peso_kg, repeticiones, rpe FROM registro_series
    WHERE fecha_entreno >= ?1 ORDER BY fecha_entreno DESC, id`, desde(q, 30, 90));
  return { ok: true, dias: dias(q, 30, 90), series: series.map((s) => ({ ...s, peso_kg: fijo(s.peso_kg, 2) })) };
}

/** La ultima nota de cada ejercicio (los tramos del Rest-Pause no son notas suyas). */
async function get_notas(db) {
  return { ok: true, notas: await todas(db, `SELECT ejercicio, notas, fecha_entreno FROM registro_series WHERE id IN (
      SELECT MAX(id) FROM registro_series WHERE notas <> '' AND notas NOT LIKE 'Tramos:%' AND fecha_entreno >= ?1 GROUP BY ejercicio)`,
  masDias(hoy(), -180)) };
}

async function exportar_csv(db) {
  const filas = await todas(db, `SELECT r.id, r.fecha_entreno, r.ejercicio, r.tecnica, r.numero_serie, printf('%.2f', r.peso_kg) AS peso_kg,
      r.repeticiones AS reps_hechas, r.rpe, printf('%.2f', r.peso_kg * r.repeticiones) AS tonelaje_serie, p.semana_inicio, p.dia_semana, p.nombre_dia,
      p.bloque, p.series_objetivo, p.reps_min, p.reps_max, p.peso_sugerido
    FROM registro_series r LEFT JOIN plan_rutina p ON p.id = r.plan_id ORDER BY r.fecha_entreno, r.ejercicio, r.numero_serie`);
  const campo = (v) => (v === null ? '' : /^[\w.:-]*$/.test(v) ? v : `"${String(v).replaceAll('"', '""')}"`);
  const renglones = filas.map((f) => Object.values(f).map(campo).join(','));
  return respuesta(filas.length ? [Object.keys(filas[0]).join(','), ...renglones, ''].join('\n') : '', 200, 'text/csv');
}

async function renombrar_ejercicio(db, _q, d) {
  const [f, de, a] = [fecha(d.fecha_entreno), String(d.de ?? '').trim(), String(d.a ?? '').trim()];
  if (!de || !a || de === a || a.length > 150) throw new Mal('Nombres invalidos');
  const r = await db.prepare('UPDATE registro_series SET ejercicio = ?3 WHERE fecha_entreno = ?1 AND ejercicio = ?2').bind(f, de, a).run();
  return { ok: true, renombradas: r.meta.changes };
}

// ── encuesta y "usar siempre" ────────────────────────────────────────────────
const ESCALAS = { bombeo: [1, 3], carga: [1, 3], agujetas: [1, 3], dolor: [0, 1] };

async function get_feedback(db, q) {
  return { ok: true, dias: dias(q, 42, 730), feedback: await todas(db,
    'SELECT fecha, tipo, clave, bombeo, carga, agujetas, dolor FROM feedback_sesion WHERE fecha >= ?1 ORDER BY fecha, id', desde(q, 42, 730)) };
}

/** Responder en dos momentos completa la misma fila sin borrar lo anterior. */
async function guardar_feedback(db, _q, d) {
  const f = fecha(d.fecha);
  const items = lista(d.items);
  if (!items.length || items.length > 60) throw new Mal('Sin respuestas que guardar');
  const columnas = Object.keys(ESCALAS);
  const filas = items.map((it) => {
    const [tipo, clave] = [String(it.tipo ?? ''), String(it.clave ?? '').trim()];
    if (!['musculo', 'ejercicio', 'dia'].includes(tipo) || !clave || clave.length > 160 || (tipo === 'dia' && !['energia', 'sueno'].includes(clave))) {
      throw new Mal('Respuesta invalida');
    }
    const fila = { fecha: f, tipo, clave };
    for (const c of columnas) {
      fila[c] = vacio(it[c]) ? null : entero(it[c], ...ESCALAS[c]);
      if (fila[c] === null && !vacio(it[c])) throw new Mal('Valor fuera de rango');
    }
    return fila;
  });
  await insertar(db, 'feedback_sesion', ['fecha', 'tipo', 'clave', ...columnas], filas,
    `ON CONFLICT DO UPDATE SET ${columnas.map((c) => `${c} = COALESCE(excluded.${c}, ${c})`).join(', ')}`).run();
  return { ok: true, guardadas: filas.length };
}

async function get_preferencias(db) {
  return { ok: true, preferencias: await todas(db, 'SELECT original, reemplazo FROM preferencia_ejercicio ORDER BY id') };
}

async function guardar_preferencia(db, _q, d) {
  const [original, reemplazo] = [String(d.original ?? '').trim(), String(d.reemplazo ?? '').trim()];
  if (!original || original.length > 160) throw new Mal('Ejercicio invalido');
  if (d.baja) {
    await db.prepare('DELETE FROM preferencia_ejercicio WHERE original = ?1').bind(original).run();
    return { ok: true, baja: true };
  }
  if (!reemplazo || reemplazo.length > 160 || reemplazo.toLowerCase() === original.toLowerCase()) throw new Mal('Reemplazo invalido');
  await db.prepare('INSERT INTO preferencia_ejercicio (original, reemplazo) VALUES (?1, ?2) ON CONFLICT DO UPDATE SET reemplazo = excluded.reemplazo')
    .bind(original, reemplazo).run();
  return { ok: true };
}

// ── avisos push ──────────────────────────────────────────────────────────────
async function get_suscripciones(db) {
  return { ok: true, suscripciones: await todas(db, 'SELECT endpoint, p256dh, auth FROM push_suscripciones ORDER BY rowid') };
}

async function guardar_suscripcion(db, _q, d) {
  const endpoint = String(d.endpoint ?? '').trim();
  if (!/^https:\/\/\S{10,490}$/.test(endpoint)) throw new Mal('Suscripcion invalida');
  if (d.baja) {
    await db.prepare('DELETE FROM push_suscripciones WHERE endpoint = ?1').bind(endpoint).run();
    return { ok: true, baja: true };
  }
  const [p256dh, auth] = [String(d.keys?.p256dh ?? ''), String(d.keys?.auth ?? '')];
  if (!/^[\w-]{40,200}$/.test(p256dh) || !/^[\w-]{10,100}$/.test(auth)) throw new Mal('Claves invalidas');
  await db.prepare(`INSERT INTO push_suscripciones (endpoint, p256dh, auth) VALUES (?1, ?2, ?3)
    ON CONFLICT DO UPDATE SET p256dh = excluded.p256dh, auth = excluded.auth`).bind(endpoint, p256dh, auth).run();
  return { ok: true };
}

// ── Nutri ────────────────────────────────────────────────────────────────────
async function get_nutricion(db, q) {
  const meta = await db.prepare('SELECT proteina_min, proteina_max, kcal, peso, enfoque, actualizado_en FROM nutricion_meta WHERE id = 1').first();
  const filas = await todas(db, 'SELECT fecha, proteina_g, porciones FROM nutricion_dia WHERE fecha >= ?1 ORDER BY fecha', desde(q, 14, 180));
  return { ok: true, meta: meta && { ...meta, peso: fijo(meta.peso, 1) }, dias: filas.map((f) => ({ ...f, porciones: JSON.parse(f.porciones) })) };
}

/** El TOTAL del dia. menu_/mk_/mc_/mg_ son lo que comio del menu (proteina, kcal, carbohidratos, grasa). */
async function guardar_proteina(db, _q, d) {
  const f = fecha(d.fecha);
  const gramos = numero(d.proteina_g, 0, 600);
  if (gramos === null) throw new Mal('Proteina fuera de rango');
  const porciones = d.porciones ?? {};
  if (typeof porciones !== 'object' || Object.keys(porciones).length > 80) throw new Mal('Porciones invalidas');
  const limpias = {};
  for (const [id, v] of Object.entries(porciones)) {
    const cuantas = entero(v, 0, id.startsWith('mk_') ? 3000 : /^(mc_|mg_|menu_)/.test(id) ? 300 : 50);
    if (!/^[a-z0-9_]{1,24}$/.test(id) || cuantas === null) throw new Mal('Porciones invalidas');
    if (cuantas > 0) limpias[id] = cuantas;
  }
  await db.prepare(`INSERT INTO nutricion_dia (fecha, proteina_g, porciones) VALUES (?1, ?2, ?3)
    ON CONFLICT DO UPDATE SET proteina_g = excluded.proteina_g, porciones = excluded.porciones`).bind(f, redondo(gramos), JSON.stringify(limpias)).run();
  return { ok: true };
}

async function guardar_meta_nutricion(db, _q, d) {
  const [min, max] = [entero(d.proteina_min, 20, 500), entero(d.proteina_max, 20, 500)];
  const kcal = vacio(d.kcal) ? null : entero(d.kcal, 800, 6000);
  if (min === null || max === null || (kcal === null && !vacio(d.kcal))) throw new Mal('Valor fuera de rango');
  if (max < min) throw new Mal('Rango invalido');
  const enfoque = String(d.enfoque ?? '').replace(/[^a-z_]/g, '').slice(0, 40) || null;
  await db.prepare(`INSERT INTO nutricion_meta (id, proteina_min, proteina_max, kcal, peso, enfoque) VALUES (1, ?1, ?2, ?3, ?4, ?5)
    ON CONFLICT DO UPDATE SET proteina_min = excluded.proteina_min, proteina_max = excluded.proteina_max, kcal = excluded.kcal, peso = excluded.peso,
      enfoque = excluded.enfoque, actualizado_en = CURRENT_TIMESTAMP`).bind(min, max, kcal, redondo(numero(d.peso, 30, 250)), enfoque).run();
  return { ok: true };
}

/** El menu de la semana de `fecha`: el mas reciente de las ultimas 2 semanas. */
async function get_menu(db, q) {
  const f = fecha(q.get('fecha'), hoy());
  const fila = await db.prepare('SELECT datos FROM menu_semana WHERE semana_inicio <= ?1 AND semana_inicio > ?2 ORDER BY semana_inicio DESC LIMIT 1')
    .bind(f, masDias(f, -14)).first();
  return respuesta(`{"ok":true,"menu":${fila?.datos ?? 'null'}}`);          // ya es JSON: sin leerlo y volverlo a armar
}

async function guardar_menu(db, _q, d) {
  const semana = fecha(d.semana_inicio);
  if (!Array.isArray(d.menu?.dias)) throw new Mal('Menu invalido');
  const texto = JSON.stringify(d.menu);
  if (texto.length > 700000) throw new Mal('Menu demasiado grande');
  await db.prepare('INSERT INTO menu_semana (semana_inicio, datos) VALUES (?1, ?2) ON CONFLICT DO UPDATE SET datos = excluded.datos').bind(semana, texto).run();
  return { ok: true };
}

const idComida = (v) => {
  const id = String(v ?? '').trim();
  if (!/^[a-z0-9_]{1,60}$/.test(id)) throw new Mal('Id invalido');
  return id;
};

async function get_no_me_gusta(db) {
  const filas = await todas(db, 'SELECT tipo, id FROM menu_no_me_gusta ORDER BY creado_en, rowid');
  const de = (tipo) => filas.filter((f) => f.tipo === tipo).map((f) => f.id);
  return { ok: true, recetas: de('receta'), alimentos: de('alimento') };
}

/** Una receta que no le gusta deja de ser favorita, y al reves. */
async function guardar_no_me_gusta(db, _q, d) {
  if (!['receta', 'alimento'].includes(d.tipo)) throw new Mal('Tipo invalido');
  const id = idComida(d.id);
  if (d.baja) {
    await db.prepare('DELETE FROM menu_no_me_gusta WHERE tipo = ?1 AND id = ?2').bind(d.tipo, id).run();
    return { ok: true, baja: true };
  }
  await db.batch([
    db.prepare('INSERT OR IGNORE INTO menu_no_me_gusta (tipo, id) VALUES (?1, ?2)').bind(d.tipo, id),
    db.prepare("DELETE FROM menu_favoritos WHERE id = ?2 AND ?1 = 'receta'").bind(d.tipo, id)
  ]);
  return { ok: true };
}

async function get_favoritos(db) {
  return { ok: true, recetas: (await todas(db, 'SELECT id FROM menu_favoritos ORDER BY creado_en, id')).map((f) => f.id) };
}

async function guardar_favorito(db, _q, d) {
  const id = idComida(d.id);
  if (d.baja) {
    await db.prepare('DELETE FROM menu_favoritos WHERE id = ?1').bind(id).run();
    return { ok: true, baja: true };
  }
  await db.batch([
    db.prepare('INSERT OR IGNORE INTO menu_favoritos (id) VALUES (?1)').bind(id),
    db.prepare("DELETE FROM menu_no_me_gusta WHERE tipo = 'receta' AND id = ?1").bind(id)
  ]);
  return { ok: true };
}

async function get_peso(db, q) {
  return { ok: true, pesos: await todas(db, 'SELECT fecha, peso, cintura FROM peso_corporal WHERE fecha >= ?1 ORDER BY fecha', desde(q, 60, 3650)) };
}

/** Un pesaje por dia; sin cintura se conserva la que ya hubiera. */
async function guardar_peso(db, _q, d) {
  const f = fecha(d.fecha);
  const peso = numero(d.peso, 30, 250);
  if (peso === null) throw new Mal('Peso fuera de rango (30-250 kg)');
  const cintura = vacio(d.cintura) ? null : numero(d.cintura, 40, 200);
  if (cintura === null && !vacio(d.cintura)) throw new Mal('Cintura fuera de rango (40-200 cm)');
  await db.prepare(`INSERT INTO peso_corporal (fecha, peso, cintura) VALUES (?1, ?2, ?3)
    ON CONFLICT DO UPDATE SET peso = excluded.peso, cintura = COALESCE(excluded.cintura, cintura)`).bind(f, redondo(peso), redondo(cintura)).run();
  return { ok: true };
}

// ── check-in: la evaluacion del motor y el "Aplicar" de la app ───────────────
async function get_checkin(db) {
  const f = await db.prepare('SELECT evaluacion, aplicar_delta, aplicar_pedido, actualizado_en FROM nutricion_checkin WHERE id = 1').first();
  return { ok: true, evaluacion: f?.evaluacion ? JSON.parse(f.evaluacion) : null,
    pendiente: f && f.aplicar_delta !== null ? { delta: f.aplicar_delta, pedido: f.aplicar_pedido } : null, actualizado_en: f?.actualizado_en ?? null };
}

async function guardar_checkin(db, _q, d) {
  if (typeof d.evaluacion !== 'object' || d.evaluacion === null) throw new Mal('Evaluacion invalida');
  const texto = JSON.stringify(d.evaluacion);
  if (texto.length > 20000) throw new Mal('Evaluacion demasiado grande');
  await db.prepare(`INSERT INTO nutricion_checkin (id, evaluacion) VALUES (1, ?1) ON CONFLICT DO UPDATE SET evaluacion = excluded.evaluacion,
    actualizado_en = CURRENT_TIMESTAMP ${d.aplicado ? ', aplicar_delta = NULL, aplicar_pedido = NULL' : ''}`).bind(texto).run();
  return { ok: true };
}

/** Solo se acepta el ajuste que sugirio el motor en su ultima evaluacion. */
async function aplicar_ajuste(db, _q, d) {
  if (d.cancelar) {
    await db.prepare('UPDATE nutricion_checkin SET aplicar_delta = NULL, aplicar_pedido = NULL WHERE id = 1').run();
    return { ok: true, cancelado: true };
  }
  const delta = entero(d.kcal_delta, -300, 300);
  if (!delta) throw new Mal('Ajuste fuera de rango');
  const { evaluacion } = await get_checkin(db);
  if (ent(evaluacion?.kcal_delta) !== delta) throw new Mal('El ajuste ya no coincide con la sugerencia', 409);
  await db.prepare('UPDATE nutricion_checkin SET aplicar_delta = ?1, aplicar_pedido = CURRENT_TIMESTAMP WHERE id = 1').bind(delta).run();
  return { ok: true };
}

// ── reloj ────────────────────────────────────────────────────────────────────
const RELOJ = { sueno_min: [0, 1440, 0], pulso_noche: [25, 200, 0], pulso_reposo: [25, 200, 0], hrv: [0, 999, 1], pasos: [0, 150000, 0], peso: [30, 250, 1] };

async function get_reloj(db, q) {
  const d = desde(q, 90, 400);
  return { ok: true, dias: await todas(db, `SELECT fecha, ${Object.keys(RELOJ).join(', ')} FROM reloj_dias WHERE fecha >= ?1 ORDER BY fecha`, d),
    entrenos: await todas(db, 'SELECT inicio, fin, tipo, minutos, pulso_prom FROM reloj_entrenos WHERE inicio >= ?1 ORDER BY inicio', d) };
}

/** Reimportar es seguro: un dato que falte en el envio nuevo conserva el que ya habia. */
async function guardar_reloj(db, _q, d) {
  const [porDia, entrenos] = [lista(d.dias), lista(d.entrenos)];
  if (porDia.length > 400 || entrenos.length > 400) throw new Mal('Demasiados datos (maximo 400 dias y 400 entrenos)');
  const medidas = Object.keys(RELOJ);
  const filasDia = porDia.filter((x) => esFecha(x?.fecha)).map((x) => ({
    fecha: x.fecha, ...Object.fromEntries(medidas.map((m) => [m, redondo(numero(x[m], RELOJ[m][0], RELOJ[m][1]), RELOJ[m][2])]))
  }));
  const filasEntreno = entrenos.map((x) => ({
    inicio: x?.inicio, fin: x?.fin, tipo: String(x?.tipo ?? '').replace(/[^A-Za-z0-9]/g, '').slice(0, 60),
    minutos: redondo(numero(x?.minutos, 1, 720)), pulso_prom: redondo(numero(x?.pulso_prom, 30, 230), 0)
  })).filter((x) => esFechaHora(x.inicio) && esFechaHora(x.fin) && x.tipo && x.minutos !== null);
  await db.batch([
    insertar(db, 'reloj_dias', ['fecha', ...medidas], filasDia,
      `ON CONFLICT DO UPDATE SET ${medidas.map((m) => `${m} = COALESCE(excluded.${m}, ${m})`).join(', ')}`),
    insertar(db, 'reloj_entrenos', ['inicio', 'fin', 'tipo', 'minutos', 'pulso_prom'], filasEntreno,
      'ON CONFLICT DO UPDATE SET fin = excluded.fin, minutos = excluded.minutos, pulso_prom = COALESCE(excluded.pulso_prom, pulso_prom)')
  ]);
  return { ok: true, dias: filasDia.length, entrenos: filasEntreno.length };
}

// ── config del motor ─────────────────────────────────────────────────────────
async function get_config_motor(db) {
  const f = await db.prepare('SELECT config, actualizado_en FROM config_motor WHERE id = 1').first();
  return { ok: true, config: f ? JSON.parse(f.config) : null, actualizado_en: f?.actualizado_en ?? null };
}

async function guardar_config_motor(db, _q, d) {
  const c = d.config;
  if (typeof c !== 'object' || c === null || Array.isArray(c) || !Object.keys(c).length) throw new Mal('config debe ser un objeto JSON');
  const texto = JSON.stringify(c);
  if (texto.length > 60000) throw new Mal('config invalida o demasiado grande');
  await db.prepare('INSERT INTO config_motor (id, config) VALUES (1, ?1) ON CONFLICT DO UPDATE SET config = excluded.config, actualizado_en = CURRENT_TIMESTAMP')
    .bind(texto).run();
  return { ok: true };
}

/** Lo que se puede cambiar desde el telefono, con sus limites. Lo demas solo desde la laptop. */
const AJUSTES = {
  duracion_min: (v) => ([60, 75, 90, 120].includes(v) ? v : null),
  menu_presupuesto: (v) => entero(v, 300, 5000),
  menu_adultos: (v) => entero(v, 1, 8),
  menu_ninos: (v) => entero(v, 0, 8)
};

/** Cambia solo esos datos de la config. `rehacer_menu`: el motor arma otro menu en su siguiente corrida (cada hora). */
async function guardar_ajustes(db, _q, d) {
  const cambio = {};
  for (const [k, v] of Object.entries(d.ajustes ?? {})) {
    const bueno = Object.hasOwn(AJUSTES, k) ? AJUSTES[k](v) : null;
    if (bueno === null) throw new Mal(`Ajuste invalido: ${k}`);
    cambio[k] = bueno;
  }
  if (d.rehacer_menu) cambio.rehacer_menu = new Date().toISOString();
  if (!Object.keys(cambio).length) throw new Mal('Nada que cambiar');
  const r = await db.prepare('UPDATE config_motor SET config = json_patch(config, ?1), actualizado_en = CURRENT_TIMESTAMP WHERE id = 1').bind(JSON.stringify(cambio)).run();
  if (!r.meta.changes) throw new Mal('Todavia no hay config', 409);
  return { ok: true };
}

// ── entrada ──────────────────────────────────────────────────────────────────
const LEER = { get_rutina_hoy, get_semana, get_horario, get_historial, get_notas, exportar_csv, get_feedback, get_preferencias, get_suscripciones, get_nutricion,
  get_menu, get_no_me_gusta, get_favoritos, get_peso, get_checkin, get_reloj, get_config_motor };
const GUARDAR = { actualizar_plan, guardar_horario, guardar_entreno, renombrar_ejercicio, guardar_feedback, guardar_preferencia, guardar_suscripcion,
  guardar_proteina, guardar_meta_nutricion, guardar_menu, guardar_no_me_gusta, guardar_favorito, guardar_peso, guardar_checkin, aplicar_ajuste,
  guardar_reloj, guardar_config_motor, guardar_ajustes };

/** Se comparan las huellas, y siempre completas: el tiempo que tarda no da pistas de la clave. */
async function claveCorrecta(dada, buena) {
  const huella = async (t) => new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)));
  const [a, b] = await Promise.all([huella(dada ?? ''), huella(buena ?? '')]);
  return !!buena && a.reduce((dif, x, i) => dif | (x ^ b[i]), 0) === 0;
}

async function atender(request, env, nombre, url) {
  if (!(await claveCorrecta(request.headers.get('X-API-Token'), env.API_TOKEN))) throw new Mal('Token invalido', 401);
  const [lee, guarda] = [Object.hasOwn(LEER, nombre) && LEER[nombre], Object.hasOwn(GUARDAR, nombre) && GUARDAR[nombre]];
  if (!lee && !guarda) throw new Mal('No existe', 404);
  if (request.method !== (lee ? 'GET' : 'POST')) throw new Mal(`Usa ${lee ? 'GET' : 'POST'}`, 405);
  if (lee) return lee(env.DB, url.searchParams);
  const d = await request.json().catch(() => null);
  if (typeof d !== 'object' || d === null) throw new Mal('JSON invalido');
  return guarda(env.DB, url.searchParams, d);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const api = /^\/api\/([a-z_]+)\.php$/.exec(url.pathname);
    try {
      if (!api) throw new Mal('No existe', 404);                 // lo demas (las dos apps) lo sirve Cloudflare sin pasar por aqui
      const r = await atender(request, env, api[1], url);
      return r instanceof Response ? r : respuesta(JSON.stringify(r));
    } catch (e) {
      // un error inesperado no cuenta por que: solo queda el tipo en el registro de su cuenta
      if (!(e instanceof Mal)) console.error(api?.[1], e?.name);
      return respuesta(JSON.stringify({ ok: false, error: e instanceof Mal ? e.message : 'Error en el servidor' }), e instanceof Mal ? e.estado : 500);
    }
  }
};
