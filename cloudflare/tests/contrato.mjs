// La API de Cloudflare (worker.mjs) contesta lo que esperan las apps y el motor, y lo mismo que la
// de siempre. Datos inventados; corre con el SQLite de Node, sin cuenta ni internet.
//   node cloudflare/tests/contrato.mjs
//   node cloudflare/tests/contrato.mjs http://127.0.0.1:4320/api CLAVE
//       ademas manda el mismo guion a esa direccion (PHP + MySQL, o `wrangler dev`) y compara.
//       OJO: escribe y borra. Solo contra una base de prueba VACIA, nunca contra la de alguien.
import { isDeepStrictEqual } from 'node:util';
import worker from '../worker.mjs';
import { d1Local } from './d1_local.mjs';

const CLAVE = 'clave-de-prueba-00';
const [OTRA, CLAVE_OTRA] = process.argv.slice(2);
if (OTRA && !/^http:\/\/(127\.0\.0\.1|localhost):\d+\/api$/.test(OTRA)) throw new Error('Solo contra esta computadora.');

const env = { DB: d1Local(), API_TOKEN: CLAVE };
const servidores = [{ nombre: 'worker', ids: [], pide: (ruta, op) => worker.fetch(new Request(`https://prueba/api/${ruta}`, op), env), clave: CLAVE }];
if (OTRA) servidores.push({ nombre: 'otra', ids: [], pide: (ruta, op) => fetch(`${OTRA}/${ruta}`, op), clave: CLAVE_OTRA });

let [bien, mal] = [0, 0];
function check(que, ok, detalle = '') {
  if (ok) bien++;
  else {
    mal++;
    console.log(`[X  ] ${que}${detalle ? `\n       ${detalle}` : ''}`);
  }
}

/** Deja comparables dos respuestas: los id por su orden, las horas por si hay o no, y los numeros del CSV como numeros. */
function normal(v, ids, llave = '') {
  if (Array.isArray(v)) {
    const l = v.map((x) => normal(x, ids));
    return llave === 'recetas' || llave === 'alimentos' ? l.sort() : l;
  }
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, normal(x, ids, k)]).sort(([a], [b]) => (a < b ? -1 : 1)));
  if (llave === 'id' && ids.includes(v)) return `#${ids.indexOf(v)}`;
  if (llave === 'actualizado_en' || llave === 'pedido') return v === null ? null : 'hora';
  return v;
}
const csv = (t) => t.trim().split('\n').filter(Boolean).map((r) => (r.trimEnd().match(/("([^"]|"")*"|[^,]*)(,|$)/g) ?? [])
  .slice(1, 17).map((c) => c.replace(/,$/, '').replace(/^"|"$/g, '').replaceAll('""', '"')).map((c) => (c !== '' && !Number.isNaN(Number(c)) ? Number(c) : c)));

/** Un paso del guion. `datos` y `ver` reciben los id reales de cada servidor. Devuelve la respuesta del worker. */
async function paso(que, ruta, datos, ver, { clave, metodo } = {}) {
  const r = [];
  for (const s of servidores) {
    const d = typeof datos === 'function' ? datos(s.ids) : datos;
    const resp = await s.pide(typeof ruta === 'function' ? ruta(s.ids) : ruta, {
      method: metodo ?? (d === undefined ? 'GET' : 'POST'), headers: { 'X-API-Token': clave ?? s.clave, 'Content-Type': 'application/json' },
      body: d === undefined ? undefined : JSON.stringify(d)
    });
    const texto = await resp.text();
    let cuerpo;
    try { cuerpo = JSON.parse(texto); } catch { cuerpo = csv(texto); }
    r.push([resp.status, cuerpo]);
    if (ver) check(`${que} (${s.nombre})`, ver(cuerpo, resp.status, s.ids), `${resp.status} ${texto.slice(0, 300)}`);
  }
  if (r.length > 1) {
    const [a, b] = r.map((x, i) => normal(x, servidores[i].ids));
    check(`${que}: igual en las dos`, isDeepStrictEqual(a, b), `worker ${JSON.stringify(a).slice(0, 600)}\n       otra   ${JSON.stringify(b).slice(0, 600)}`);
  }
  return r[0][1];
}
const falla = (estado, texto) => (c, e) => e === estado && c.ok === false && (!texto || c.error.includes(texto));
const bienHecho = (c, e) => e === 200 && c.ok === true;

// ── fechas del guion ──
const mas = (f, n) => new Date(Date.parse(`${f}T00:00:00Z`) + n * 864e5).toISOString().slice(0, 10);
const hoy = new Date(Date.now() - 6 * 3600e3).toISOString().slice(0, 10);
const lunes = mas(hoy, -((new Date(`${hoy}T00:00:00Z`).getUTCDay() + 6) % 7));
const dia = (n, f = lunes) => `get_rutina_hoy.php?fecha=${mas(f, n - 1)}`;

const fila = (dia_semana, orden, ejercicio, extra = {}) => ({ semana_inicio: lunes, dia_semana, nombre_dia: `Dia ${dia_semana}`, bloque: 'B - Volumen', orden, ejercicio,
  tecnica: 'Tradicional Suave', series_objetivo: 2, reps_min: 10, reps_max: 15, descanso_seg: 90, peso_sugerido: 12.5, notas: 'Despacio; "sin aguantar" el aire, ¿sí?', ...extra });
const PLAN = [fila(1, 1, 'Prensa'), fila(1, 2, 'Remo', { peso_sugerido: null, notas: null, reps_max: null }), fila(3, 1, 'Jalon', { series_objetivo: 1.5 }),
  fila(3, 2, 'Press', { bloque: null, tecnica: null }), fila(5, 1, 'Prensa', { peso_sugerido: '40' }), fila(6, 1, 'Descanso Activo', { series_objetivo: 0, descanso_seg: null }),
  { ...fila(5, 9, '  '), orden: 9 }];

async function leerIds() {
  for (const s of servidores) {
    s.ids = [];
    for (let d = 1; d <= 7; d++) {
      const r = await (await s.pide(dia(d), { headers: { 'X-API-Token': s.clave } })).json();
      s.ids.push(...r.rutina.map((f) => f.id));
    }
    s.ids.sort((a, b) => a - b);
  }
}

// ── entrada ──
await paso('otra clave no entra', dia(1), undefined, falla(401, 'Token invalido'), { clave: 'otra' });
await paso('sin clave tampoco', dia(1), undefined, falla(401), { clave: '' });
const directo = (ruta, op) => worker.fetch(new Request(`https://prueba${ruta}`, op), env);
check('la clave en la direccion no sirve', (await directo(`/api/get_menu.php?token=${CLAVE}`)).status === 401);
check('sin clave puesta en el servidor no entra nadie', (await worker.fetch(new Request('https://prueba/api/get_menu.php', { headers: { 'X-API-Token': '' } }), { DB: env.DB })).status === 401);
const con = { headers: { 'X-API-Token': CLAVE } };
check('lo que no existe da 404', (await directo('/api/constructor.php', con)).status === 404 && (await directo('/api/bootstrap.php', con)).status === 404);
check('guardar pide POST y leer GET', (await directo('/api/guardar_peso.php', con)).status === 405 && (await directo('/api/get_peso.php', { ...con, method: 'POST', body: '{}' })).status === 405);
check('un JSON roto da 400', (await directo('/api/guardar_peso.php', { ...con, method: 'POST', body: '{"peso":' })).status === 400);
check('nada se guarda en caches', (await directo('/api/get_menu.php', con)).headers.get('Cache-Control') === 'no-store');

// ── base recien creada ──
await paso('sin config todavia', 'get_config_motor.php', undefined, (c) => c.ok && c.config === null);
await paso('sin menu todavia', 'get_menu.php', undefined, (c) => c.ok && c.menu === null);
await paso('sin rutina todavia', dia(1), undefined, (c) => c.ok && c.rutina.length === 0);
await paso('sin historial: CSV vacio', 'exportar_csv.php', undefined, (c) => Array.isArray(c) && c.length === 0);
await paso('sin check-in', 'get_checkin.php', undefined, (c) => c.ok && c.evaluacion === null && c.pendiente === null);
await paso('sin nutricion', 'get_nutricion.php', undefined, (c) => c.ok && c.meta === null && c.dias.length === 0);

// ── plan ──
await paso('sube la semana', 'actualizar_plan.php', { semana_inicio: lunes, rutina: PLAN }, (c) => c.ok && c.procesados === 6 && c.solo_dias === null);
await leerIds();
for (let d = 1; d <= 7; d++) await paso(`rutina del dia ${d}`, dia(d), undefined, bienHecho);
await paso('los decimales salen como texto', dia(3), undefined, (c) => c.rutina[0].series_objetivo === '1.5' && c.rutina[0].peso_sugerido === '12.50' && c.rutina[1].bloque === null);
await paso('un peso vacio sigue vacio', dia(1), undefined, (c) => c.rutina[1].peso_sugerido === null && c.rutina[1].notas === null);
await paso('la semana que sigue ensena la ultima que haya', dia(1, mas(lunes, 7)), undefined, (c) => c.rutina.length === 2 && c.rutina[0].semana_inicio === lunes);
await paso('una semana anterior no ensena nada', dia(1, mas(lunes, -7)), undefined, (c) => c.rutina.length === 0);
await paso('plan vacio', 'actualizar_plan.php', { semana_inicio: lunes, rutina: [] }, falla(400));
await paso('solo_dias vacio', 'actualizar_plan.php', { semana_inicio: lunes, rutina: PLAN, solo_dias: [] }, falla(400, 'vacio'));
await paso('solo_dias fuera de rango', 'actualizar_plan.php', { semana_inicio: lunes, rutina: PLAN, solo_dias: [9] }, falla(400, '1 a 7'));

// ── entrenos ──
const serie = (plan_id, ejercicio, extra = {}) => ({ plan_id, ejercicio, tecnica: 'Tradicional Suave', numero_serie: 1, peso_kg: 12.5, repeticiones: 12, rpe: 6, ...extra });
await paso('guarda el entreno', 'guardar_entreno.php', (ids) => ({ fecha_entreno: hoy, reemplazar: true, items: [
  serie(ids[0], 'Prensa', { notas: ' asiento en 4 ' }), serie(ids[0], 'Prensa', { numero_serie: 2, peso_kg: '15', notas: `Tramos: ${'x'.repeat(20)}` }),
  serie(99999, 'Remo', { notas: 'ñ'.repeat(300) }), serie(undefined, 'Zumba, "libre"', { peso_kg: 0, tecnica: null })] }), (c) => c.ok && c.inserted === 4 && c.reemplazado === true);
await paso('volver a guardar no duplica', 'guardar_entreno.php', (ids) => ({ fecha_entreno: hoy, reemplazar: true, items: [
  serie(ids[0], 'Prensa', { notas: 'asiento en 4' }), serie(ids[0], 'Prensa', { numero_serie: 2, peso_kg: 15, notas: 'Tramos: 8+3' }), serie(99999, 'Remo', { notas: 'ñ'.repeat(300) }),
  serie(null, 'Zumba, "libre"', { peso_kg: 0, tecnica: null })] }), bienHecho);
await paso('sin reemplazar, se agrega', 'guardar_entreno.php', (ids) => ({ fecha_entreno: mas(hoy, -40), items: [serie(ids[2], 'Jalon', { rpe: 10 })] }), (c) => c.ok && c.reemplazado === false);
await paso('historial de 30 dias', 'get_historial.php', undefined, (c) => c.series.length === 4 && c.series[1].peso_kg === '15.00');
await paso('historial de 90 dias', 'get_historial.php?dias=500', undefined, (c) => c.dias === 90 && c.series.length === 5);
const notas = await paso('la nota de cada ejercicio, sin los tramos', 'get_notas.php', undefined, (c) => c.notas.length === 2);
check('la nota larga se corta en 200 letras', [...notas.notas.find((n) => n.ejercicio === 'Remo').notas].length === 200);
await paso('CSV para el motor', 'exportar_csv.php', undefined, (c) => c.length === 6 && c[0][0] === 'fecha_entreno' && c.some((f) => f[1] === 'Zumba, "libre"') && c.some((f) => f[7] === 180));
await paso('RPE invalido', 'guardar_entreno.php', { fecha_entreno: hoy, items: [serie(1, 'Prensa', { rpe: 0 })] }, falla(400, 'RPE'));
await paso('entreno sin series', 'guardar_entreno.php', { fecha_entreno: hoy, items: [] }, falla(400));
await paso('entreno con fecha mala', 'guardar_entreno.php', { fecha_entreno: '2026-02-31', items: [serie(1, 'Prensa')] }, falla(400, 'Fecha'));
await paso('nada de lo invalido se guardo', 'get_historial.php?dias=90', undefined, (c) => c.series.length === 5);
await paso('corrige un nombre', 'renombrar_ejercicio.php', { fecha_entreno: hoy, de: 'Remo', a: 'Remo en Polea' }, (c) => c.renombradas === 1);
await paso('corregir con el mismo nombre', 'renombrar_ejercicio.php', { fecha_entreno: hoy, de: 'Remo', a: 'Remo' }, falla(400));

// ── "Mi semana" ──
await paso('sin mover nada', 'get_horario.php', undefined, (c) => c.orden === null && c.originales.length === 0 && c.semana_inicio === lunes);
await paso('mueve un dia y su accesorio', 'guardar_horario.php', (ids) => ({ semana_inicio: hoy, orden: [1, 3, 2, 4, 5, 6, 7],
  cambios: [{ id: ids[3], dia: 5, orden: 2, nota: ' va aqui ' }, { id: ids[0], dia: 3, orden: 9, nota: null }, { id: 99999, dia: 1, orden: 1 }] }),
(c) => c.aplicados === 1 && c.orden.join('') === '1324567');                       // la prensa ya se entreno: no se mueve
await paso('el accesorio esta en su dia nuevo', dia(5), undefined, (c) => c.rutina.length === 2 && c.rutina[1].ejercicio === 'Press' && c.rutina[1].nombre_dia === 'Dia 5' && c.rutina[1].notas === 'va aqui');
await paso('y se sabe como estaba', 'get_horario.php', undefined, (c) => c.orden.join('') === '1324567' && c.originales.length === 1 && c.originales[0].dia_semana === 3);
await paso('mover otra vez no acumula', 'guardar_horario.php', (ids) => ({ semana_inicio: lunes, orden: [2, 1, 3, 4, 5, 6, 7], cambios: [{ id: ids[3], dia: 1, orden: 3, nota: null }] }), (c) => c.aplicados === 1);
await paso('orden que no es una permutacion', 'guardar_horario.php', { semana_inicio: lunes, orden: [1, 1, 3, 4, 5, 6, 7] }, falla(400, 'permutacion'));
await paso('orden incompleto', 'guardar_horario.php', { semana_inicio: lunes, orden: [1, 2] }, falla(400, '7 dias'));
await paso('un cambio mal armado no tira el orden', 'guardar_horario.php', { semana_inicio: lunes, orden: [2, 1, 3, 4, 5, 6, 7], cambios: [{ id: 1, dia: 9, orden: 1 }] },
  (c) => c.ok && c.aplicados === 0 && c.error_cambios.startsWith('Cambio invalido'));
await paso('restaurar deja todo como estaba', 'guardar_horario.php', { semana_inicio: lunes, restaurar: true, cambios: [] }, (c) => c.orden === null && c.aplicados === 0);
for (const d of [1, 3, 5]) await paso(`dia ${d} como al principio`, dia(d), undefined, bienHecho);

// ── volver a subir la semana ──
await paso('sube solo el sabado', 'actualizar_plan.php', { semana_inicio: lunes, rutina: [fila(6, 1, 'Caminata'), fila(1, 1, 'No entra')], solo_dias: [6, 7] }, (c) => c.procesados === 1 && c.solo_dias.join() === '6,7');
await paso('lo demas conserva su id y sus series', dia(1), undefined, (c, _e, ids) => c.rutina[0].id === ids[0]);
await paso('sube la semana entera otra vez', 'actualizar_plan.php', { semana_inicio: lunes, rutina: PLAN }, bienHecho);
const viejos = servidores.map((s) => [...s.ids]);
await leerIds();
check('un id borrado no se vuelve a usar', servidores.every((s, i) => s.ids.every((id) => id > Math.max(...viejos[i]))));
await paso('el historial no se pierde, solo el enlace', 'exportar_csv.php', undefined, (c) => c.length === 6 && c.slice(1).every((f) => f[8] === ''));

// ── encuesta y preferencias ──
await paso('encuesta al empezar', 'guardar_feedback.php', { fecha: hoy, items: [{ tipo: 'musculo', clave: 'pecho', agujetas: 2 }, { tipo: 'dia', clave: 'energia', carga: 3 }] }, (c) => c.guardadas === 2);
await paso('al terminar completa la misma fila', 'guardar_feedback.php', { fecha: hoy, items: [{ tipo: 'musculo', clave: 'pecho', bombeo: 3, carga: '1' }, { tipo: 'ejercicio', clave: 'Prensa', dolor: 0 }] }, bienHecho);
await paso('la encuesta completa', 'get_feedback.php', undefined, (c) => c.feedback.length === 3 && c.feedback[0].agujetas === 2 && c.feedback[0].bombeo === 3 && c.feedback[0].carga === 1 && c.feedback[2].dolor === 0);
await paso('valor fuera de escala', 'guardar_feedback.php', { fecha: hoy, items: [{ tipo: 'musculo', clave: 'pecho', bombeo: 7 }] }, falla(400, 'rango'));
await paso('pregunta que no existe', 'guardar_feedback.php', { fecha: hoy, items: [{ tipo: 'dia', clave: 'humor', carga: 1 }] }, falla(400));
await paso('usar siempre', 'guardar_preferencia.php', { original: 'Prensa', reemplazo: 'Extension de Pierna' }, bienHecho);
await paso('cambiar de opinion', 'guardar_preferencia.php', { original: 'Prensa', reemplazo: 'Prensa Horizontal' }, bienHecho);
await paso('una sola preferencia por ejercicio', 'get_preferencias.php', undefined, (c) => c.preferencias.length === 1 && c.preferencias[0].reemplazo === 'Prensa Horizontal');
await paso('por el mismo no', 'guardar_preferencia.php', { original: 'Prensa', reemplazo: 'PRENSA' }, falla(400));
await paso('volver al original', 'guardar_preferencia.php', { original: 'Prensa', baja: true }, (c) => c.baja === true);
await paso('sin preferencias', 'get_preferencias.php', undefined, (c) => c.preferencias.length === 0);

// ── avisos ──
const aviso = { endpoint: `https://push.example.com/${'a'.repeat(60)}`, keys: { p256dh: 'B'.repeat(87), auth: 'c'.repeat(22) } };
await paso('activa los avisos', 'guardar_suscripcion.php', aviso, bienHecho);
await paso('activarlos dos veces no duplica', 'guardar_suscripcion.php', { ...aviso, keys: { ...aviso.keys, auth: 'd'.repeat(22) } }, bienHecho);
await paso('a quien avisar', 'get_suscripciones.php', undefined, (c) => c.suscripciones.length === 1 && c.suscripciones[0].auth === 'd'.repeat(22));
await paso('suscripcion rara', 'guardar_suscripcion.php', { endpoint: 'http://no-segura.example.com/x' }, falla(400));
await paso('apagar los avisos', 'guardar_suscripcion.php', { endpoint: aviso.endpoint, baja: true }, (c) => c.baja === true);

// ── Nutri ──
await paso('meta del motor', 'guardar_meta_nutricion.php', { proteina_min: 85, proteina_max: 110, kcal: 1900, peso: 88.04, enfoque: 'recomposicion!' }, bienHecho);
await paso('meta al reves', 'guardar_meta_nutricion.php', { proteina_min: 110, proteina_max: 85 }, falla(400, 'Rango'));
await paso('meta fuera de rango', 'guardar_meta_nutricion.php', { proteina_min: 5, proteina_max: 85 }, falla(400));
await paso('lo que comio hoy', 'guardar_proteina.php', { fecha: hoy, proteina_g: 61.25, porciones: { huevo: 2, frijol: 0, menu_comida: 40, mk_comida: 650, mc_comida: 80 } }, bienHecho);
await paso('meta y dia', 'get_nutricion.php', undefined, (c) => c.meta.peso === '88.0' && c.meta.enfoque === 'recomposicion' && c.dias[0].proteina_g === 61.3 && c.dias[0].porciones.mk_comida === 650 && !('frijol' in c.dias[0].porciones));
await paso('un dia sin nada', 'guardar_proteina.php', { fecha: mas(hoy, -1), proteina_g: 0, porciones: {} }, bienHecho);
await paso('las porciones vacias son un objeto', 'get_nutricion.php', undefined, (c) => !Array.isArray(c.dias[0].porciones));
await paso('porciones absurdas', 'guardar_proteina.php', { fecha: hoy, proteina_g: 10, porciones: { huevo: 51 } }, falla(400, 'Porciones'));
await paso('proteina absurda', 'guardar_proteina.php', { fecha: hoy, proteina_g: 601 }, falla(400, 'Proteina'));
const menu = { semana_inicio: lunes, costo: 514.5, dias: [{ dia: 1, comidas: { desayuno: 'Huevos con nopales' } }], nota: 'Ñ, "comillas" y /diagonales/' };
await paso('sube el menu', 'guardar_menu.php', { semana_inicio: lunes, menu }, bienHecho);
await paso('lee el menu', 'get_menu.php', undefined, (c) => isDeepStrictEqual(c.menu, menu));
await paso('menu de hace 3 semanas', `get_menu.php?fecha=${mas(lunes, -1)}`, undefined, (c) => c.menu === null);
await paso('el menu caduca a las 2 semanas', `get_menu.php?fecha=${mas(lunes, 14)}`, undefined, (c) => c.menu === null);
await paso('menu sin dias', 'guardar_menu.php', { semana_inicio: lunes, menu: { costo: 1 } }, falla(400, 'Menu'));
await paso('favorita', 'guardar_favorito.php', { id: 'pollo_mole' }, bienHecho);
await paso('no le gusta', 'guardar_no_me_gusta.php', { tipo: 'receta', id: 'pollo_mole' }, bienHecho);
await paso('no le gusta un alimento', 'guardar_no_me_gusta.php', { tipo: 'alimento', id: 'higado' }, bienHecho);
await paso('ya no es favorita', 'get_favoritos.php', undefined, (c) => c.recetas.length === 0);
await paso('lo que no le gusta', 'get_no_me_gusta.php', undefined, (c) => c.recetas.join() === 'pollo_mole' && c.alimentos.join() === 'higado');
await paso('vuelve a gustarle', 'guardar_favorito.php', { id: 'pollo_mole' }, bienHecho);
await paso('y sale de "no me gusta"', 'get_no_me_gusta.php', undefined, (c) => c.recetas.length === 0 && c.alimentos.length === 1);
await paso('quitar los dos', 'guardar_no_me_gusta.php', { tipo: 'alimento', id: 'higado', baja: true }, (c) => c.baja === true);
await paso('id raro', 'guardar_favorito.php', { id: 'Pollo; DROP TABLE' }, falla(400, 'Id'));
await paso('se pesa con cintura', 'guardar_peso.php', { fecha: hoy, peso: 88.04, cintura: 101.5 }, bienHecho);
await paso('se vuelve a pesar sin cintura', 'guardar_peso.php', { fecha: hoy, peso: '87.6' }, bienHecho);
await paso('conserva la cintura', 'get_peso.php', undefined, (c) => c.pesos.length === 1 && c.pesos[0].peso === 87.6 && c.pesos[0].cintura === 101.5);
await paso('peso imposible', 'guardar_peso.php', { fecha: hoy, peso: 12 }, falla(400, 'Peso'));
await paso('cintura imposible', 'guardar_peso.php', { fecha: hoy, peso: 80, cintura: 10 }, falla(400, 'Cintura'));

// ── check-in ──
await paso('evaluacion del motor', 'guardar_checkin.php', { evaluacion: { estado: 'estable', kcal_delta: -100, tendencia: 0.1 } }, bienHecho);
await paso('la app no inventa un ajuste', 'aplicar_ajuste.php', { kcal_delta: -200 }, falla(409));
await paso('ajuste enorme', 'aplicar_ajuste.php', { kcal_delta: -900 }, falla(400));
await paso('acepta el sugerido', 'aplicar_ajuste.php', { kcal_delta: -100 }, bienHecho);
await paso('queda pendiente', 'get_checkin.php', undefined, (c) => c.pendiente.delta === -100 && c.pendiente.pedido !== null && c.evaluacion.kcal_delta === -100);
await paso('otra evaluacion no borra el pedido', 'guardar_checkin.php', { evaluacion: { estado: 'estable', kcal_delta: -100 } }, bienHecho);
await paso('sigue pendiente', 'get_checkin.php', undefined, (c) => c.pendiente?.delta === -100);
await paso('el motor lo aplica', 'guardar_checkin.php', { evaluacion: { estado: 'aplicado', kcal_delta: 0 }, aplicado: true }, bienHecho);
await paso('ya no hay pendiente', 'get_checkin.php', undefined, (c) => c.pendiente === null);
await paso('cancelar', 'aplicar_ajuste.php', { cancelar: true }, (c) => c.cancelado === true);

// ── reloj ──
await paso('importa el reloj', 'guardar_reloj.php', { dias: [{ fecha: hoy, sueno_min: 412.4, pulso_noche: 58, hrv: 41.26, pasos: 6200 }, { fecha: 'ayer' }],
  entrenos: [{ inicio: `${hoy} 08:00:00`, fin: `${hoy} 08:42:10`, tipo: 'Walking!', minutos: 42.17, pulso_prom: 101 }, { inicio: `${hoy} 25:00:00`, fin: `${hoy} 08:42:10`, tipo: 'Walking', minutos: 5 }] },
(c) => c.dias === 1 && c.entrenos === 1);
await paso('otra importacion con menos datos', 'guardar_reloj.php', { dias: [{ fecha: hoy, pasos: 7100, pulso_noche: 900 }] }, bienHecho);
await paso('conserva lo que ya habia', 'get_reloj.php', undefined, (c) => c.dias[0].pasos === 7100 && c.dias[0].sueno_min === 412 && c.dias[0].pulso_noche === 58 && c.dias[0].hrv === 41.3 && c.entrenos[0].minutos === 42.2 && c.entrenos[0].tipo === 'Walking');

// ── config ──
const config = { enfoque: 'recomposicion', cuidados: ['presion'], menu_presupuesto: 600, deporte: null, nota: 'á' };
await paso('sube la config', 'guardar_config_motor.php', { config }, bienHecho);
await paso('baja la misma', 'get_config_motor.php', undefined, (c) => isDeepStrictEqual(c.config, config));
// ── solo en Cloudflare: la semana en una visita y los ajustes del telefono ──
const pide = async (ruta, d) => { const r = await directo(`/api/${ruta}`, d ? { ...con, method: 'POST', body: JSON.stringify(d) } : con); return [r.status, await r.json()]; };
{
  const [, sem] = await pide(`get_semana.php?fecha=${hoy}`);
  let iguales = sem.dias.length === 7 && sem.semana_inicio === lunes && sem.horario.ok;
  for (let d = 1; d <= 7; d++) iguales &&= isDeepStrictEqual(sem.dias[d - 1], (await pide(dia(d)))[1].rutina);
  check('la semana en una visita es igual a sus 7 dias', iguales);
  const [e1] = await pide('guardar_ajustes.php', { ajustes: { menu_presupuesto: 750, menu_adultos: 2 }, rehacer_menu: true });
  const c1 = (await pide('get_config_motor.php'))[1].config;
  check('un ajuste cambia solo lo suyo', e1 === 200 && c1.menu_presupuesto === 750 && c1.menu_adultos === 2 && c1.enfoque === 'recomposicion' && c1.cuidados.join() === 'presion' && !!c1.rehacer_menu);
  const malos = [{ ajustes: { menu_presupuesto: 5 } }, { ajustes: { kcal_deficit: 900 } }, { ajustes: { cuidados: [] } }, { ajustes: {} }, { ajustes: { duracion_min: 61 } }];
  check('lo que no se puede cambiar desde el telefono se rechaza', (await Promise.all(malos.map((m) => pide('guardar_ajustes.php', m)))).every(([e]) => e === 400));
}
await paso('una lista no es config', 'guardar_config_motor.php', { config: [1, 2] }, falla(400));

console.log(`${bien} bien, ${mal} mal${OTRA ? ` (comparada con ${OTRA})` : ''}`);
console.log(mal ? 'RESULTADO: la API de Cloudflare NO cumple.' : 'RESULTADO: todas las pruebas pasaron.');
process.exit(mal ? 1 : 0);
