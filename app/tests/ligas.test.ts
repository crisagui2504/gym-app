// Pruebas de las ligas de resistencia y el cardio en casa en la app (entreno-data.ts).
// Los tubos deben salir IGUAL que en el motor (python-engine/planificar.py: texto_tubos).
//   cd app && npx esbuild tests/ligas.test.ts --bundle --platform=node --outfile=tests/.ligas.js && node tests/.ligas.js
import { ajusteIntraSesion, alternativasDe, combinacionesLigas, esLiga, medidaDe, musculosDe, pasoCarga, seriesAproximacion, textoTubos, tubosDe } from '../src/app/entreno-data';
import { CATALOGO_MOTOR } from '../src/app/catalogo.generado';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}

// ── Tubos ────────────────────────────────────────────────────────────────────
const c = combinacionesLigas();
check('10..150 lb en pasos de 10 = 4.5..67.5 kg', c.length === 15 && c[0] === 4.5 && c[14] === 67.5, JSON.stringify(c));
const t27 = tubosDe(27)!;
check('27 kg = 50 + 10 lb (60 lb), como en el motor', textoTubos(t27) === '50 + 10 lb (60 lb)' && t27.exacto, textoTubos(t27));
check('22.5 kg = un tubo de 50 lb (no 30 + 20)', textoTubos(tubosDe(22.5)!) === '50 lb');
check('150 lb = los cinco tubos', tubosDe(67.5)!.tubos.join(',') === '50,40,30,20,10');
const raro = tubosDe(20)!;
check('20 kg no sale exacto: avisa y propone la combinacion mas cercana', !raro.exacto && raro.kg === 18, JSON.stringify(raro));
check('sin peso no hay tubos', tubosDe(0) === null);

// ── Salto de carga ───────────────────────────────────────────────────────────
check('con liga el salto es un tubo de 10 lb (4.5 kg)', pasoCarga('Press de Pecho con Liga (Anclaje Medio)', 13.5) === 4.5);
check('...y desde un peso intermedio llega a la siguiente combinacion', pasoCarga('Remo Sentado con Liga (Anclaje Bajo)', 20) === 2.5);
check('las mancuernas siguen igual', pasoCarga('Curl con Mancuernas', 10) === 2 && pasoCarga('Press de Banca con Barra', 60) === 2.5);
check('esLiga lee el catalogo del motor', esLiga('Curl Martillo con Liga') && !esLiga('Curl Martillo con Mancuernas'));

// ── Dentro de la sesion ──────────────────────────────────────────────────────
const intra = (peso: number, reps: number, rpe: number, repsMin = 15, repsMax = 20) =>
  ajusteIntraSesion({ peso, reps, rpe, repsMin, repsMax, rpeObjetivoMax: 8, tecnica: 'Tradicional', alFallo: false, barra: null, paso: 4.5, liga: true });
const f10 = intra(4.5, 20, 6);
check('serie facil con 10 lb: mas reps, no el doble de carga', !!f10?.masReps && f10.peso === 4.5, JSON.stringify(f10));
const f40 = intra(18, 25, 6, 10, 15);
check('...pero si el siguiente tubo ya cabe, sube', !f40?.masReps && f40?.peso === 22.5, JSON.stringify(f40));
check('serie dura con 10 reps: mismo tubo (quitar uno seria bajar a la mitad)', intra(9, 10, 10) === null);
check('...con 5 reps si baja un tubo', intra(9, 5, 10)?.peso === 4.5);
const normal = ajusteIntraSesion({ peso: 40, reps: 12, rpe: 6, repsMin: 8, repsMax: 12, rpeObjetivoMax: 8, tecnica: 'Tradicional', alFallo: false, barra: null, paso: 2.5 });
check('las maquinas y mancuernas siguen igual', normal?.peso === 42.5 && !normal.masReps, JSON.stringify(normal));

// ── En casa ──────────────────────────────────────────────────────────────────
const cat = (n: string) => CATALOGO_MOTOR.find((e) => e.nombre === n)!;
const enCasa = CATALOGO_MOTOR.filter((e) => e.equipo === 'liga').flatMap((e) => alternativasDe(e.nombre, true));
check('en casa las alternativas son solo ligas y peso corporal', enCasa.length > 50 && enCasa.every((a) => ['liga', 'peso_corporal'].includes(cat(a.nombre).equipo)));
check('...sin dominadas ni paralelas', !enCasa.some((a) => /dominadas|paralelas|rueda/i.test(a.nombre)));
check('en el gym no salen ligas', !alternativasDe('Press de Banca con Barra').some((a) => cat(a.nombre).soloCasa) && alternativasDe('Press de Banca con Barra').length > 3);
const rampa = seriesAproximacion(22.5, true);
check('el calentamiento con ligas usa tubos que existen (22.5 kg -> 20, 30 y 40 lb)', rampa.map((s) => s.peso).join() === '9,13.5,18', JSON.stringify(rampa));
check('...y con barra sigue igual', seriesAproximacion(60).length === 3 && seriesAproximacion(60)[0].peso === 30);

// ── Musculos y medida ────────────────────────────────────────────────────────
const sinMusculo = CATALOGO_MOTOR.filter((e) => e.equipo === 'liga' && !musculosDe(e.nombre).length).map((e) => e.nombre);
check('todo ejercicio con liga tiene musculos (antes 7 salian vacios)', !sinMusculo.length, sinMusculo.join(', '));
check('press de pecho con liga = pecho, triceps y hombro',
      ['pecho', 'triceps', 'hombros'].every((m) => musculosDe('Press de Pecho con Liga (Anclaje Medio)').includes(m as never)));
check('spanish squat = cuadriceps', musculosDe('Spanish Squat con Liga (Anclaje Bajo)')[0] === 'cuadriceps');
check('el cardio no marca abdomen', !musculosDe('Carrera Continua (Zona 2)').length && !musculosDe('Cuerda para Saltar / HIIT en Casa').length);
const hiit = medidaDe('Carrera por Intervalos (HIIT / Tempo)', 'Cardio');
check('HIIT: minutos y su propia nota (no "Zona 2")', hiit.cardio && hiit.cuenta?.unidad === 'min' && !/zona 2/i.test(hiit.nota), hiit.nota);
const z2 = medidaDe('Carrera Continua (Zona 2)', 'Cardio');
check('la carrera continua si es Zona 2', z2.cardio && /zona 2/i.test(z2.nota));
check('el core con liga lleva peso (crunch, Pallof, lenador)',
      ['Crunch Arrodillado con Liga (Anclaje Alto)', 'Pallof Press con Liga (Anclaje Medio)', 'Lenador (Woodchopper) con Liga']
        .every((n) => medidaDe(n, 'Core').peso));
check('el core de peso corporal sigue sin peso', !medidaDe('Dead Bug Abdominal', 'Core').peso && !medidaDe('Plancha Frontal', 'Core').peso);

console.log(`\nRESULTADO: ${fallas.length ? fallas.length + ' pruebas FALLARON: ' + fallas.join('; ') : 'todas las pruebas pasaron.'}`);
if (fallas.length) process.exit(1);
