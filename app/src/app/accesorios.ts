import { MuscleId, delMotor, musculosDe, norm } from './entreno-data';
import type { EjercicioPlan } from './rutina-api.service';
import { Carga, cargaDeSesion, choquesDelDia, costoSemana, nombresMusculos } from './semana-plan';

// ── Accesorios: que sigan al dia que moviste ─────────────────────────────────
// Mover un dia deja pegadas sesiones que el motor habia separado, y lo que choca
// casi siempre son aislamientos (laterales, face pull, crunch). Aqui cambian de
// sesion, solos o intercambiados con otro, si con eso un musculo deja de repetirse.
// Nunca se quitan series ni se tocan los basicos (bloques A y B), el cardio, las
// superseries o las sesiones fijas. Siempre se parte del plan ORIGINAL: mover dos
// veces no acumula cambios.

/** Una fila del plan como la da la API (trae ademas su dia_semana = la sesion). */
export type FilaPlan = EjercicioPlan & { dia_semana?: number };

/** Lo que se manda al servidor (`nota` null = se queda la suya). */
export interface CambioFila {
  id: number;
  dia: number;
  orden: number;
  nota: string | null;
}

export interface AjusteAccesorio {
  ejercicio: string;
  de: number;        // sesion de donde sale
  a: number;         // sesion a donde va
}

/** Pasadas ~11 series por musculo en una sesion, sumar mas no mejora de forma clara
 *  (Remmert 2026): no se amontonan accesorios en un dia que ya va lleno. */
const TOPE_SESION = 11;
/** Series de mas que admite un dia al recibir un accesorio. */
const SERIES_EXTRA = 3;
const LARGO_NOTA = 255;                    // plan_rutina.notas es VARCHAR(255)

const DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'];

interface Pieza {
  fila: FilaPlan;
  origen: number;
  sesion: number;
  series: number;
  musculos: MuscleId[];
  clave: string;
  casa: boolean;       // se puede hacer en casa
  soloCasa: boolean;   // es de ligas: no va al gym
  movible: boolean;
}

const seriesDe = (f: FilaPlan) => Number(f.series_objetivo) || 0;
const esPesas = (filas: FilaPlan[]) => filas.some((f) => /^[ABC] - /.test(f.bloque ?? ''));
const esAccesorio = (f: FilaPlan) => /^C - /.test(f.bloque ?? '') && !/super/i.test(f.tecnica ?? '');

/** Sesion de casa: todo lo que trae se puede hacer con ligas y tu cuerpo. */
function esCasa(filas: FilaPlan[]): boolean {
  const cat = filas.map((f) => delMotor(f.ejercicio)).filter((e) => !!e);
  return cat.length > 0 && cat.every((e) => e!.casa);
}

/** Semana partida (unos dias en el gym y otros ya en casa): dice si una sesion de gym cae en
 *  un dia de casa. Cada dia es de donde lo puso el motor; descanso y cardio, como el dia de
 *  pesas anterior. Si toda la semana es del mismo sitio, nunca estorba. */
export function estorbaLugar(base: FilaPlan[][]): (sesion: number, cal: number) => boolean {
  const gym = base.map((f) => esPesas(f) && !esCasa(f));
  const casa = base.map((f) => esPesas(f) && esCasa(f));
  if (!gym.includes(true) || !casa.includes(true)) return () => false;
  const primero = base.findIndex((f) => esPesas(f));
  const diaDeCasa: boolean[] = [];
  base.forEach((_, i) => diaDeCasa.push(casa[i] || (!gym[i] && (i ? diaDeCasa[i - 1] : casa[primero]))));
  return (sesion, cal) => gym[sesion - 1] && diaDeCasa[cal - 1];
}

/** El plan sin ajustes: cada fila en la sesion donde la puso el motor. Lo que ya paso por
 *  una sesion fija (entrenada o en curso) se queda como esta. */
export function planOriginal(actual: FilaPlan[][], originales: FilaPlan[], fijas: Set<number>): FilaPlan[][] {
  const orig = new Map(originales.map((o) => [Number(o.id), o]));
  const out: FilaPlan[][] = actual.map(() => []);
  actual.forEach((filas, i) => filas.forEach((f) => {
    const o = orig.get(Number(f.id));
    const vuelve = o && !fijas.has(i + 1) && !fijas.has(Number(o.dia_semana));
    out[vuelve ? Number(o.dia_semana) - 1 : i].push(vuelve ? { ...o } : f);
  }));
  return out.map((filas) => filas.sort((a, b) => a.orden - b.orden || Number(a.id) - Number(b.id)));
}

/** Que hay que cambiar en el servidor para pasar del plan del motor a `final`, y las filas
 *  originales de lo que cambia (para poder volver). */
export function cambiosContra(final: FilaPlan[][], base: FilaPlan[][], originales: FilaPlan[]):
    { cambios: CambioFila[]; originales: FilaPlan[] } {
  const ref = new Map<number, FilaPlan>();
  base.forEach((filas, i) => filas.forEach((f) => ref.set(Number(f.id), { ...f, dia_semana: i + 1 })));
  for (const o of originales) ref.set(Number(o.id), o);
  const cambios: CambioFila[] = [];
  final.forEach((filas, i) => filas.forEach((f) => {
    const r = ref.get(Number(f.id))!;
    const otraNota = (f.notas ?? '') !== (r.notas ?? '');
    if (Number(r.dia_semana) !== i + 1 || r.orden !== f.orden || otraNota) {
      cambios.push({ id: Number(f.id), dia: i + 1, orden: f.orden, nota: otraNota ? f.notas : null });
    }
  }));
  return { cambios, originales: cambios.map((c) => ref.get(c.id)!) };
}

/** Cambia accesorios de sesion para que ningun musculo se repita sin descansar. `fijas` =
 *  sesiones que no se tocan (ya entrenadas o en curso). */
export function acomodarAccesorios(base: FilaPlan[][], orden: number[], fijas: Set<number>):
    { sesiones: FilaPlan[][]; ajustes: AjusteAccesorio[] } {
  const casa = base.map(esCasa);
  const pesas = base.map(esPesas);
  const seriesBase = base.map((filas) => filas.reduce((s, f) => s + seriesDe(f), 0));
  const piezas: Pieza[] = base.flatMap((filas, i) => filas.map((fila) => {
    const e = delMotor(fila.ejercicio);
    return {
      fila, origen: i + 1, sesion: i + 1, series: seriesDe(fila), musculos: musculosDe(fila.ejercicio), clave: norm(fila.ejercicio),
      casa: !!e?.casa, soloCasa: !!e?.soloCasa, movible: esAccesorio(fila) && !fijas.has(i + 1)
    };
  }));
  // lo que no se mueve (basicos, cardio, sprints, deporte) carga siempre lo mismo
  const quietas = base.map((filas, i) => cargaDeSesion(
    piezas.filter((p) => p.origen === i + 1 && !p.movible).map((p) => p.fila),
    filas.length > 0 && filas.every((f) => /deporte/i.test(f.bloque ?? ''))));

  const cargasDe = (ps: Pieza[]): Carga[] => {
    const out: Carga[] = quietas.map((c) => ({ ...c }));
    for (const p of ps) {
      if (!p.movible) continue;
      const c = out[p.sesion - 1];
      p.musculos.forEach((m, k) => (c[m] = (c[m] ?? 0) + p.series * (k === 0 ? 1 : 0.5)));
    }
    return out;
  };
  const cargas0 = cargasDe(piezas);

  /** Cuantos musculos se repiten sin descansar y, a igual numero, que tan buena queda la semana. */
  const evaluar = (ps: Pieza[]): { choques: number; costo: number } => {
    const cargas = cargasDe(ps);
    const choques = orden.reduce((n, _, i) => n + choquesDelDia(orden, cargas, i + 1).length, 0);
    let costo = 0.1 * costoSemana(orden.map((n) => cargas[n - 1]));
    cargas.forEach((c, i) => {
      for (const [m, v] of Object.entries(c) as [MuscleId, number][]) {
        costo += 2 * Math.max(0, v - Math.max(TOPE_SESION, cargas0[i][m] ?? 0));
      }
    });
    // cuantos menos cambios y mas cerca de su dia, mejor
    for (const p of ps) {
      if (p.sesion !== p.origen) costo += 0.5 + 0.1 * Math.abs(orden.indexOf(p.sesion) - orden.indexOf(p.origen));
    }
    return { choques, costo };
  };

  const cabeEn = (p: Pieza, destino: number, ps: Pieza[], sale?: Pieza): boolean => {
    if (destino === p.sesion || fijas.has(destino) || !pesas[destino - 1]) return false;
    if (casa[destino - 1] ? !p.casa : p.soloCasa) return false;          // el equipo de ese dia
    const alli = ps.filter((x) => x.sesion === destino && x !== sale);
    if (alli.some((x) => x.clave === p.clave)) return false;
    return alli.reduce((s, x) => s + x.series, 0) + p.series <= seriesBase[destino - 1] + SERIES_EXTRA;
  };

  let estado = piezas;
  let actual = evaluar(estado);
  while (actual.choques > 0) {
    // cada vuelta quita al menos un choque: siempre termina
    let mejor: { ps: Pieza[]; choques: number; costo: number } | null = null;
    const probar = (ps: Pieza[]) => {
      const r = evaluar(ps);
      if (r.choques < actual.choques && r.costo < actual.costo + 1
          && (!mejor || r.choques < mejor.choques || (r.choques === mejor.choques && r.costo < mejor.costo - 1e-9))) {
        mejor = { ps, ...r };
      }
    };
    const vivos = estado.filter((p) => p.movible);
    for (const p of vivos) {
      for (let d = 1; d <= base.length; d++) {
        if (cabeEn(p, d, estado)) probar(estado.map((x) => (x === p ? { ...x, sesion: d } : x)));
      }
      for (const q of vivos) {
        if (q.sesion <= p.sesion || !cabeEn(p, q.sesion, estado, q) || !cabeEn(q, p.sesion, estado, p)) continue;
        probar(estado.map((x) => (x === p ? { ...x, sesion: q.sesion } : x === q ? { ...x, sesion: p.sesion } : x)));
      }
    }
    if (!mejor) break;
    ({ ps: estado, ...actual } = mejor as { ps: Pieza[]; choques: number; costo: number });
  }

  // ── de vuelta a filas del plan, con su orden y su nota ──
  const movidas = estado.filter((p) => p.sesion !== p.origen);
  const sesiones = base.map((filas, i) => {
    const n = i + 1;
    if (!movidas.some((p) => p.sesion === n || p.origen === n)) return filas;
    const propias = estado.filter((p) => p.sesion === n && p.origen === n);
    // las que llegan van tras el ultimo accesorio (antes del cardio del final, si hay)
    const corte = propias.reduce((k, p, j) => (/^[ABC] - /.test(p.fila.bloque ?? '') ? j + 1 : k), 0);
    const lista = [...propias.slice(0, corte), ...movidas.filter((p) => p.sesion === n), ...propias.slice(corte)];
    return lista.map((p, j) => ({
      ...p.fila, dia_semana: n, nombre_dia: filas[0]?.nombre_dia ?? '', orden: j + 1,
      notas: p.origen !== n ? notaDe(p, orden) : p.fila.notas
    }));
  });
  return { sesiones, ajustes: movidas.map((p) => ({ ejercicio: p.fila.ejercicio, de: p.origen, a: p.sesion })) };
}

function notaDe(p: Pieza, orden: number[]): string {
  const dia = (s: number) => DIAS[orden.indexOf(s)];
  const musculo = nombresMusculos(p.musculos.slice(0, 1)).toLowerCase();
  let nota = `Ajuste por mover la semana: pasa del ${dia(p.origen)} al ${dia(p.sesion)} para descansar ${musculo}.`;
  for (const frase of (p.fila.notas ?? '').replace(/\.\s+/g, '.\n').split('\n')) {      // "21.25 kg" no corta
    if (!frase || (nota + ' ' + frase).length > LARGO_NOTA) break;
    nota += ' ' + frase;
  }
  return nota;
}

/** Lo que se cuenta al mover un dia ('' si no hizo falta tocar accesorios). */
export function textoAjustes(ajustes: AjusteAccesorio[], orden: number[]): string {
  if (!ajustes.length) return '';
  return 'También pasé accesorios: ' + ajustes.map((a) => `${a.ejercicio} → ${DIAS[orden.indexOf(a.a)]}`).join(', ') + '.';
}
