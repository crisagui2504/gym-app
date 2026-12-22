// Cronometro de cardio: arma las fases (calienta, rapido/suave, afloja) desde la nota
// del motor y dice en cual vas segun el reloj. Sin DOM ni Angular: se prueba en
// tests/intervalos.test.ts. El formato de la nota lo escribe python-engine/cardio.py
// ("Rondas 5 x 60/120 s ... Calienta 5 min y afloja 3 min").

export type TipoFase = 'calienta' | 'rapido' | 'suave' | 'afloja' | 'continuo';

export interface Fase {
  tipo: TipoFase;
  nombre: string;
  seg: number;
  ronda: number;   // 0 fuera de las rondas
}

export interface PlanCardio {
  fases: Fase[];
  rondas: number;
  total: number;   // segundos
}

export interface Posicion {
  i: number;            // indice de la fase
  fase: Fase;
  resta: number;        // segundos que faltan de la fase
  siguiente: Fase | null;
  restaTotal: number;
  terminado: boolean;
}

const NOMBRE: Record<TipoFase, string> = {
  calienta: 'Calienta', rapido: 'Rápido', suave: 'Suave', afloja: 'Afloja', continuo: 'Zona 2'
};

/** El plan de un ejercicio de cardio. Sin nota con rondas (un plan viejo) se arma con los minutos. */
export function planCardio(ejercicio: string, notas: string, minutos: number): PlanCardio {
  const cuerda = /cuerda/i.test(ejercicio);
  const sprint = /sprint/i.test(ejercicio);
  const f = (tipo: TipoFase, seg: number, ronda = 0, nombre = NOMBRE[tipo]): Fase => ({ tipo, nombre, seg, ronda });
  const r = /rondas\s+(\d+)\s*x\s*(\d+)\s*\/\s*(\d+)\s*s/i.exec(notas);
  let rondas = r ? +r[1] : 0;
  const rapido = r ? +r[2] : sprint ? 6 : cuerda ? 45 : 60;
  const suave = r ? +r[3] : sprint ? 180 : cuerda ? 30 : 90;
  let calienta = +(/calienta\s+(\d+)\s*min/i.exec(notas)?.[1] ?? 0) * 60;
  let afloja = +(/afloja\s+(\d+)\s*min/i.exec(notas)?.[1] ?? 0) * 60;
  if (!r) {
    if (!cuerda && !sprint && !/interval|hiit/i.test(ejercicio)) {
      const seg = Math.max(1, minutos) * 60;
      return { fases: [f('continuo', seg)], rondas: 0, total: seg };
    }
    calienta = sprint ? 480 : cuerda ? 0 : 300;
    afloja = cuerda || sprint ? 0 : 180;
    rondas = Math.max(1, Math.round((minutos * 60 - calienta - afloja) / (rapido + suave)));
  }
  const fases: Fase[] = [];
  if (calienta) fases.push(f('calienta', calienta));
  for (let i = 1; i <= rondas; i++) {
    fases.push(f('rapido', rapido, i, sprint ? 'Sprint' : cuerda ? 'Salta' : NOMBRE.rapido));
    // el ultimo descanso sobra si despues ya no viene otra ronda ni aflojar
    if (i < rondas || afloja) fases.push(f('suave', suave, i, sprint ? 'Camina' : cuerda ? 'Descansa' : NOMBRE.suave));
  }
  if (afloja) fases.push(f('afloja', afloja));
  return { fases, rondas, total: fases.reduce((a, x) => a + x.seg, 0) };
}

/** En que fase vas a los `t` segundos de haber empezado (sin contar pausas). */
export function posicion(p: PlanCardio, t: number): Posicion {
  const seg = Math.max(0, t);
  let antes = 0;
  for (let i = 0; i < p.fases.length; i++) {
    const fin = antes + p.fases[i].seg;
    if (seg < fin)
      return { i, fase: p.fases[i], resta: Math.ceil(fin - seg), siguiente: p.fases[i + 1] ?? null, restaTotal: Math.ceil(p.total - seg), terminado: false };
    antes = fin;
  }
  const u = p.fases.length - 1;
  return { i: u, fase: p.fases[u], resta: 0, siguiente: null, restaTotal: 0, terminado: true };
}

/** Segundo en que empieza la fase `i` (para saltar de fase). */
export function inicioFase(p: PlanCardio, i: number): number {
  return p.fases.slice(0, Math.max(0, i)).reduce((a, x) => a + x.seg, 0);
}

export function mmss(seg: number): string {
  const s = Math.max(0, Math.round(seg));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

/** Minutos que se anotan: lo que de verdad corrio el cronometro (minimo 1). */
export function minutosHechos(seg: number): number {
  return Math.max(1, Math.round(seg / 60));
}
