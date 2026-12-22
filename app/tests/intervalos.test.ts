// Pruebas del cronometro de cardio (app/src/app/intervalos.ts) y de los nombres y colores de las ligas.
// El formato "Rondas N x a/b s" lo escribe python-engine/cardio.py; test_motor (seccion 71) prueba el otro lado.
//   cd app && npx esbuild tests/intervalos.test.ts --bundle --platform=node --outfile=tests/.int.js && node tests/.int.js
import { COLORES_LIGA, calentamientoDe, medidaDe, musculosDe, partesNombre, textoSobre } from '../src/app/entreno-data';
import { CATALOGO_MOTOR } from '../src/app/catalogo.generado';
import { inicioFase, minutosHechos, mmss, planCardio, posicion } from '../src/app/intervalos';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}

const NOTA = 'Rondas 5 x 60/120 s: rapido a RPE 8, suave caminando o trotando. Calienta 5 min y afloja 3 min. Usa el cronometro de la app.';
const h = planCardio('Carrera por Intervalos (HIIT / Tempo)', NOTA, 23);
check('intervalos: calienta + 5 x (rapido, suave) + afloja', h.fases.length === 12 && h.rondas === 5 && h.total === 300 + 5 * 180 + 180, `${h.fases.length} ${h.total}`);
check('...y suma los minutos que pide el motor (23)', minutosHechos(h.total) === 23);
const p0 = posicion(h, 0);
check('empieza calentando y avisa que sigue rapido', p0.fase.tipo === 'calienta' && p0.resta === 300 && p0.siguiente?.tipo === 'rapido');
check('justo en el cambio ya es la fase nueva', posicion(h, 300).fase.tipo === 'rapido' && posicion(h, 300).fase.ronda === 1 && posicion(h, 299.9).fase.tipo === 'calienta');
check('a los 7 min vas en suave de la ronda 1', posicion(h, 420).fase.tipo === 'suave' && posicion(h, 420).fase.ronda === 1);
check('si el telefono se durmio 10 min, cae en la fase correcta', posicion(h, 300 + 180 * 3 + 30).fase.ronda === 4);
check('al pasarse del total, termina', posicion(h, h.total).terminado && posicion(h, 99999).restaTotal === 0);
check('saltar de fase: inicio de cada una', inicioFase(h, 1) === 300 && inicioFase(h, 2) === 360 && inicioFase(h, 0) === 0);

const c = planCardio('Cuerda para Saltar / HIIT en Casa', 'Rondas 4 x 45/30 s: salta y descansa.', 5);
check('cuerda: salta/descansa, sin el ultimo descanso', c.fases.length === 7 && c.fases[0].nombre === 'Salta' && c.fases[1].nombre === 'Descansa' && c.fases[6].tipo === 'rapido');
const z = planCardio('Carrera Continua (Zona 2)', 'Continuo a ritmo de platica.', 20);
check('Zona 2: una sola parte de 20 min', z.fases.length === 1 && z.total === 1200 && z.rondas === 0);
const v = planCardio('Carrera por Intervalos (HIIT / Tempo)', '5 min trote suave + 6-8x (1 min rapido RPE 8-9 / 90 s trote suave)', 25);
check('un plan viejo sin el formato nuevo tambien arma sus rondas', v.rondas === 7 && v.fases[0].tipo === 'calienta', `${v.rondas}`);
const s = planCardio('Sprints (Velocidad Maxima)', 'Rondas 4 x 8/120 s progresivos: acelera suave hasta un 75 % y suelta. Calienta 8 min: trote, movilidad y skipping.', 17);
check('sprints: calienta 8 min, 4 sprints de 8 s y caminar 2 min entre ellos', s.fases.length === 8 && s.fases[0].seg === 480 && s.fases[1].nombre === 'Sprint' && s.fases[1].seg === 8 && s.fases[2].nombre === 'Camina' && s.fases[2].seg === 120 && s.fases[7].nombre === 'Sprint');
const tras = planCardio('Carrera por Intervalos (HIIT / Tempo)', 'Rondas 4 x 60/120 s: rapido a RPE 8. Ya vienes caliente de los sprints. Afloja 3 min. Usa el cronometro de la app.', 15);
check('intervalos tras los sprints: sin calentar otra vez', tras.fases[0].tipo === 'rapido' && minutosHechos(tras.total) === 15 && tras.fases.at(-1)!.tipo === 'afloja');
const med = medidaDe('Sprints (Velocidad Maxima)', 'Cardio');
check('sprints: su propia nota y sin peso ni RPE', med.cardio && !med.peso && /velocidad/i.test(med.nota) && !musculosDe('Sprints (Velocidad Maxima)').length);
check('mm:ss', mmss(65) === '1:05' && mmss(0) === '0:00' && mmss(600) === '10:00');
check('nunca anota 0 minutos', minutosHechos(10) === 1 && minutosHechos(95) === 2);

// ── Calentamiento ────────────────────────────────────────────────────────────
const textoCal = (d: string, casa: boolean) => JSON.stringify(calentamientoDe(d, casa));
check('en casa el calentamiento no pide barra, polea ni eliptica',
      ['Torso A - Fuerza', 'Torso Bombeo', 'Pierna A - Fuerza', 'Pierna con Ligas (Inicio)', 'Cardio Zona 2 + Core', 'Velocidad + Intervalos + Core']
        .every((d) => !/barra|jalon|polea|eliptica|cinta/i.test(textoCal(d, true))));
check('...y en el gym sigue igual', /barra vacia/.test(textoCal('Push A', false)) && /Eliptica/.test(textoCal('Cardio LISS + Core', false)));
check('el dia de velocidad calienta para correr rapido', /Skipping/.test(textoCal('Velocidad + Intervalos + Core', true)));

// ── Nombres y colores ────────────────────────────────────────────────────────
check('el anclaje sale del titulo', JSON.stringify(partesNombre('Press de Pecho con Liga (Anclaje Medio)')) === JSON.stringify({ titulo: 'Press de Pecho con Liga', soporte: 'Anclaje Medio' }));
check('los demas parentesis se quedan', partesNombre('Pec Deck (Aperturas Maquina)').soporte === null && partesNombre('Curl de Muneca con Liga (Flexores)').titulo.includes('Flexores'));
const cortos = CATALOGO_MOTOR.filter((e) => e.equipo === 'liga').map((e) => partesNombre(e.nombre));
const vistos = new Map<string, number>();
cortos.forEach((x) => vistos.set(x.titulo, (vistos.get(x.titulo) ?? 0) + 1));
check('ningun par de ejercicios con liga queda con el mismo titulo corto', ![...vistos.values()].some((n) => n > 1), [...vistos].filter(([, n]) => n > 1).join());
const contraste = (hex: string): number => {
  const lum = (x: string) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16) / 255).map((k) => (k <= 0.03928 ? k / 12.92 : ((k + 0.055) / 1.055) ** 2.4)).reduce((a, k, i) => a + k * [0.2126, 0.7152, 0.0722][i], 0);
  const [a, b] = [lum(hex), lum(textoSobre(hex))].sort((m, n) => n - m);
  return (a + 0.05) / (b + 0.05);
};
check('el numero se lee sobre cualquier color de tubo (contraste 4.5+)', COLORES_LIGA.every((x) => contraste(x.hex) >= 4.5), COLORES_LIGA.map((x) => `${x.id} ${contraste(x.hex).toFixed(1)}`).join(', '));
for (const [f, min] of [['#b3261e', 4.5], ['#10573c', 4.5], ['#3b2a7a', 4.5], ['#16161a', 4.5]] as const)
  check(`cronometro: blanco sobre ${f} se lee`, 1.05 / (1.05 / contraste(f)) >= min && textoSobre(f) === '#ffffff');

console.log(`\nRESULTADO: ${fallas.length ? fallas.length + ' pruebas FALLARON: ' + fallas.join('; ') : 'todas las pruebas pasaron.'}`);
if (fallas.length) process.exit(1);
