import { CATALOGO_MOTOR } from './catalogo.generado';
import { MuscleId, norm, sonAntagonistas } from './entreno-data';

// ── Ajustar la sesion de HOY sin tocar el plan ───────────────────────────────
// 1) "Hoy tengo 30 / 45 min": se protege lo pesado (Bloque A), se juntan musculos
//    contrarios en superserie y se quita el accesorio que menos aporta por minuto.
// 2) Dia suave (sin energia o mal sueno): ~5 % menos de peso y nada al fallo.
// 3) Tramos extra de Rest-Pause / Drop Set, aparte de las reps de la serie.
// Todo son cuentas puras: la pantalla (app.component.ts) decide cuando usarlas.

export interface SerieHoy {
  descanso: number;
  hecho: boolean;
}

export interface CartaHoy {
  bloque: string | null;
  musculos: MuscleId[];
  cardio: boolean;
  /** La superserie que ya trae el plan (biceps + triceps): se queda o se va completa. */
  superserie: boolean;
  /** Plan suave: nunca se junta con otro, el descanso no se recorta. */
  sinPareja?: boolean;
  series: SerieHoy[];
}

export interface SesionCorta {
  /** Indices de las tarjetas que se quedan, en el orden en que se hacen. */
  orden: number[];
  /** Parejas que se hacen en superserie (la segunda va justo despues de la primera). */
  pares: Array<[number, number]>;
  /** Cuantas series se quedan de cada tarjeta (0 = se quita). */
  series: number[];
  minutos: number;
}

// la misma cuenta que el motor (planificar._minutos_dia), con un calentamiento mas corto
const TRABAJO_SEG = 45;
const CAMBIO_MIN = 1;
const CALENTAMIENTO_CORTO_MIN = 5;
/** Descanso al terminar la ronda de una superserie de musculos contrarios. */
export const DESCANSO_PAR_SEG = 75;

const letra = (b: string | null) => (/^[ABC] - /.test(b ?? '') ? b![0] : '');

/** Recorta la sesion para que quepa en `minutos`. Lo ya hecho nunca se quita. */
export function sesionCorta(cartas: CartaHoy[], minutos: number): SesionCorta {
  const n = cartas.map((c) => c.series.length);
  const empezada = cartas.map((c) => c.series.some((s) => s.hecho));
  const hechas = cartas.map((c) => c.series.reduce((m, s, i) => (s.hecho ? i + 1 : m), 0));

  // unidades: una tarjeta, o dos que van juntas (las superseries del plan van seguidas)
  let unidades: Array<{ idx: number[]; nueva: boolean }> = [];
  cartas.forEach((c, i) => {
    const u = unidades[unidades.length - 1];
    if (c.superserie && u && !u.nueva && u.idx.length === 1 && cartas[u.idx[0]].superserie) u.idx.push(i);
    else unidades.push({ idx: [i], nueva: false });
  });
  // el cardio es lo primero que sobra cuando no hay tiempo
  unidades = unidades.filter((u) => !cartas[u.idx[0]].cardio || empezada[u.idx[0]]);

  const minutosDe = (u: { idx: number[]; nueva: boolean }): number => {
    if (u.nueva) {
      const rondas = Math.max(...u.idx.map((i) => n[i]));
      const trabajo = u.idx.reduce((s, i) => s + n[i] * TRABAJO_SEG, 0);
      return (trabajo + rondas * DESCANSO_PAR_SEG) / 60 + CAMBIO_MIN * u.idx.length;
    }
    return u.idx.reduce((s, i) =>
      s + cartas[i].series.slice(0, n[i]).reduce((a, x) => a + TRABAJO_SEG + x.descanso, 0) / 60 + CAMBIO_MIN, 0);
  };
  const total = () => CALENTAMIENTO_CORTO_MIN + unidades.reduce((s, u) => s + minutosDe(u), 0);

  // 1) superseries de musculos contrarios entre accesorios (nunca con lo pesado del Bloque A)
  const libre = (u: { idx: number[]; nueva: boolean }) =>
    !u.nueva && u.idx.length === 1 && !empezada[u.idx[0]] && letra(cartas[u.idx[0]].bloque) !== 'A' && !cartas[u.idx[0]].cardio
    && !cartas[u.idx[0]].sinPareja;
  while (total() > minutos) {
    let mejor: { a: number; b: number; ahorro: number } | null = null;
    for (let a = 0; a < unidades.length; a++) {
      for (let b = a + 1; b < unidades.length; b++) {
        if (!libre(unidades[a]) || !libre(unidades[b])) continue;
        const [i, j] = [unidades[a].idx[0], unidades[b].idx[0]];
        if (!sonAntagonistas(cartas[i].musculos, cartas[j].musculos)) continue;
        const ahorro = minutosDe(unidades[a]) + minutosDe(unidades[b]) - minutosDe({ idx: [i, j], nueva: true });
        if (ahorro > 0.5 && (!mejor || ahorro > mejor.ahorro)) mejor = { a, b, ahorro };
      }
    }
    if (!mejor) break;
    unidades[mejor.a] = { idx: [unidades[mejor.a].idx[0], unidades[mejor.b].idx[0]], nueva: true };
    unidades.splice(mejor.b, 1);
  }

  // 2) quitar lo que menos aporta por minuto: vale menos si ese musculo ya trabaja en otra parte hoy
  const valor = (u: { idx: number[]; nueva: boolean }) => {
    const v = u.idx.reduce((s, i) => {
      const m = cartas[i].musculos[0];
      let otras = 0;
      for (const w of unidades) {
        if (w === u) continue;
        for (const j of w.idx) {
          const p = cartas[j].musculos.indexOf(m);
          if (p >= 0) otras += n[j] * (p === 0 ? 1 : 0.5);
        }
      }
      return s + n[i] / (1 + otras);
    }, 0);
    return v / minutosDe(u);
  };
  const sinEmpezar = (u: { idx: number[] }) => u.idx.every((i) => !empezada[i]);
  const delBloque = (u: { idx: number[] }, b: string) => u.idx.some((i) => letra(cartas[i].bloque) === b);
  const quitadas: typeof unidades = [];          // la ultima en salir (la mas valiosa), primero
  const quitarPeor = (us: typeof unidades): boolean => {
    if (!us.length) return false;
    const peor = us.reduce((a, b) => (valor(b) < valor(a) ? b : a));
    unidades = unidades.filter((u) => u !== peor);
    quitadas.unshift(peor);
    return true;
  };
  /** Una serie menos en la tarjeta mas larga de ese bloque, sin bajar de 2 ni tocar lo hecho. */
  const menosSeries = (b: string): boolean => {
    const i = unidades.flatMap((u) => u.idx)
      .filter((k) => letra(cartas[k].bloque) === b && n[k] > 2 && n[k] > hechas[k])
      .sort((x, y) => n[y] - n[x])[0];
    if (i === undefined) return false;
    n[i]--;
    return true;
  };
  while (total() > minutos) {
    if (quitarPeor(unidades.filter((u) => sinEmpezar(u) && !delBloque(u, 'A') && !delBloque(u, 'B')))) continue;
    if (menosSeries('B')) continue;
    if (quitarPeor(unidades.filter((u) => sinEmpezar(u) && !delBloque(u, 'A')))) continue;
    if (menosSeries('A')) continue;
    break;                                  // ya solo queda lo pesado: no se quita
  }
  // quitar un ejercicio grande puede dejar hueco para uno chico: se devuelve el mejor que quepa
  for (const u of quitadas) {
    if (total() + minutosDe(u) > minutos) continue;
    unidades.push(u);
  }
  unidades.sort((a, b) => a.idx[0] - b.idx[0]);

  const orden = unidades.flatMap((u) => u.idx);
  return {
    orden,
    pares: unidades.filter((u) => u.nueva && u.idx.length === 2).map((u) => [u.idx[0], u.idx[1]] as [number, number]),
    series: cartas.map((_, i) => (orden.includes(i) ? n[i] : 0)),
    minutos: Math.round(total())
  };
}

// ── Dia suave ────────────────────────────────────────────────────────────────
/** ~5 % menos, en saltos que se puedan cargar. Si el salto mas chico ya es mucho
 *  (mancuernas ligeras), el peso se queda y solo se dejan mas reps en reserva. */
export function pesoSuave(o: { peso: number; paso: number; barra: number | null; asistida: boolean }): number {
  if (!o.peso || o.peso <= 0) return o.peso;
  if (o.asistida) return o.peso + 5;                    // el peso es la AYUDA: mas ayuda = mas facil
  const baja = Math.max(1, Math.round((o.peso * 0.05) / o.paso)) * o.paso;
  if (baja > o.peso * 0.12) return o.peso;
  return Math.round(Math.max(o.barra ?? 0, o.peso - baja) * 100) / 100;
}

/** Las tecnicas al fallo, en dia suave, son series normales. */
export function tecnicaSuave(tecnica: string | null): string | null {
  return /amrap|rest|drop/i.test(tecnica ?? '') ? 'Tradicional' : tecnica;
}

// ── Peso corporal con lastre ─────────────────────────────────────────────────
const PESO_CORPORAL = new Set(CATALOGO_MOTOR.filter((e) => e.equipo === 'peso_corporal').map((e) => norm(e.nombre)));

/** Dominadas, fondos...: el peso anotado es solo el lastre, asi que "80 % del Top Set"
 *  no aplica (el motor ya calculo el back-off con tu cuerpo incluido). */
export function esPesoCorporal(nombre: string): boolean {
  return PESO_CORPORAL.has(norm(nombre));
}

// ── Tramos extra (Rest-Pause / Drop Set) ─────────────────────────────────────
export function admiteTramos(tecnica: string | null): boolean {
  return /rest|drop/i.test(tecnica ?? '');
}

/** Lo que se guarda en la nota de esa serie: "Tramos: 12+5+3". Las reps de la serie
 *  siguen siendo las del primer tramo, para que el motor no infle tu 1RM. */
export function textoTramos(reps: number, tramos: number[]): string | null {
  const t = tramos.filter((x) => x > 0);
  return t.length ? `Tramos: ${[reps, ...t].join('+')}` : null;
}
