// Pruebas de lo que se ajusta HOY en el telefono: sesion corta, dia suave, back-off real,
// tramos extra y dias movidos (app/src/app/sesion-hoy.ts, horario.ts, entreno-data.ts).
//   cd app && npx esbuild tests/sesion-hoy.test.ts --bundle --platform=node --outfile=tests/.hoy.js && node tests/.hoy.js
// semana-real.json: una semana generada por el motor. backoff-motor.json: lo que dice
// python-engine/entrenador.py para el mismo Top Set (la app y el motor usan la misma curva).
import semana from './semana-real.json';
import backoff from './backoff-motor.json';
import { cargaBackoffRts, musculosDe } from '../src/app/entreno-data';
import { diaReal, horarioValido, lunesDe } from '../src/app/horario';
import { conservarEleccion } from '../src/app/menu-semana';
import { CartaHoy, admiteTramos, esPesoCorporal, pesoSuave, sesionCorta, tecnicaSuave, textoTramos } from '../src/app/sesion-hoy';
import type { MenuSemana } from '../src/app/rutina-api.service';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}

// ── Sesion corta ─────────────────────────────────────────────────────────────
const carta = (bloque: string, ejercicio: string, n: number, descanso: number, hechas = 0, extra: Partial<CartaHoy> = {}): CartaHoy => ({
  bloque, musculos: musculosDe(ejercicio), cardio: /cardio/i.test(bloque), superserie: false,
  series: Array.from({ length: n }, (_, i) => ({ descanso, hecho: i < hechas })), ...extra
});
const push = (): CartaHoy[] => [
  carta('A - Fuerza', 'Press de Banca con Barra', 3, 140),
  carta('A - Fuerza', 'Press Militar con Barra', 3, 140),
  carta('B - Volumen', 'Press Inclinado con Mancuernas', 3, 120),
  carta('C - Aislamiento', 'Elevaciones Laterales Mancuernas', 4, 90),
  carta('C - Aislamiento', 'Extension Triceps Polea Cuerda', 3, 90),
  carta('C - Aislamiento', 'Crunch en Polea Alta', 3, 60),
  carta('Cardio', 'Caminata inclinada', 1, 0)
];
console.log('== Hoy tengo 30 / 45 min ==');
const c45 = sesionCorta(push(), 45);
const c30 = sesionCorta(push(), 30);
check('45 min: cabe y conserva los dos pesados completos', c45.minutos <= 45 && c45.series[0] === 3 && c45.series[1] === 3, JSON.stringify(c45));
check('45 min: el cardio se queda para otro dia', c45.series[6] === 0);
check('45 min: junta musculos contrarios (hombro o pecho con abdomen)', c45.pares.length >= 1, JSON.stringify(c45.pares));
check('la pareja queda seguida', c45.pares.every(([a, b]) => c45.orden.indexOf(b) === c45.orden.indexOf(a) + 1));
check('nunca se junta lo pesado del Bloque A', c45.pares.every((p) => !p.includes(0) && !p.includes(1)));
check('30 min: cabe, y lo pesado sigue con su Top Set', c30.minutos <= 30 && c30.series[0] >= 2 && c30.series[1] >= 2, JSON.stringify(c30));
check('30 min lleva menos que 45', c30.series.reduce((a, b) => a + b, 0) < c45.series.reduce((a, b) => a + b, 0));
// quitar el ejercicio largo deja hueco para el corto
const hueco = sesionCorta([carta('A - Fuerza', 'Press de Banca con Barra', 3, 140), carta('C - Aislamiento', 'Elevaciones Laterales Mancuernas', 2, 60),
  carta('C - Aislamiento', 'Face Pull Polea Alta', 4, 120)], 21);
check('si sobra tiempo, devuelve el accesorio que si cabe', hueco.series[0] === 3 && hueco.series[1] + hueco.series[2] > 0 && hueco.minutos <= 21, JSON.stringify(hueco));
check('las tarjetas quedan en el orden del plan', c30.orden.join() === [...c30.orden].sort((a, b) => a - b).join() || c30.pares.length > 0);
const empezado = push();
empezado[4] = carta('C - Aislamiento', 'Extension Triceps Polea Cuerda', 3, 90, 2);
const ce = sesionCorta(empezado, 30);
check('lo que ya empezaste no se quita', ce.series[4] === 3 && ce.orden.includes(4), JSON.stringify(ce));
const todo = push().map((c) => ({ ...c, series: c.series.map((s) => ({ ...s, hecho: true })) }));
check('si ya lo hiciste todo, no quita nada (aunque no quepa)', sesionCorta(todo, 30).series.every((n, i) => n === todo[i].series.length));
const brazos = [carta('A - Fuerza', 'Remo con Barra', 3, 140), carta('C - Aislamiento', 'Curl con Barra EZ', 3, 60, 0, { superserie: true }),
  carta('C - Aislamiento', 'Extension Triceps Polea Cuerda', 3, 60, 0, { superserie: true })];
const cb = sesionCorta(brazos, 12);
check('la superserie del plan se queda o se va completa', (cb.series[1] === 0) === (cb.series[2] === 0), JSON.stringify(cb));
for (const d of semana) {
  const cs = d.filas.filter((f) => !/descanso|deporte/i.test(f.bloque ?? '')).map((f) => carta(f.bloque ?? '', f.ejercicio, Number(f.series_objetivo) || 3, 120));
  if (cs.length < 4) continue;
  const r = sesionCorta(cs, 45);
  const pesados = cs.map((c, i) => (/^A - /.test(c.bloque ?? '') ? i : -1)).filter((i) => i >= 0);
  check(`${d.nombre}: 45 min sin perder ningun ejercicio pesado`, pesados.every((i) => r.series[i] > 0), JSON.stringify(r));
}

// ── Dia suave ────────────────────────────────────────────────────────────────
console.log('\n== Dia suave ==');
check('barra 100 kg -> 95', pesoSuave({ peso: 100, paso: 2.5, barra: 20, asistida: false }) === 95);
check('nunca baja de la barra vacia', pesoSuave({ peso: 22.5, paso: 2.5, barra: 20, asistida: false }) === 20);
check('mancuernas ligeras: el salto seria enorme, el peso se queda', pesoSuave({ peso: 10, paso: 2, barra: null, asistida: false }) === 10);
check('maquina asistida: mas ayuda, no menos', pesoSuave({ peso: 30, paso: 5, barra: null, asistida: true }) === 35);
check('sin peso no inventa uno', pesoSuave({ peso: 0, paso: 2.5, barra: null, asistida: false }) === 0);
check('las tecnicas al fallo pasan a series normales', tecnicaSuave('Rest-Pause') === 'Tradicional' && tecnicaSuave('AMRAP') === 'Tradicional'
      && tecnicaSuave('Drop Set') === 'Tradicional' && tecnicaSuave('Top Set') === 'Top Set' && tecnicaSuave(null) === null);

// ── Back-off con la curva del motor ──────────────────────────────────────────
console.log('\n== Back-off ==');
for (const b of backoff) {
  const { crudo, ...o } = b;
  const c = cargaBackoffRts(o);
  const esperado = Math.min(o.pesoTop * 0.92, Math.max(o.pesoTop * 0.65, crudo));
  check(`${o.pesoTop} kg x ${o.repsTop} @${o.rpeTop} -> back-off de ${o.repsBackoff}: lo que dice el motor (${crudo.toFixed(1)})`,
        c <= esperado + 0.01 && c > esperado - o.paso - 0.01 || c === (o.barra ?? o.paso), String(c));
}
const facil = cargaBackoffRts({ pesoTop: 100, repsTop: 8, rpeTop: 7, repsBackoff: 10, paso: 2.5, barra: 20 });
const duro = cargaBackoffRts({ pesoTop: 100, repsTop: 6, rpeTop: 10, repsBackoff: 10, paso: 2.5, barra: 20 });
check('un Top Set que sobro pide mas back-off que uno al limite', facil > duro, `${facil} vs ${duro}`);
check('el back-off nunca pesa mas que el Top Set', facil < 100);
check('en dia suave pesa menos', cargaBackoffRts({ pesoTop: 100, repsTop: 8, rpeTop: 8, repsBackoff: 10, paso: 2.5, barra: 20, rpeBackoff: 7 })
      <= cargaBackoffRts({ pesoTop: 100, repsTop: 8, rpeTop: 8, repsBackoff: 10, paso: 2.5, barra: 20 }));
check('dominadas y fondos: el peso es solo el lastre', esPesoCorporal('Dominadas') && esPesoCorporal('Fondos en Paralelas')
      && !esPesoCorporal('Press de Banca con Barra'));

// ── Tramos extra ─────────────────────────────────────────────────────────────
console.log('\n== Tramos extra ==');
check('solo Rest-Pause y Drop Set', admiteTramos('Rest-Pause') && admiteTramos('Drop Set') && !admiteTramos('AMRAP') && !admiteTramos(null));
check('se anotan aparte de las reps', textoTramos(12, [5, 3]) === 'Tramos: 12+5+3');
check('sin tramos no hay nota', textoTramos(12, []) === null && textoTramos(12, [0]) === null);

// ── Dias movidos ─────────────────────────────────────────────────────────────
console.log('\n== Dias movidos ==');
check('horario valido', horarioValido([2, 1, 3, 4, 5, 6, 7])?.[0] === 2 && horarioValido(['2', '1', '3', '4', '5', '6', '7'])?.[0] === 2);
check('original, incompleto o repetido = sin cambios', horarioValido([1, 2, 3, 4, 5, 6, 7]) === null && horarioValido([1, 2, 3]) === null
      && horarioValido([1, 1, 3, 4, 5, 6, 7]) === null && horarioValido(null) === null);
check('el lunes de un domingo es el de 6 dias antes', lunesDe(new Date(2026, 11, 20, 23, 30)).getDate() === 14);
const comida = (receta: string, alternativas: string[] = []) => ({ tiempo: 'comida', receta, nombre: receta, ingredientes: [], kcal: 700, prot: 40, costo: 20,
  alternativas: alternativas.map((r) => ({ tiempo: 'comida', receta: r, nombre: r, ingredientes: [], kcal: 700, prot: 40, costo: 20 })) });
const menu = (recetas: string[][]): MenuSemana => ({
  semana_inicio: '2026-12-14', meta: { kcal: 2500, proteina_min: 135, proteina_max: 165 }, lista: [], costo_semana: 0, costo_dia: 0, kcal_prom: 0, prot_prom: 0,
  dias: recetas.map((r, i) => ({ dia: i + 1, nombre: 'd' + (i + 1), fecha: `2026-12-${14 + i}`, kcal: 2500, prot: 140, costo: 0,
    tipo: i === 3 ? 'descanso' : 'pesas', kcal_meta: i === 3 ? 2200 : 2600, comidas: [comida(r[0], r.slice(1))] }))
} as unknown as MenuSemana);
const m1 = menu([['a', 'b', 'c'], ['d'], ['e'], ['f'], ['g'], ['h'], ['i']]);
const cambio = [1, 2, 4, 3, 5, 6, 7];                       // el descanso del jueves paso al miercoles
check('mueves el descanso: ese dia baja la meta', JSON.stringify(diaReal(m1, m1.dias[2], cambio)) === JSON.stringify({ tipo: 'descanso', kcal: 2200, extra: -400 }));
check('y el dia que ahora entrenas sube', diaReal(m1, m1.dias[3], cambio).extra === 400 && diaReal(m1, m1.dias[3], cambio).tipo === 'pesas');
check('los demas dias y la semana sin mover quedan igual', diaReal(m1, m1.dias[0], cambio).extra === 0 && diaReal(m1, m1.dias[3], null).extra === 0);
check('la semana suma lo mismo', m1.dias.reduce((s, d) => s + diaReal(m1, d, cambio).kcal, 0) === m1.dias.reduce((s, d) => s + (d.kcal_meta ?? 0), 0));
const el = { '2026-12-14|comida': 2, '2026-11-30|comida': 1 };     // elegiste "c" el lunes; lo otro es de otra semana
check('menu rehecho: sigue tu receta aunque cambie de lugar',
      conservarEleccion(m1, menu([['a', 'c', 'z'], ['d'], ['e'], ['f'], ['g'], ['h'], ['i']]), el)['2026-12-14|comida'] === 1);
const suelta = conservarEleccion(m1, menu([['a', 'y', 'z'], ['d'], ['e'], ['f'], ['g'], ['h'], ['i']]), el);
check('si esa receta ya no esta, vuelve a la del menu (y no toca otras semanas)', !('2026-12-14|comida' in suelta) && suelta['2026-11-30|comida'] === 1);

console.log(`\nRESULTADO: ${fallas.length ? fallas.length + ' pruebas FALLARON: ' + fallas.join('; ') : 'todas las pruebas pasaron.'}`);
if (fallas.length) process.exit(1);
