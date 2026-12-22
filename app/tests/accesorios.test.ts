// Pruebas de los accesorios que cambian de sesion al mover un dia (app/src/app/accesorios.ts).
//   cd app && npx esbuild tests/accesorios.test.ts --bundle --platform=node --outfile=tests/.acc.js && node tests/.acc.js
// semana-movida.json: "gym" = PPL con el fin de semana ya en casa (ligas); "casa" = la semana
// de ligas con sprints. Solo ejercicios y series: sin pesos ni registros de nadie.
import semanas from './semana-movida.json';
import { FilaPlan, acomodarAccesorios, cambiosContra, estorbaLugar, planOriginal, textoAjustes } from '../src/app/accesorios';
import { delMotor } from '../src/app/entreno-data';
import { acomodar, avisosDelDia, cargaDeSesion, choquesDelDia, sinRecuperar } from '../src/app/semana-plan';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}
const gym = semanas.gym as FilaPlan[][];
const casa = semanas.casa as FilaPlan[][];
const DIAS = [1, 2, 3, 4, 5, 6, 7];
const cargasDe = (s: FilaPlan[][]) => s.map((f) => cargaDeSesion(f));
const choques = (s: FilaPlan[][], orden: number[]) => DIAS.reduce((n, cal) => n + choquesDelDia(orden, cargasDe(s), cal).length, 0);
const sesionDe = (s: FilaPlan[][], ej: string) => s.findIndex((f) => f.some((x) => x.ejercicio === ej)) + 1;
const total = (s: FilaPlan[][]) => s.flat().reduce((n, f) => n + Number(f.series_objetivo), 0);
const foto = (s: FilaPlan[][]) => JSON.stringify(s.map((f) => f.map((x) => [x.id, x.orden, x.series_objetivo, x.notas, x.nombre_dia])));

console.log('== Tu caso: descanso al lunes (22 dic) ==');
const orden = [4, 1, 3, 2, 5, 7, 6];        // descanso, Push A, Pull A, Legs A, Push B, cardio, pierna en casa
const r = acomodarAccesorios(gym, orden, new Set([4]));
console.log('   ', textoAjustes(r.ajustes, orden));
check('antes chocaban cuatro dias y ahora como mucho uno', choques(gym, orden) === 4 && choques(r.sesiones, orden) <= 1,
      `${choques(gym, orden)} -> ${choques(r.sesiones, orden)}`);
check('ningun aviso en rojo', DIAS.every((cal) => !avisosDelDia(orden, cargasDe(r.sesiones), cal).aviso));
check('el crunch del viernes ya no va pegado al core del sabado', sesionDe(r.sesiones, 'Crunch en Polea Alta') !== 5);
check('no se pierde ni una serie', total(r.sesiones) === total(gym), `${total(gym)} -> ${total(r.sesiones)}`);
check('una polea no se va a un dia de casa', r.sesiones[5].every((f) => delMotor(f.ejercicio)?.casa) && r.sesiones[6].every((f) => delMotor(f.ejercicio)?.casa));
const movida = r.sesiones.flat().find((f) => f.ejercicio === 'Crunch en Polea Alta')!;
check('la nota dice de donde viene y conserva la del motor', /^Ajuste por mover la semana: pasa del viernes al \S+ para descansar core\. /.test(movida.notas ?? '')
      && (movida.notas ?? '').length <= 255, movida.notas ?? '');
check('el dia que la recibe le pone su nombre', r.sesiones.every((f) => new Set(f.map((x) => x.nombre_dia)).size === 1));
check('el orden de cada sesion queda corrido', r.sesiones.every((f, i) => f === gym[i] || f.every((x, j) => x.orden === j + 1)));

console.log('\n== Rojo solo para musculos grandes ==');
const av = (s: FilaPlan[][], o: number[], cal: number) => avisosDelDia(o, cargasDe(s), cal);
check('hombros dos dias seguidos: en gris', av(gym, orden, 3).aviso === '' && /^Repite hombros/.test(av(gym, orden, 3).nota), JSON.stringify(av(gym, orden, 3)));
check('dos torsos seguidos: en rojo y solo nombra los grandes', av(casa, [1, 3, 2, 4, 5, 6, 7], 2).aviso === 'Dorsales y Pecho sin 48 h de descanso',
      JSON.stringify(av(casa, [1, 3, 2, 4, 5, 6, 7], 2)));
check('pierna y al dia siguiente sprints: en rojo', /sin 48 h/.test(av(casa, [1, 5, 2, 4, 3, 6, 7], 3).aviso));
check('la semana de casa del motor no tiene ningun aviso', DIAS.every((cal) => !av(casa, DIAS, cal).aviso && !av(casa, DIAS, cal).nota));

console.log('\n== Volver y mover otra vez ==');
const c1 = cambiosContra(r.sesiones, gym, []);
check('manda solo filas que cambian, con su original', c1.cambios.length > 0 && c1.cambios.length === c1.originales.length
      && c1.originales.every((o, i) => o.id === c1.cambios[i].id));
check('desde el plan ajustado se recupera el del motor', foto(planOriginal(r.sesiones, c1.originales, new Set())) === foto(gym));
const otra = acomodarAccesorios(planOriginal(r.sesiones, c1.originales, new Set([4])), orden, new Set([4]));
check('acomodar dos veces da lo mismo', foto(otra.sesiones) === foto(r.sesiones));
const back = planOriginal(r.sesiones, c1.originales, new Set());
check('restaurar no deja cambios', cambiosContra(back, back, c1.originales).cambios.length === 0);
// miercoles (sesion 3) ya entrenado con lo que le toco: restaurar no se lo quita
const hecha = new Set([4, 1, 3]);
const trasMie = planOriginal(r.sesiones, c1.originales, hecha);
check('una sesion ya entrenada se queda como la hiciste', foto([trasMie[2]]) === foto([r.sesiones[2]]));
const c2 = cambiosContra(trasMie, trasMie, c1.originales);
check('y sus cambios se siguen mandando (si no, el servidor los desharia)',
      trasMie[2].filter((f) => /^Ajuste/.test(f.notas ?? '')).every((f) => c2.cambios.some((c) => c.id === f.id && c.dia === 3)));

console.log('\n== Semana partida: gym hasta el viernes, casa desde el sabado ==');
const estorba = estorbaLugar(gym);
check('Pull A no puede ir en sabado ni domingo; si en jueves', estorba(3, 6) && estorba(3, 7) && !estorba(3, 4));
check('la pierna con ligas puede ir cualquier dia', DIAS.every((cal) => !estorba(6, cal)));
check('una semana toda del mismo sitio nunca estorba', DIAS.every((s) => DIAS.every((cal) => !estorbaLugar(casa)(s, cal) && !estorbaLugar(gym.slice(0, 5))(s, cal))));
const jueSab = [1, 2, 3, 6, 5, 4, 7];        // martes: cambias el descanso del jueves por la pierna del sabado
const fijosJS = new Set([1, 2, 4, 6]);
const sinRegla = acomodar(jueSab, cargasDe(gym), fijosJS, cargasDe(gym)[0]).orden;
const conRegla = acomodar(jueSab, cargasDe(gym), fijosJS, cargasDe(gym)[0], estorba).orden;
check('antes mandaba Pull A al domingo, sin gym; ahora no', estorba(sinRegla[6], 7) && conRegla.every((s, i) => fijosJS.has(i + 1) || !estorba(s, i + 1)),
      `${sinRegla} / ${conRegla}`);

console.log('\n== Todas las formas de mover un dia ==');
let casos = 0;
const malos: Record<string, string> = {};
for (const [nombre, sem] of [['gym', gym], ['casa', casa]] as Array<[string, FilaPlan[][]]>) {
  const cargas = cargasDe(sem);
  for (let hoy = 1; hoy <= 6; hoy++) {
    for (let a = hoy; a <= 7; a++) {
      for (let b = a + 1; b <= 7; b++) {
        const o = DIAS.slice();
        [o[a - 1], o[b - 1]] = [o[b - 1], o[a - 1]];
        const fin = acomodar(o, cargas, new Set(DIAS.filter((cal) => cal <= hoy || cal === a || cal === b)), cargas[0], estorbaLugar(sem)).orden;
        const fijas = new Set(fin.slice(0, hoy - 1));
        const x = acomodarAccesorios(sem, fin, fijas);
        const quien = `${nombre} hoy=${hoy} ${a}<->${b}`;
        const mal = (que: string, ok: boolean) => { if (!ok) malos[que] ??= quien; };
        casos++;
        mal('mismas filas y series', total(x.sesiones) === total(sem) && new Set(x.sesiones.flat().map((f) => f.id)).size === sem.flat().length);
        mal('nunca queda peor', choques(x.sesiones, fin) <= choques(sem, fin));
        mal('solo se mueven aislamientos sueltos', x.sesiones.every((f, i) => f.every((y) => sem[i].some((z) => z.id === y.id) || (/^C - /.test(y.bloque ?? '') && !/super/i.test(y.tecnica ?? '')))));
        mal('las sesiones fijas no cambian', [...fijas].every((s) => x.sesiones[s - 1] === sem[s - 1]));
        mal('ningun dia crece mas de 3 series', x.sesiones.every((f, i) => total([f]) <= total([sem[i]]) + 3));
        mal('descanso y cardio no reciben nada', x.sesiones.every((f, i) => /^[ABC] - /.test(sem[i][0].bloque ?? '') || f.length <= sem[i].length));
        mal('cada quien con su equipo', x.sesiones.every((f, i) => {
          const enCasa = sem[i].every((z) => delMotor(z.ejercicio)?.casa ?? true);
          return f.every((y) => { const e = delMotor(y.ejercicio); return !e || (enCasa ? e.casa : !e.soloCasa); });
        }));
        const vuelta = cambiosContra(x.sesiones, sem, []);
        mal('siempre se puede volver', foto(planOriginal(x.sesiones, vuelta.originales, new Set())) === foto(sem));
        mal('notas dentro del limite', x.sesiones.flat().every((f) => (f.notas ?? '').length <= 255));
      }
    }
  }
}
check(`${casos} movimientos: mismas series, nunca peor, equipo correcto y reversibles`, Object.keys(malos).length === 0, JSON.stringify(malos));
check('sinRecuperar sigue dando los nombres', sinRecuperar(orden, cargasDe(gym), 3).join() === 'hombros');

console.log(`\nRESULTADO: ${fallas.length ? fallas.length + ' pruebas FALLARON: ' + fallas.join('; ') : 'todas las pruebas pasaron.'}`);
if (fallas.length) process.exit(1);
