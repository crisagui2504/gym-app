// Pruebas del perfil con cuidados y de la entrada con clave (entreno-data.ts, acceso.ts).
//   cd app && npx esbuild tests/cuidados.test.ts --bundle --platform=node --outfile=tests/.cui.js && node tests/.cui.js
import { alternativasDe, calentamientoDe, delMotor, esSuave, explicacionTecnica, rpeMaxDe, rpeObjetivoDe } from '../src/app/entreno-data';
import { claveApi, limpiarClave, pideClave } from '../src/app/acceso';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}
const SUAVE = 'Tradicional Suave';

console.log('== Series suaves ==');
check('piden dejar 4 repeticiones y nunca llegan al fallo', rpeObjetivoDe(SUAVE, true) === 'RPE 5-6 · te deben sobrar 4' && rpeMaxDe(rpeObjetivoDe(SUAVE, false)) === 6);
check('la explicacion habla de respirar', /aire/.test(explicacionTecnica(SUAVE)?.texto ?? '') && explicacionTecnica(SUAVE)?.titulo === 'Serie suave');
check('las series de siempre no cambian', rpeObjetivoDe('Tradicional', false) === 'RPE 7-8 · deja 2-3 reps' && rpeObjetivoDe('Top Set', false) === 'RPE 8-9'
      && rpeObjetivoDe('Tradicional + AMRAP', true) === 'al fallo (RPE 10)' && explicacionTecnica('Tradicional')?.titulo === 'Tradicional' && !esSuave('Tradicional') && !esSuave(null));

console.log('\n== "Maquina ocupada" ==');
const prensa = alternativasDe('Prensa de Piernas 45 grados', false, true).map((a) => a.nombre);
const pecho = alternativasDe('Press Pecho en Maquina', false, true).map((a) => a.nombre);
check('en un plan suave solo ofrece maquinas y poleas', [...prensa, ...pecho].length > 2
      && [...prensa, ...pecho].every((n) => ['maquina', 'polea'].includes(delMotor(n)?.equipo ?? '')), [...prensa, ...pecho].join(', '));
check('nada que cargue la espalda', !prensa.includes('Hack Squat (Maquina)') && !alternativasDe('Pallof Press en Polea', false, true).some((a) => a.nombre === 'Crunch en Polea Alta'));
check('en un plan de siempre salen todas', alternativasDe('Prensa de Piernas 45 grados').some((a) => a.nombre === 'Sentadilla Libre con Barra'));

console.log('\n== Calentamiento ==');
const cal = calentamientoDe('Cuerpo Completo A (Suave)');
check('empieza por saber si hoy toca y dice cuando parar', /180\/110/.test(cal.movilidad[0].detalle) && /pecho/.test(cal.activacion.map((x) => x.detalle).join(' ')));
check('sin barra, planchas ni saltos', !/barra|plancha|salt/i.test(JSON.stringify(cal)) && calentamientoDe('Cardio Suave') === cal);
check('los demas dias, igual que antes', calentamientoDe('Torso A - Fuerza') !== cal && calentamientoDe('Full Body A') !== cal && calentamientoDe('Cardio LISS + Core') !== cal);

console.log('\n== Entrar con clave ==');
check('perdona espacios, mayusculas, acentos y guiones del teclado', ['Mango-Tren-Lago-83', 'mángo-trén-lago-83', ' mango - tren - lago - 83 ', 'mango tren lago 83', 'mango–tren—lago-83'].every((x) => limpiarClave(x) === 'mango-tren-lago-83'));
check('la app de siempre trae su clave y no la pide', !!claveApi() && !pideClave());

console.log(fallas.length ? `\nRESULTADO: ${fallas.length} pruebas FALLARON: ${fallas.join('; ')}` : '\nRESULTADO: todas las pruebas pasaron.');
process.exit(fallas.length ? 1 : 0);
