import type { MenuDia, MenuSemana } from './rutina-api.service';

// ── Los dias que moviste en "Mi semana" ──────────────────────────────────────
// Un horario es [s1..s7]: la sesion del plan (1 = la del lunes) que toca cada dia.
// Lo guarda GymTracker en MySQL; el motor lo copia a Nutri cada hora y el
// recordatorio lo lee para avisarte el dia en que de verdad entrenas.

const ORIGINAL = [1, 2, 3, 4, 5, 6, 7];

/** El horario si es una permutacion valida de 1..7; null si no (o si es el original). */
export function horarioValido(orden: unknown): number[] | null {
  if (!Array.isArray(orden) || orden.length !== 7) return null;
  const o = orden.map(Number);
  if ([...o].sort((a, b) => a - b).join() !== ORIGINAL.join()) return null;
  return o.join() === ORIGINAL.join() ? null : o;
}

/** Lunes de la semana de `d`, a mediodia (sin sorpresas por el horario de verano). */
export function lunesDe(d: Date): Date {
  const l = new Date(d);
  l.setHours(12, 0, 0, 0);
  l.setDate(l.getDate() - ((l.getDay() + 6) % 7));
  return l;
}

export interface DiaReal {
  /** pesas / deporte / cardio / descanso: lo que de verdad toca ese dia. */
  tipo: string | undefined;
  kcal: number;
  /** kcal de mas (o de menos) contra lo que trae el menu de ese dia. */
  extra: number;
}

/** Que toca un dia del menu despues de mover la semana: se come segun la sesion que
 *  haces, no segun la que estaba escrita. La comida del menu no cambia (quiza ya esta
 *  cocinada): lo que cambia es la meta, y la diferencia va en carbohidratos. */
export function diaReal(menu: MenuSemana, d: MenuDia, horario: number[] | null): DiaReal {
  const propia = d.kcal_meta ?? d.kcal;
  const sesion = horario?.[d.dia - 1];
  const origen = sesion ? menu.dias.find((x) => x.dia === sesion) : undefined;
  if (!origen || origen === d) return { tipo: d.tipo, kcal: propia, extra: 0 };
  const kcal = origen.kcal_meta ?? propia;
  return { tipo: origen.tipo ?? d.tipo, kcal, extra: kcal - propia };
}
