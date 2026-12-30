/** Las tres partes de una repeticion. El aire se suelta al hacer fuerza: aguantarlo sube la presion. */
export const FASES = [
  { id: 'fuerza', texto: 'Haz fuerza', aire: 'Suelta el aire', seg: 2 },
  { id: 'pausa', texto: 'Pausa', aire: 'Sigue respirando', seg: 1 },
  { id: 'regresa', texto: 'Regresa lento', aire: 'Toma aire', seg: 3 }
] as const;
const PREPARA = 4;
const REP = FASES.reduce((s, f) => s + f.seg, 0);

/** En que va la guia a los `t` segundos: cuenta regresiva, o la fase, cuanto le queda y las repeticiones hechas. */
export function momento(t: number): { prepara: number } | { fase: number; queda: number; reps: number } {
  if (t < PREPARA) return { prepara: Math.ceil(PREPARA - t) };
  const x = t - PREPARA;
  let r = x % REP;
  let fase = 0;
  while (r >= FASES[fase].seg) r -= FASES[fase++].seg;
  return { fase, queda: Math.ceil(FASES[fase].seg - r), reps: Math.floor(x / REP) };
}
