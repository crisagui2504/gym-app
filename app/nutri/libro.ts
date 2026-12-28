/** El recetario (public/recetario.json, lo genera python-engine/exportar_recetario.py): leerlo, buscar y ordenar. */
export interface RecetaLibro {
  id: string;
  nombre: string;
  tiempo: number;
  grupo: number;
  kcal: number;
  prot: number;
  costo: number;
  ing: Array<{ i: number; g: number }>;
  pasos: string[];
  consejo: string;
  /** Nombre e ingredientes sin acentos, para buscar. */
  busca: string;
}
export interface Libro {
  tiempos: string[];
  grupos: string[];
  ingredientes: Array<{ nombre: string; pieza: number; uno: string; varios: string }>;
  recetas: RecetaLibro[];
}
export type Orden = 'surtido' | 'barato' | 'proteina' | 'ligero';
export interface Filtro {
  texto: string;
  tiempo: number | null;
  grupo: number | null;
  /** Solo estas recetas (tus favoritas); null = todas. */
  solo: ReadonlySet<string> | null;
  orden: Orden;
  /** Para el orden surtido: cambia cada dia, no cada vez que escribes una letra. */
  semilla: number;
}

export const sinAcentos = (t: string): string => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

type Fila = [string, string, number, number, number, number, number, number[], number[], number];
interface Crudo {
  tiempos: string[];
  grupos: string[];
  ingredientes: Array<[string, number?, string?, string?]>;
  frases: string[];
  recetas: Fila[];
}

export function abrirLibro(j: Crudo): Libro {
  const ingredientes = j.ingredientes.map(([nombre, pieza, uno, varios]) =>
    ({ nombre, pieza: pieza ?? 0, uno: uno ?? '', varios: varios ?? '' }));
  return {
    tiempos: j.tiempos,
    grupos: j.grupos,
    ingredientes,
    recetas: j.recetas.map(([id, nombre, tiempo, grupo, kcal, prot, costo, ing, pasos, consejo]) => {
      const lista: Array<{ i: number; g: number }> = [];
      for (let k = 0; k < ing.length; k += 2) lista.push({ i: ing[k], g: ing[k + 1] });
      return {
        id, nombre, tiempo, grupo, kcal, prot, costo, ing: lista,
        pasos: pasos.map((p) => j.frases[p]), consejo: consejo >= 0 ? j.frases[consejo] : '',
        busca: sinAcentos(nombre + ' ' + lista.map((x) => ingredientes[x.i].nombre).join(' '))
      };
    })
  };
}

/** Numero fijo por receta y dia: el recetario ensena cosas distintas cada dia sin moverse mientras lo ves. */
function mezcla(id: string, semilla: number): number {
  let h = semilla | 0;
  for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 16777619);
  return (h ^ (h >>> 13)) >>> 0;
}

/** Todas las palabras tienen que estar (en el nombre o en los ingredientes), con o sin acentos. */
export function buscar(l: Libro, f: Filtro): RecetaLibro[] {
  const palabras = sinAcentos(f.texto).split(/\s+/).filter((p) => p.length > 1);
  const raices = palabras.map((p) => (p.length > 4 ? p.replace(/(es|s)$/, '') : p));      // "nopales" encuentra "nopal"
  const salen = l.recetas.filter((r) =>
    (f.tiempo === null || r.tiempo === f.tiempo) && (f.grupo === null || r.grupo === f.grupo)
    && (!f.solo || f.solo.has(r.id)) && raices.every((p) => r.busca.includes(p)));
  const enNombre = (r: RecetaLibro) => (raices.length && raices.every((p) => sinAcentos(r.nombre).includes(p)) ? 0 : 1);
  const clave: Record<Orden, (r: RecetaLibro) => number> = {
    surtido: (r) => mezcla(r.id, f.semilla),
    barato: (r) => r.costo / Math.max(r.kcal, 1),              // barato de verdad: por lo que llena
    proteina: (r) => -r.prot / Math.max(r.kcal, 1),
    ligero: (r) => r.kcal
  };
  const k = clave[f.orden];
  return salen.map((r) => ({ r, n: enNombre(r), k: k(r) })).sort((a, b) => a.n - b.n || a.k - b.k).map((x) => x.r);
}

const MEDIO = ['', '½'];
/** '2 huevos', '½ aguacate', '145 g de pechuga de pollo'. */
export function cantidad(l: Libro, x: { i: number; g: number }): string {
  const ing = l.ingredientes[x.i];
  if (ing.pieza) {
    const n = Math.round((x.g / ing.pieza) * 2) / 2;
    if (n >= 0.5) {
      const entero = Math.floor(n);
      return `${entero || ''}${MEDIO[n > entero ? 1 : 0]} ${n <= 1 ? ing.uno : ing.varios}`;
    }
  }
  return `${x.g} g de ${ing.nombre.charAt(0).toLowerCase()}${ing.nombre.slice(1)}`;
}
