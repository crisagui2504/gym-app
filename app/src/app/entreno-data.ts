import { CATALOGO_MOTOR, EjercicioMotor } from './catalogo.generado';
// Datos de entrenamiento: musculos, imagenes (wger.de externas), tecnicas,
// catalogo de alternativas, series y descansos. Todo local / sin coste de hosting.

export type MuscleId =
  | 'hombros'
  | 'pecho'
  | 'biceps'
  | 'antebrazos'
  | 'abdomen'
  | 'cuadriceps'
  | 'trapecios'
  | 'dorsales'
  | 'triceps'
  | 'lumbar'
  | 'gluteos'
  | 'isquios'
  | 'gemelos'
  | 'aductores';

export const MUSCLE_LABEL: Record<MuscleId, string> = {
  hombros: 'Hombros',
  pecho: 'Pecho',
  biceps: 'Bíceps',
  antebrazos: 'Antebrazos',
  abdomen: 'Core',
  cuadriceps: 'Cuádriceps',
  trapecios: 'Trapecios',
  dorsales: 'Dorsales',
  triceps: 'Tríceps',
  lumbar: 'Lumbar',
  gluteos: 'Glúteos',
  isquios: 'Isquios',
  gemelos: 'Pantorrillas',
  aductores: 'Aductores'
};

/** Fecha local en formato YYYY-MM-DD (evita el desfase de toISOString que usa UTC). */
export function fechaLocal(d: Date = new Date()): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const dia = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${dia}`;
}

export function norm(texto: string): string {
  return texto
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '');
}

/** Matching de clave con limite de palabra: evita falsos positivos como
 *  'lateral' dentro de 'unilateral' (que clasificaba un jalon como hombro
 *  y ofrecia elevaciones laterales de alternativa). La clave puede ser
 *  multi-palabra; se exige que empiece y termine en frontera de palabra. */
export function contieneClave(texto: string, clave: string): boolean {
  const esc = clave.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // (e?s)? admite el plural de la clave: 'dominada' casa con "Dominadas" y
  // 'encogimiento' con "Encogimientos". Sin esto la frontera de palabra final
  // rechazaba toda forma plural y el ejercicio quedaba sin clasificar.
  return new RegExp(`(^|[^a-z0-9])${esc}(e?s)?([^a-z0-9]|$)`).test(texto);
}

/** Musculos principales de un ejercicio segun su nombre. El primero es el primario. */
export function musculosDe(nombre: string): MuscleId[] {
  const n = norm(nombre);
  const s: MuscleId[] = [];
  const add = (m: MuscleId) => {
    if (!s.includes(m)) s.push(m);
  };
  const tiene = (...claves: string[]) => claves.some((k) => contieneClave(n, k));

  // ===== Casos que DEBEN resolverse antes que las reglas genericas =========
  // Sus nombres contienen una palabra que otra regla reclamaria y acabarian
  // con el musculo primario equivocado (y con alternativas absurdas: unas
  // elevaciones laterales sustituyendo a unas elevaciones de pantorrilla).
  if (tiene('pantorrilla', 'gemelo', 'soleo', 'talon', 'calf')) {
    add('gemelos'); // "Elevacion de Pantorrilla en Prensa": ni hombro ni cuadriceps
    return s;
  }
  if (tiene('nordico')) {
    add('isquios'); // "Curl Nordico" no es un curl de biceps
    add('gluteos');
    return s;
  }
  if (tiene('zancada lateral', 'cossack')) {
    add('aductores'); // aductor en posicion elongada, no hombro
    add('gluteos');
    add('cuadriceps');
    return s;
  }
  if (tiene('sentadilla sumo')) {
    add('aductores');
    add('cuadriceps');
    add('gluteos');
    return s;
  }
  if (tiene('caminata lateral')) {
    add('gluteos'); // gluteo medio, no hombro
    return s;
  }
  if (tiene('fondos en banco')) {
    add('triceps'); // primario el triceps, no el pecho
    add('pecho');
    return s;
  }
  if (tiene('pallof')) {
    add('abdomen'); // anti-rotacion: core, aunque se llame "press"
    return s;
  }

  if (tiene('curl de isquios', 'curl femoral')) {
    add('isquios');
    add('gluteos');
  } else if (tiene('peso muerto sumo')) {
    add('gluteos');
    add('aductores');
    add('isquios');
    add('lumbar');
  } else if (tiene('peso muerto rumano', 'rumano', 'pdr', 'buenos dias', 'isquios', 'femoral')) {
    add('isquios'); // el rumano SI es isquio-primario (cadera, rodilla fija)
    add('gluteos');
    add('lumbar');
  } else if (tiene('peso muerto')) {
    add('gluteos'); // el convencional es gluteo-primario
    add('isquios');
    add('lumbar');
  }
  if (tiene('hip thrust', 'puente de gluteo', 'patada de gluteo', 'patada diagonal', 'pull-through', 'pull through')) {
    add('gluteos');
    add('isquios');
  }
  if (tiene('press militar', 'press arnold', 'arnold', 'militar', 'press de hombro', 'press hombro', 'press unilateral de hombro')) {
    add('hombros');
    add('triceps');
  }
  // Acotado a los vuelos de hombro reales: 'elevacion' y 'lateral' a secas
  // capturaban "Elevaciones de Pantorrilla" y "Caminata Lateral".
  if (tiene('elevacion lateral', 'elevaciones laterales', 'elevacion frontal',
            'elevaciones frontales', 'vuelo lateral')) add('hombros');
  if (tiene('face pull', 'pec deck invertido', 'pajaro', 'posterior')) {
    add('hombros');
    add('trapecios');
  }
  if (tiene('press de banca', 'banca', 'press inclinado', 'press plano', 'press pecho', 'press de pecho',
            'pec deck', 'apertura', 'peck', 'cruce de poleas', 'cruce', 'flexiones', 'lagartijas')) {
    add('pecho');
    add('triceps');
    add('hombros');
  }
  if (tiene('fondos', 'dips')) {
    add('pecho');
    add('triceps');
  }
  if (tiene('remo', 'jalon', 'dominada', 'gironda', 'pull over', 'pullover', 'pull-up')) {
    add('dorsales');
    add('trapecios');
    add('biceps');
  }
  if (tiene('encogimiento', 'shrug', 'trapecio')) add('trapecios');
  // zottman / invertido / muneca = antebrazo de motor (braquiorradial y
  // extensores), aunque el nombre lleve la palabra "curl"
  if (tiene('curl invertido', 'zottman', 'muneca', 'antebrazo')) add('antebrazos');
  if (tiene('martillo')) {
    add('biceps'); // el martillo es braquial/biceps primario; antebrazo secundario
    add('antebrazos');
  }
  if (tiene('curl') && !tiene('isquios', 'femoral')) add('biceps');
  if (tiene('triceps', 'press frances', 'frances', 'copa', 'patada de triceps', 'press cerrado', 'close grip')) add('triceps');
  if (tiene('sentadilla', 'prensa', 'hack', 'zancada', 'bulgara', 'split', 'step up', 'subida al cajon',
            'extension de cuadriceps', 'extensiones de cuadriceps', 'cuadriceps', 'spanish squat')) {
    add('cuadriceps');
    add('gluteos');
  }
  if (tiene('lumbar', 'hiperextension', 'extensiones lumbares', 'extension lumbar')) add('lumbar');
  if (tiene('pantorrilla', 'gemelo', 'soleo', 'talon', 'calf')) add('gemelos');
  if (tiene('plancha', 'crunch', 'abdominal', 'rueda', 'ab wheel', 'elevaciones de piernas', 'elevacion de piernas', 'oblicuo', 'core',
            'lenador', 'woodchopper', 'dead bug')) {
    add('abdomen');
  }
  if (tiene('abduccion', 'abductor', 'caminata lateral')) add('gluteos');
  if (tiene('aduccion', 'aductor')) add('aductores');
  if (tiene('patada de gluteo', 'kickback', 'puente de gluteo')) {
    add('gluteos');
    add('isquios');
  }
  if (tiene('rotacion externa', 'cubanos', 'manguito')) add('hombros');
  if (tiene('farmer', 'pinzamiento', 'agarre')) add('antebrazos');

  // red de seguridad: un ejercicio del motor que ninguna regla reconoce toma
  // al menos su musculo primario del catalogo (antes salia sin musculos)
  if (!s.length) {
    const m = CATALOGO_MOTOR.find((e) => norm(e.nombre) === n)?.musculo;
    // el cardio esta en el catalogo como "abdomen" solo por relleno: ese no cuenta
    if (m && !(m === 'abdomen' && /(carrera|cuerda|sprint|eliptica|bicicleta|caminata)/.test(n))) add(m as MuscleId);
  }
  return s;
}

// ===== Alternativas ("Maquina ocupada") =====
// Salen del catalogo del MOTOR (catalogo.generado.ts, generado desde
// ejercicios_db.py). Antes la app tenia su propia lista y se habia desviado: de
// 214 alternativas solo 38 existian en el motor, y lo elegido en el gym se
// registraba con un nombre que el motor no conoce (sin progresion ni volumen).
export interface Alternativa {
  nombre: string;
  musculos: MuscleId[];
}

/** Series de un perfil con cuidados (python-engine/cuidados.py): lejos del cansancio total. */
export function esSuave(tecnica: string | null | undefined): boolean {
  return /suave/i.test(tecnica ?? '');
}
/** El esfuerzo con caritas, para quien empieza. Cada una guarda el RPE que lee el motor. Con dudas entre
 *  2 y 3 repeticiones de sobra se guarda 8: asi el peso no sube. */
export const CARITAS = [
  { rpe: 5, cara: '😀', texto: 'Muy fácil', pista: 'Me sobraron 5 o más' },
  { rpe: 6, cara: '🙂', texto: 'Bien', pista: 'Me sobraron unas 4' },
  { rpe: 8, cara: '😓', texto: 'Pesado', pista: 'Me sobraron 2 o 3' },
  { rpe: 9, cara: '🥵', texto: 'Demasiado', pista: 'Me sobró 1 o ninguna' }
];
export const caritaDe = (rpe: number) => CARITAS[rpe <= 5 ? 0 : rpe === 6 ? 1 : rpe <= 8 ? 2 : 3];
/** Las notas del motor hablan de RPE: aqui se cambia por su carita. */
export const conCaritas = (nota: string): string => nota.replace(/@?RPE\s?(\d+)/g, (_, n: string) => caritaDe(Number(n)).cara);
const SUAVE_EVITA = ['Hack Squat (Maquina)', 'Extensiones Lumbares en Maquina', 'Hiperextension Inversa', 'Crunch en Polea Alta', 'Encogimientos en Polea'];

/** El ejercicio en el catalogo del motor (tolera el sufijo "(Asistida)"). */
export function delMotor(nombre: string): EjercicioMotor | undefined {
  const n = norm(nombre.replace(/\s*\(asistida\)\s*$/i, ''));
  return CATALOGO_MOTOR.find((e) => norm(e.nombre) === n);
}

/** Alternativas REALES: mismo patron de movimiento, primero las que encajan en
 *  el mismo bloque (compuesto por compuesto), por preferencia del motor. Solo si
 *  el ejercicio no esta en el catalogo, cae al mismo musculo primario. */
export function alternativasDe(nombre: string, enCasa = false, suave = false): Alternativa[] {
  // en casa, solo lo que se puede hacer con ligas y tu cuerpo; en el gym, nada de lo de casa. En un
  // plan suave, solo maquinas y poleas que no cargan la espalda (cuidados.permitido en el motor)
  const sirve = (c: EjercicioMotor) =>
    suave ? ['maquina', 'polea'].includes(c.equipo) && !SUAVE_EVITA.includes(c.nombre) : enCasa ? c.casa : !c.soloCasa;
  const map = (items: EjercicioMotor[]) => items.map((c) => ({ nombre: c.nombre, musculos: musculosDe(c.nombre) }));
  const actual = delMotor(nombre);
  if (actual) {
    const comparte = (c: EjercicioMotor) => [...c.bloques].some((b) => actual.bloques.includes(b));
    return map(
      CATALOGO_MOTOR.filter((c) => c.patron === actual.patron && c.nombre !== actual.nombre && sirve(c))
        .sort((a, b) => Number(comparte(b)) - Number(comparte(a)) || a.pref - b.pref)
    );
  }
  const primario = musculosDe(nombre)[0];
  if (!primario) return [];
  const objetivo = norm(nombre);
  return map(CATALOGO_MOTOR.filter((c) => c.musculo === primario && norm(c.nombre) !== objetivo && sirve(c))
    .sort((a, b) => a.pref - b.pref));
}

// ===== Medida del ejercicio (que campos mostrar y con que unidad) =====
export interface Medida {
  peso: boolean;                                          // mostrar campo de peso
  cuenta: { label: string; unidad: string; paso: number; def: number } | null; // campo de conteo
  rpe: boolean;                                           // mostrar RPE
  nota: string;                                           // ayuda contextual
  objetivo: string;                                       // texto de objetivo si el plan no trae rango
  cardio: boolean;                                        // para ocultar musculos/alternativas
}

/**
 * Clasifica un ejercicio por lo que realmente se mide.
 * El diseno de la tarjeta se adapta a esto (no al reves).
 */
export function medidaDe(nombre: string, bloque: string | null): Medida {
  const n = norm(nombre);
  const b = norm(bloque || '');

  // --- Deporte (basquet, futbol...): minutos, sin peso ni RPE. Red de
  // seguridad: si alguna vista llega a dibujarlo como tarjeta, que no pida
  // registrar kilos ni RPE de una serie de basquet.
  if (b.startsWith('deporte')) {
    return {
      peso: false, rpe: false, cardio: true,
      cuenta: { label: 'Minutos', unidad: 'min', paso: 15, def: 90 },
      nota: '🏀 Tu deporte ya es el acondicionamiento: no hace falta cardio extra.',
      objetivo: '90 min'
    };
  }

  // --- Cardio de intervalos (HIIT, cuerda): minutos, otra nota ---
  if (/sprint/.test(n)) {
    return {
      peso: false, rpe: false, cardio: true,
      cuenta: { label: 'Minutos', unidad: 'min', paso: 1, def: 15 },
      nota: '⚡ Velocidad: pocas repeticiones, rápidas y relajadas. Descansa completo: si llegas cansado al siguiente, ya no entrenas velocidad.',
      objetivo: '15-30 min'
    };
  }
  if ((b.startsWith('cardio') || /(carrera|cuerda)/.test(n)) && /(hiit|intervalo|tempo|cuerda)/.test(n)) {
    return {
      peso: false, rpe: false, cardio: true,
      cuenta: { label: 'Minutos', unidad: 'min', paso: 5, def: 20 },
      nota: '⚡ Intervalos: rápido a RPE 8-9 y suave para recuperar. Anota los minutos totales.',
      objetivo: '20-25 min'
    };
  }

  // --- Cardio: minutos en Zona 2 ---
  if (b.startsWith('cardio') || /(eliptica|bicicleta|bici|caminata|cinta|trotadora|remo ergometro|escaladora|spinning|carrera continua|trote)/.test(n)) {
    return {
      peso: false, rpe: false, cardio: true,
      cuenta: { label: 'Minutos', unidad: 'min', paso: 5, def: 40 },
      nota: '🫀 Zona 2 · ritmo conversacional: puedes hablar sin ahogarte.',
      objetivo: '35-45 min'
    };
  }

  // --- Plancha / isometricos: tiempo (segundos), sin peso ni RPE ---
  if (/(plancha|hollow|isometric|vacio abdominal|hueco)/.test(n)) {
    return {
      peso: false, rpe: false, cardio: false,
      cuenta: { label: 'Segundos', unidad: 'seg', paso: 5, def: 30 },
      nota: 'Manten la posicion firme. Al fallo (minimo 30 seg).',
      objetivo: 'al fallo'
    };
  }

  // --- Paseos / carries: distancia (metros) con peso ---
  if (/(farmer|paseo del granjero|carry|caminata del granjero|sentadilla en copa caminando)/.test(n)) {
    return {
      peso: true, rpe: false, cardio: false,
      cuenta: { label: 'Metros', unidad: 'm', paso: 5, def: 30 },
      nota: 'Camina con el peso, agarre firme y core apretado.',
      objetivo: '30-40 m'
    };
  }

  // --- Pinzamiento de disco: tiempo de sosten con peso ---
  if (/(pinzamiento|pinch|sosten de disco|agarre de disco)/.test(n)) {
    return {
      peso: true, rpe: false, cardio: false,
      cuenta: { label: 'Segundos', unidad: 'seg', paso: 5, def: 20 },
      nota: 'Sosten el disco con los dedos (4 + pulgar).',
      objetivo: '20-30 seg'
    };
  }

  // --- Rodillo de muneca: rondas, sin peso ni RPE ---
  if (/(rodillo|wrist roller|enrollar)/.test(n)) {
    return {
      peso: false, rpe: false, cardio: false,
      cuenta: { label: 'Rondas', unidad: 'rondas', paso: 1, def: 3 },
      nota: 'Sube y baja el peso enrollando la cuerda. Sin parar.',
      objetivo: '3 series'
    };
  }

  // --- Core / abdominales: reps (peso solo si lleva carga), sin RPE ---
  const esCore = b.startsWith('core') ||
    /(crunch|abdominal|elevaciones de piernas|elevacion de piernas|rueda|ab wheel|oblicuo|encogimiento abdominal|colgado)/.test(n);
  if (esCore) {
    return {
      peso: /(polea|cable|disco|con peso|mancuern|lastrad|liga)/.test(n),
      rpe: false, cardio: false,
      cuenta: { label: 'Reps', unidad: 'reps', paso: 1, def: 15 },
      nota: '',
      objetivo: 'al fallo'
    };
  }

  // --- Por defecto: fuerza (peso + reps + RPE) ---
  return {
    peso: true, rpe: true, cardio: false,
    cuenta: { label: 'Reps', unidad: 'reps', paso: 1, def: 10 },
    nota: '',
    objetivo: 'al fallo'
  };
}

// ===== Tecnicas (explicaciones) =====
export interface Tecnica {
  titulo: string;
  texto: string;
}

const TECNICAS: Array<{ clave: string; data: Tecnica }> = [
  { clave: 'suave', data: { titulo: 'Serie suave', texto: 'Al terminar te deben sobrar unas 4 repeticiones. Suelta el aire al hacer fuerza y nunca lo aguantes. Descansa lo que necesites entre series. Si algo duele, para.' } },
  { clave: 'top set', data: { titulo: 'Top Set', texto: 'Tu serie mas pesada del dia (1 serie). Intenta superar el peso o las reps de la semana pasada. Hazla bien descansado (~3 min) tras tus series de aproximacion.' } },
  { clave: 'back-off', data: { titulo: 'Back-off', texto: 'Despues del Top Set baja el peso ~20% y haz 2 series con mas repeticiones. Al marcar el Top Set, la app calcula el peso exacto con las reps y el RPE que hiciste.' } },
  { clave: 'back off', data: { titulo: 'Back-off', texto: 'Despues del Top Set baja el peso ~20% y haz 2 series con mas repeticiones para acumular volumen.' } },
  { clave: 'amrap', data: { titulo: 'AMRAP', texto: 'As Many Reps As Possible: la ultima serie se lleva al fallo muscular. Tantas repeticiones como puedas con buena tecnica.' } },
  { clave: 'rest-pause', data: { titulo: 'Rest-Pause', texto: 'Llega al fallo (~12-15 reps), suelta el peso 10 segundos sin moverte, y vuelve con el MISMO peso al fallo (~4-6 reps). Repite 1-2 veces. Todo eso = 1 serie: en Reps va solo el primer tramo, y los demas en "Tramos extra".' } },
  { clave: 'rest pause', data: { titulo: 'Rest-Pause', texto: 'Fallo (~12-15) -> 10 seg de pausa -> mismo peso al fallo otra vez. Repite 1-2 veces = 1 serie. Estres metabolico maximo.' } },
  { clave: 'drop set', data: { titulo: 'Drop Set', texto: 'Serie al fallo, baja el peso 20-30% sin descansar y vuelve al fallo. 1-2 bajadas. Agota todas las fibras del musculo. En Reps va solo el primer tramo, y los demas en "Tramos extra".' } },
  { clave: 'superserie', data: { titulo: 'Superserie', texto: 'Dos ejercicios seguidos SIN descanso entre ellos. Descansas solo al terminar la ronda (~60-90 seg).' } },
  { clave: 'tradicional', data: { titulo: 'Tradicional', texto: 'Series y repeticiones normales, con descanso completo entre cada serie.' } }
];

export const RPE_INFO: Tecnica = {
  titulo: 'RPE · Esfuerzo percibido',
  texto:
    'Mide que tan cerca del fallo terminaste la serie: cuantas repeticiones MAS podrias haber hecho. ' +
    '6 = facil (te sobraban ~4) · 8 = exigente (2 en reserva) · 10 = al fallo total. ' +
    'El motor lo usa para tu progreso: si cumples las reps con RPE 8 o menos, la proxima semana sube el peso; ' +
    'si te estancas con RPE 9-10, baja la carga (deload). Marcalo honesto.'
};

/** Significado corto del numero de RPE elegido. */
export function rpeSignificado(rpe: number): string {
  // RPE 5 = "me sobraban 5 o mas": el motor sube un escalon grande (+15%) y
  // pide una serie de calibracion. Sin esta opcion, una carga ridicula se
  // marcaba como 6 y el motor subia de 2.5 en 2.5 durante semanas.
  if (rpe <= 5) return 'muy facil · 5+ reps en reserva';
  if (rpe === 6) return 'facil · ~4 reps en reserva';
  if (rpe === 7) return 'comodo · 3 en reserva';
  if (rpe === 8) return 'exigente · 2 en reserva';
  if (rpe === 9) return 'casi al limite · 1 en reserva';
  return 'al fallo · 0 en reserva';
}

/** RPE objetivo de una serie segun su tecnica. Tiene que decir LO MISMO que el
 *  motor: el peso de las series de trabajo (bloques B y C) solo sube si se
 *  cierran a RPE <= 8, asi que se pide RIR 2-3 (RPE 7-8). Antes este texto decia
 *  "RPE 8-9 · deja 1-2 reps": el motor se corrigio en la tanda BJ pero el movil
 *  seguia empujando a la zona que bloquea la progresion. El Top Set admite
 *  RPE <= 9 en el motor, por eso conserva su objetivo. El fallo solo va en la
 *  ultima serie de las tecnicas de intensidad (AMRAP / Rest-Pause / Drop, S3-S4). */
export function rpeObjetivoDe(tecnica: string | null, ultimaSerie: boolean): string {
  const t = norm(tecnica ?? '');
  if (ultimaSerie && (t.includes('amrap') || t.includes('rest') || t.includes('drop'))) {
    return 'al fallo (RPE 10)';
  }
  if (esSuave(t)) return 'RPE 5-6 · te deben sobrar 4';
  if (t.includes('top set')) return 'RPE 8-9';
  if (t.includes('back')) return 'RPE 7-8';
  return 'RPE 7-8 · deja 2-3 reps';
}

/** Devuelve la explicacion de una tecnica, o null. */
export function explicacionTecnica(tecnica: string | null): Tecnica | null {
  if (!tecnica) return null;
  const n = norm(tecnica);
  for (const t of TECNICAS) {
    if (n.includes(t.clave)) return t.data;
  }
  return null;
}

/** Cuantas series mostrar segun series_objetivo (acepta "2", "2.0", "2-5"). */
export function nSeriesDe(seriesObjetivo: string | number | null): number {
  if (seriesObjetivo == null) return 3;
  const nums = String(seriesObjetivo).match(/\d+/g);
  if (!nums || !nums.length) return 3;
  const n = Math.max(...nums.map((x) => parseInt(x, 10)));
  return Math.min(6, Math.max(1, n));
}

/** Descanso en segundos por tecnica si la base no lo trae. */
export function descansoPorTecnica(tecnica: string | null): number {
  const t = explicacionTecnica(tecnica);
  if (!t) return 90;
  switch (t.titulo) {
    case 'Top Set':
      return 180;
    case 'Back-off':
    case 'AMRAP': // compuestos del Bloque B: >= 2 min entre series
      return 120;
    case 'Drop Set':
    case 'Rest-Pause':
      return 90;
    case 'Superserie':
      return 60;
    default:
      return 90;
  }
}

// ===== Calentamiento =====
export interface PasoCalentamiento {
  nombre: string;
  detalle: string;
  meta: string;
}

export interface Calentamiento {
  movilidad: PasoCalentamiento[];
  activacion: PasoCalentamiento[];
}

const CAL_TORSO: Calentamiento = {
  movilidad: [
    { nombre: 'Rotaciones de hombro', detalle: '10 hacia adelante y 10 atras en cada brazo.', meta: '40 seg' },
    { nombre: 'Retraccion escapular', detalle: 'Brazos al frente, junta los omoplatos con fuerza. 15 reps.', meta: '30 seg' },
    { nombre: 'Apertura de pecho', detalle: 'Abre y cierra los brazos a la altura del pecho. 10 reps.', meta: '30 seg' }
  ],
  activacion: [
    { nombre: 'Empuje con barra vacia', detalle: 'Press de banca o militar con barra vacia, enfoca la tecnica.', meta: '2 x 15' },
    { nombre: 'Jalon ligero', detalle: 'Jalon o remo con peso muy ligero para activar la espalda.', meta: '2 x 15' }
  ]
};

const CAL_PIERNA: Calentamiento = {
  movilidad: [
    { nombre: 'Sentadilla profunda con pausa', detalle: 'Baja al fondo y manten 2 seg. 10 reps.', meta: '40 seg' },
    { nombre: 'Apertura de cadera (mariposa)', detalle: 'Junta las plantas y empuja las rodillas hacia abajo.', meta: '30 seg' },
    { nombre: 'Estocada con rotacion', detalle: 'Paso al frente y rota el torso. 8 reps por lado.', meta: '40 seg' }
  ],
  activacion: [
    { nombre: 'Sentadilla con barra vacia', detalle: 'Baja a paralelo, rodillas siguiendo los pies.', meta: '2 x 15' },
    { nombre: 'Buenos dias con barra vacia', detalle: 'Activa isquios y protege la espalda baja.', meta: '1 x 10' }
  ]
};

const CAL_GENERAL: Calentamiento = {
  movilidad: [
    { nombre: 'Cardio suave', detalle: 'Eliptica o cinta a ritmo comodo para subir pulsaciones.', meta: '5 min' },
    { nombre: 'Movilidad articular', detalle: 'Cuello, hombros, caderas, rodillas y tobillos.', meta: '2 min' }
  ],
  activacion: [{ nombre: 'Activacion de core', detalle: 'Plancha 2 x 20 seg + gato-camello 10 reps.', meta: '2 series' }]
};

// En casa no hay barra vacia, polea ni eliptica: la activacion va con tu cuerpo y el tubo ligero.
const EN_CASA: Record<'torso' | 'pierna' | 'general', PasoCalentamiento[]> = {
  torso: [
    { nombre: 'Flexiones en la pared', detalle: 'O en el piso si te salen faciles. Codos a 45 grados.', meta: '2 x 12' },
    { nombre: 'Remo con el tubo de 10 lb', detalle: 'Junta los omoplatos al final, sin prisa.', meta: '2 x 15' }
  ],
  pierna: [
    { nombre: 'Sentadilla sin peso', detalle: 'Baja a paralelo, rodillas siguiendo los pies.', meta: '2 x 15' },
    { nombre: 'Buenos dias sin peso', detalle: 'Manos en la nuca, empuja la cadera hacia atras.', meta: '1 x 12' }
  ],
  general: [{ nombre: 'Entrar en calor', detalle: 'Trote suave o marcha en el lugar, subiendo rodillas.', meta: '3-5 min' }]
};

// Sprints: subir de velocidad por pasos. Es la parte que cuida los isquios.
const CAL_SPRINT: Calentamiento = {
  movilidad: [
    { nombre: 'Trote suave', detalle: 'De menos a mas, sin prisa. Termina sudando un poco.', meta: '4 min' },
    { nombre: 'Balanceo de pierna', detalle: '10 al frente y 10 de lado con cada pierna, sin forzar.', meta: '1 min' },
    { nombre: 'Zancadas caminando', detalle: '8 por pierna, con el torso erguido.', meta: '1 min' }
  ],
  activacion: [
    { nombre: 'Skipping y talones al gluteo', detalle: '20 m de cada uno, pasos cortos y rapidos.', meta: '2 vueltas' },
    { nombre: 'Aceleraciones suaves', detalle: '40 m subiendo hasta la mitad de tu velocidad. Camina de regreso.', meta: '2 veces' }
  ]
};

// Perfil con cuidados: primero saber si hoy toca, y calentar sin saltos ni peso.
const CAL_SUAVE: Calentamiento = {
  movilidad: [
    { nombre: 'Antes de empezar', detalle: 'Si te mediste la presión y está en 180/110 o más, hoy no entrenes y avisa a tu médico. Si te sientes mal, descansa.', meta: 'primero' },
    { nombre: 'Caminar o bici sin resistencia', detalle: 'Despacio, hasta sentir el cuerpo tibio.', meta: '5 min' },
    { nombre: 'Hombros, cadera y tobillos', detalle: 'Círculos lentos, 10 de cada uno, sin forzar.', meta: '2 min' }
  ],
  activacion: [
    { nombre: 'Una vuelta casi sin peso', detalle: '10 repeticiones en tu primera máquina con la placa más ligera.', meta: '1 x 10' },
    { nombre: 'Para y pide ayuda si', detalle: 'Te duele el pecho, te falta el aire y no se quita, te mareas fuerte o se te adormece o debilita una pierna.', meta: 'importante' }
  ]
};

/** Rutina de calentamiento adaptada al enfoque del dia (y a si entrenas en casa). */
export function calentamientoDe(nombreDia: string, enCasa = false): Calentamiento {
  const n = norm(nombreDia);
  if (esSuave(n)) return CAL_SUAVE;
  if (n.includes('velocidad')) return CAL_SPRINT;
  if (enCasa) {
    const gym = calentamientoDe(nombreDia);
    if (gym === CAL_PIERNA) return { movilidad: gym.movilidad, activacion: EN_CASA.pierna };
    if (gym === CAL_TORSO) return { movilidad: gym.movilidad, activacion: EN_CASA.torso };
    return { movilidad: [...EN_CASA.general, ...gym.movilidad.slice(1)], activacion: gym.activacion };
  }
  // Los dias de PPL se llaman en ingles ("Legs A", "Push B", "Pull A"): sin estas
  // claves los seis caian en el calentamiento GENERICO, y un "Legs A" con sentadilla
  // pesada no proponia movilidad de tobillo ni cadera. Pierna va antes que torso
  // ("Pierna Bombeo" contiene "bombeo", que es clave de torso).
  if (['pierna', 'legs', 'cuadriceps', 'isquios', 'gluteo'].some((k) => n.includes(k))) return CAL_PIERNA;
  if (['torso', 'push', 'pull', 'hombro', 'pecho', 'espalda', 'bombeo'].some((k) => n.includes(k))) return CAL_TORSO;
  return CAL_GENERAL;
}

function redondear(valor: number, paso = 2.5): number {
  return Math.max(paso, Math.round(valor / paso) * paso);
}

/** Series de aproximacion progresivas a partir del peso objetivo.
 *  En cargas altas (>80 kg) inserta escalones extra para que ningun salto
 *  supere ~15 kg: acercarse al maximo debe ser gradual, no un salto brusco
 *  que asuste al sistema nervioso antes del Top Set. */
export function seriesAproximacion(peso: number, liga = false): Array<{ label: string; peso: number; reps: number }> {
  if (!peso || peso < 10) return [];
  if (liga) {
    // con tubos solo existen de 10 en 10 lb: 50 / 70 / 90 % hacia abajo, sin repetir
    const combos = combinacionesLigas().filter((c) => c < peso - 1e-6);
    const pesos = [0.5, 0.7, 0.9].map((f) => combos.filter((c) => c <= peso * f + 1e-6).pop() ?? combos[0]);
    return [...new Set(pesos.filter((p) => p > 0))].map((p, i) => ({ label: Math.round((p / peso) * 100) + '%', reps: [10, 5, 3][i], peso: p }));
  }
  // Cargas moderadas: rampa clasica 50 / 70 / 90 %.
  if (peso <= 80) {
    return [
      { frac: 0.5, reps: 10 },
      { frac: 0.7, reps: 5 },
      { frac: 0.9, reps: 2 }
    ].map((s) => ({ label: Math.round(s.frac * 100) + '%', reps: s.reps, peso: redondear(peso * s.frac) }));
  }
  // Cargas altas: tantos escalones como haga falta para que el salto entre
  // series (incluido el ultimo hacia el peso objetivo) no pase de ~15 kg.
  // Tope de 8 escalones (cubre saltos <=15 kg hasta ~240 kg objetivo).
  const saltoMax = 15;
  const n = Math.min(8, Math.max(3, Math.ceil((peso * 0.5) / saltoMax)));
  const reps = [12, 10, 8, 5, 4, 3, 2, 2];
  const sets: Array<{ label: string; peso: number; reps: number }> = [];
  for (let i = 0; i < n; i++) {
    const frac = 0.5 + (0.5 * i) / n; // 50 % .. justo por debajo de 100 %
    sets.push({ label: Math.round(frac * 100) + '%', reps: reps[i], peso: redondear(peso * frac) });
  }
  return sets;
}

// ── Calculadora de discos ────────────────────────────────────────────────────
// El peso de un ejercicio con barra es el TOTAL cargado (barra incluida), igual
// que lo sugiere el motor (estimar_peso nunca baja de la barra vacia). Discos
// estandar de gimnasio; con 1.25 como el mas chico, el salto minimo real de una
// barra es 2.5 kg (1.25 por lado).
export const DISCOS_KG = [25, 20, 15, 10, 5, 2.5, 1.25];

/** Peso de la barra si el ejercicio se carga con discos en una barra; null si no.
 *  "Extension Triceps Polea Barra" es una polea (agarre de barra), no se carga. */
export function barraDe(nombre: string): number | null {
  const n = norm(nombre);
  if (contieneClave(n, 'polea') || contieneClave(n, 'maquina') || contieneClave(n, 'smith')) return null;
  if (contieneClave(n, 't-bar') || contieneClave(n, 'en punta')) return null; // landmine: solo discos
  // curls de muneca: barra ligera o mancuerna (extensores = epicondilitis, carga ligera)
  if (n.includes('muneca')) return null;
  if (contieneClave(n, 'ez')) return 10;
  if (contieneClave(n, 'barra') || contieneClave(n, 'peso muerto convencional')) return 20;
  return null;
}

export interface Carga {
  porLado: number[];   // discos de UN lado, de mayor a menor
  total: number;       // lo que realmente queda cargado
  exacto: boolean;     // false: el objetivo no es cargable y se muestra el mas cercano por debajo
}

/** Discos por lado para llegar a `objetivo` (total con barra). Voraz: con este
 *  juego de discos siempre llega al multiplo de 2.5 inferior mas cercano. */
export function discosPorLado(objetivo: number, barra: number): Carga | null {
  if (!objetivo || objetivo <= barra) return null;
  let lado = Math.floor(((objetivo - barra) / 2) * 100 + 1e-6) / 100;
  const porLado: number[] = [];
  for (const d of DISCOS_KG) {
    while (lado + 1e-6 >= d) {
      porLado.push(d);
      lado = Math.round((lado - d) * 100) / 100;
    }
  }
  const total = Math.round((barra + 2 * porLado.reduce((a, b) => a + b, 0)) * 100) / 100;
  return { porLado, total, exacto: Math.abs(total - objetivo) < 0.01 };
}

/** "20 + 5 + 1.25" (cada disco, un lado). */
export function textoDiscos(c: Carga): string {
  return c.porLado.map((d) => String(d)).join(' + ');
}

// ── Mapa de recuperacion muscular (estilo Fitbod) ────────────────────────────
// Estimacion simple y explicable, no una medicion: cada serie reciente suma
// fatiga al musculo (principal 1, secundarios 0.5; mas cerca del fallo, mas
// fatiga) y esa fatiga se desvanece en linea recta en 48 h (musculos chicos) o
// 72 h (grandes), que es el rango en que la sintesis proteica y el dano vuelven
// a la base tras una sesion dura. ~6 series duras = musculo "agotado".
/** Musculos grandes: tardan ~72 h en recuperarse; los demas ~48 h. */
export const GRANDES: MuscleId[] = ['pecho', 'dorsales', 'cuadriceps', 'isquios', 'gluteos', 'lumbar'];
const SERIES_AGOTADO = 6;

export interface SerieReciente {
  fecha: string;      // YYYY-MM-DD
  ejercicio: string;
  rpe: number;
}

function horasDesde(fecha: string, ahora: Date): number {
  // sin hora en el registro: se asume que entrenaste a las 18:00 de ese dia
  const [y, m, d] = fecha.slice(0, 10).split('-').map(Number);
  return (ahora.getTime() - new Date(y, m - 1, d, 18).getTime()) / 3600000;
}

function factorEsfuerzo(rpe: number): number {
  return rpe >= 9 ? 1.2 : rpe >= 8 ? 1 : rpe >= 7 ? 0.8 : 0.5;
}

/** Fatiga 0..1 por musculo. `deporte`: fechas de partidos (basquet, futbol):
 *  cargan gemelos, cuadriceps y gluteos como ~4/3/2 series duras. */
export function fatigaMuscular(series: SerieReciente[], ahora: Date, deporte: string[] = []): Partial<Record<MuscleId, number>> {
  const total: Partial<Record<MuscleId, number>> = {};
  const sumar = (m: MuscleId, carga: number, horas: number) => {
    const T = GRANDES.includes(m) ? 72 : 48;
    if (horas < 0 || horas >= T) return;
    total[m] = (total[m] ?? 0) + carga * (1 - horas / T);
  };
  for (const s of series) {
    const h = horasDesde(s.fecha, ahora);
    const f = factorEsfuerzo(Number(s.rpe) || 0);
    musculosDe(s.ejercicio).forEach((m, i) => sumar(m, (i === 0 ? 1 : 0.5) * f, h));
  }
  for (const fecha of deporte) {
    const h = horasDesde(fecha, ahora);
    sumar('gemelos', 4, h);
    sumar('cuadriceps', 3, h);
    sumar('gluteos', 2, h);
  }
  const out: Partial<Record<MuscleId, number>> = {};
  for (const [m, v] of Object.entries(total) as [MuscleId, number][]) {
    out[m] = Math.min(1, v / SERIES_AGOTADO);
  }
  return out;
}

// ── Autorregulacion dentro de la sesion (estilo Juggernaut AI) ───────────────
// Tras completar una serie, si el RPE real se aleja del objetivo, se corrige el
// peso de las SIGUIENTES series del ejercicio en lugar de esperar a la semana
// que viene. Conservador: solo con desvios claros (2+ puntos de RPE, o fallo
// antes del minimo del rango) y nunca en series al fallo / drop / rest-pause.
export interface AjusteIntra {
  peso: number;
  motivo: string;
  sube: boolean;
  /** Ligas: mismo tubo, pero con mas reps (el siguiente aun es demasiado). */
  masReps?: boolean;
}

/** Reps que saldrian con `carga` al RPE dado (inversa de la tabla RTS, como reps_con del motor). */
export function repsConCarga(e1rm: number, carga: number, rpe: number): number {
  const rir = Math.max(0, 10 - rpe) + (rpe < 10 ? SESGO_RPE : 0);
  let reps = 0;
  while (reps < 80 && e1rm * pct1RmRts(reps + 1 + rir) >= carga) reps++;
  return reps;
}

/** Ligas: un tubo es un salto enorme (10 -> 20 lb = el doble). Solo se cambia si el
 *  siguiente deja reps suficientes; si no, mismo tubo y mas reps. Misma regla que
 *  carga_liga del motor (planificar.py). */
export function ajusteLiga(o: { peso: number; reps: number; rpe: number; repsMin: number | null; rpeObjetivoMax: number;
  facil: boolean; muyDuro: boolean }): AjusteIntra | null {
  const combos = combinacionesLigas();
  const piso = Math.min(8, o.repsMin ?? 8);
  if (o.facil) {
    const e1rm = o.peso / pct1RmRts(o.reps + Math.max(0, 10 - o.rpe) + (o.rpe < 10 ? SESGO_RPE : 0));
    const sig = combos.find((c) => c > o.peso + 1e-6);
    const exige = o.reps >= 25 ? piso : o.repsMin ?? 8;
    if (sig && repsConCarga(e1rm, sig, o.rpeObjetivoMax) >= exige)
      return { peso: sig, sube: true, motivo: `RPE ${o.rpe} con el rango completo: ya puedes con el siguiente tubo` };
    return { peso: o.peso, sube: true, masReps: true, motivo: `RPE ${o.rpe}: te sobraron reps, pero un tubo mas seria demasiado` };
  }
  if (o.muyDuro && o.reps < piso) {
    const menos = combos.filter((c) => c < o.peso - 1e-6).pop();
    if (menos) return { peso: menos, sube: false, motivo: `solo ${o.reps} reps a RPE ${o.rpe}: demasiado` };
  }
  return null;
}

/** Numero maximo del objetivo de RPE ("RPE 7-8 · deja 2-3 reps" -> 8). */
export function rpeMaxDe(objetivo: string): number | null {
  const m = objetivo.match(/RPE (\d+)(?:-(\d+))?/);
  return m ? Number(m[2] ?? m[1]) : null;
}

/** Salto de carga REAL que se puede hacer con ese equipo (kg del valor registrado).
 *  Igual que paso_carga() del motor: barra 2.5 (1.25 por lado); maquina / polea
 *  2.5; mancuernas (peso TOTAL de las dos) de 1 en 1 kg por mano hasta 10 kg y de
 *  2.5 por mano despues; a una mano se registra una sola. */
// ===== Ligas de resistencia: kit de tubos apilables en lb =====
// Misma regla que python-engine/planificar.py (texto_tubos): 10 lb = 4.5 kg.
export const LIGAS_LB = [10, 20, 30, 40, 50];
const LB_A_KG = 0.45;

export function esLiga(nombre: string): boolean {
  return delMotor(nombre)?.equipo === 'liga';
}

/** "Press de Pecho con Liga (Anclaje Medio)" -> titulo corto y como se coloca la liga.
 *  Solo para mostrar: lo que se guarda es siempre el nombre completo. */
export function partesNombre(nombre: string): { titulo: string; soporte: string | null } {
  const m = /^(.*?)\s*\((Anclaje (?:Alto|Medio|Bajo)|Pisando|Tobillera|Agarre Corto)\)\s*$/i.exec(nombre);
  return m ? { titulo: m[1], soporte: m[2] } : { titulo: nombre, soporte: null };
}

/** Color de cada tubo de TU kit (cambia por marca): lo eliges tu, no se adivina. */
export const COLORES_LIGA: Array<{ id: string; nombre: string; hex: string }> = [
  { id: 'amarillo', nombre: 'Amarillo', hex: '#f5d327' }, { id: 'naranja', nombre: 'Naranja', hex: '#f08a24' },
  { id: 'rojo', nombre: 'Rojo', hex: '#d93636' }, { id: 'rosa', nombre: 'Rosa', hex: '#ee7fb2' },
  { id: 'morado', nombre: 'Morado', hex: '#7d4bd1' }, { id: 'azul', nombre: 'Azul', hex: '#2f6fe0' },
  { id: 'verde', nombre: 'Verde', hex: '#35a853' }, { id: 'gris', nombre: 'Gris', hex: '#9aa0a6' },
  { id: 'negro', nombre: 'Negro', hex: '#1c1c1e' }
];

/** Texto negro o blanco, el que mas contraste sobre ese color (luminancia WCAG). */
export function textoSobre(hex: string): string {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  return 1.05 / (l + 0.05) >= (l + 0.05) / 0.05 ? '#ffffff' : '#000000';
}

/** Todas las cargas en kg que se logran combinando tubos. */
export function combinacionesLigas(ligasLb: number[] = LIGAS_LB): number[] {
  let sumas = new Set<number>([0]);
  for (const t of ligasLb) sumas = new Set([...sumas, ...[...sumas].map((s) => s + t)]);
  sumas.delete(0);
  return [...sumas].sort((a, b) => a - b).map((lb) => Math.round(lb * LB_A_KG * 100) / 100);
}

function menorQue(a: number[], b: number[]): boolean {
  for (let i = 0; i < Math.min(a.length, b.length); i++) if (a[i] !== b[i]) return a[i] < b[i];
  return a.length < b.length;
}

export interface Tubos { tubos: number[]; totalLb: number; kg: number; exacto: boolean; }

/** Los tubos cuya suma se acerca mas a `pesoKg`; a igual suma, menos tubos y los grandes primero. */
export function tubosDe(pesoKg: number, ligasLb: number[] = LIGAS_LB): Tubos | null {
  if (!pesoKg || pesoKg <= 0 || !ligasLb.length) return null;
  const t = [...ligasLb].sort((a, b) => b - a);
  const obj = pesoKg / LB_A_KG;
  let mejor: number[] = [];
  let clave: number[] | null = null;
  for (let mask = 1; mask < 1 << t.length; mask++) {
    const sub = t.filter((_, i) => mask & (1 << i));
    const tot = sub.reduce((a, b) => a + b, 0);
    // (diferencia, cuantos tubos, los grandes primero): a igual largo se comparan en orden
    const k = [Math.round(Math.abs(tot - obj) * 1e4) / 1e4, sub.length, ...sub.map((x) => -x)];
    if (clave === null || menorQue(k, clave)) { clave = k; mejor = sub; }
  }
  const totalLb = mejor.reduce((a, b) => a + b, 0);
  const kg = Math.round(totalLb * LB_A_KG * 100) / 100;
  return { tubos: mejor, totalLb, kg, exacto: Math.abs(kg - pesoKg) < 0.01 };
}

/** "50 lb" o "30 + 20 lb (50 lb)": igual que texto_tubos del motor. */
export function textoTubos(t: Tubos): string {
  return t.tubos.length === 1 ? `${t.totalLb} lb` : `${t.tubos.join(' + ')} lb (${t.totalLb} lb)`;
}

export function pasoCarga(nombre: string, peso = 0): number {
  const n = norm(nombre);
  if (esLiga(nombre)) {
    // con ligas el salto es a la siguiente combinacion de tubos (de 10 en 10 lb)
    const c = combinacionesLigas();
    const arriba = c.find((x) => x > peso + 1e-6);
    return arriba !== undefined ? Math.round((arriba - peso) * 100) / 100 : 4.5;
  }
  if (barraDe(nombre)) return 2.5;
  if (contieneClave(n, 'mancuerna')) {
    const manos = /1 mano|una mano|unilateral/.test(n) ? 1 : 2;
    return manos * (peso > 0 && peso / manos < 10 ? 1 : 2.5);
  }
  return 2.5;
}

export function ajusteIntraSesion(o: {
  peso: number; reps: number; rpe: number; repsMin: number | null; repsMax: number | null;
  rpeObjetivoMax: number | null; tecnica: string | null; alFallo: boolean; barra: number | null; paso: number;
  liga?: boolean;
}): AjusteIntra | null {
  const t = norm(o.tecnica ?? '');
  if (o.alFallo || !o.peso || o.peso <= 0 || !o.rpe || o.rpeObjetivoMax == null) return null;
  if (t.includes('amrap') || t.includes('drop') || t.includes('rest')) return null;
  const paso = o.paso;
  // se mueve en saltos ENTEROS desde el peso real (no se redondea a una rejilla:
  // 22.5 + un salto de 5 es 27.5, no 30); ~5% o ~10%, minimo un salto
  const saltos = (frac: number) => Math.max(1, Math.round((o.peso * frac) / paso));
  const r2 = (v: number) => Math.round(v * 100) / 100;
  const facil = o.rpe <= o.rpeObjetivoMax - 2 && o.repsMax != null && o.reps >= o.repsMax;
  const muyDuro = (o.rpe >= 10 && o.repsMin != null && o.reps < o.repsMin) || o.rpe >= o.rpeObjetivoMax + 2;
  if (o.liga) return ajusteLiga({ ...o, rpeObjetivoMax: o.rpeObjetivoMax, facil, muyDuro });
  if (facil) {
    const nuevo = r2(o.peso + saltos(0.05) * paso);
    return nuevo > o.peso ? { peso: nuevo, sube: true, motivo: `RPE ${o.rpe} con el rango completo: sobraba` } : null;
  }
  if (muyDuro) {
    const frac = o.rpe >= 10 && o.repsMin != null && o.reps < o.repsMin ? 0.1 : 0.05;
    const nuevo = r2(Math.max(o.barra ?? paso, o.peso - saltos(frac) * paso));
    return nuevo < o.peso ? { peso: nuevo, sube: false, motivo: `RPE ${o.rpe}${o.repsMin != null && o.reps < o.repsMin ? ' sin llegar al minimo' : ''}: demasiado` } : null;
  }
  return null;
}

// ── Curva RTS (Tuchscherer) para Back-off en vivo (espejo de python-engine/entrenador.py) ─
const RTS_FALLO = [1.000, 0.955, 0.922, 0.892, 0.863, 0.837, 0.811, 0.786, 0.762, 0.739, 0.707, 0.680];
const SESGO_RPE = 0.5;

export function pct1RmRts(repsAlFallo: number): number {
  const n = Math.max(1, repsAlFallo);
  if (n <= 12) {
    const lo = Math.floor(n);
    const hi = Math.min(12, lo + 1);
    const a = RTS_FALLO[lo - 1];
    const b = RTS_FALLO[hi - 1];
    return a + (b - a) * (n - lo);
  }
  return (RTS_FALLO[11] * (1 + 12 / 30)) / (1 + n / 30);
}

/** Calcula la carga exacta del Back-off a partir del Top Set REAL hecho hoy (peso, reps y RPE)
 *  y las repeticiones objetivo del Back-off a RPE 8, en lugar de un 80 % fijo. */
export function cargaBackoffRts(o: {
  pesoTop: number; repsTop: number; rpeTop: number; repsBackoff: number;
  paso: number; barra: number | null; rpeBackoff?: number;
}): number {
  const r2 = (v: number) => Math.round(v * 100) / 100;
  const minCarga = o.barra ?? o.paso;
  if (!o.pesoTop || o.pesoTop <= 0 || !o.repsTop || o.repsTop <= 0) return minCarga;
  const rirTop = Math.max(0, 10 - (o.rpeTop || 8.5)) + ((o.rpeTop || 8.5) < 10 ? SESGO_RPE : 0);
  const e1rm = o.pesoTop / pct1RmRts(o.repsTop + rirTop);
  const rirBo = 10 - (o.rpeBackoff ?? 8) + SESGO_RPE;     // RPE 8 (7 en dia suave)
  const crudo = e1rm * pct1RmRts(Math.max(1, o.repsBackoff) + rirBo);
  // acotar a un rango razonable respecto al Top Set (65 %..92 %) y nunca mayor que el Top Set
  const acotado = Math.min(o.pesoTop - (o.pesoTop > minCarga ? o.paso : 0), Math.max(o.pesoTop * 0.65, Math.min(o.pesoTop * 0.92, crudo)));
  return r2(Math.max(minCarga, Math.floor((acotado + 1e-6) / o.paso) * o.paso));
}

// ── Modo Emergencia por Tiempo (30 / 45 min) ─────────────────────────────────
export function sonAntagonistas(a: MuscleId[], b: MuscleId[]): boolean {
  const p1 = a[0];
  const p2 = b[0];
  if (!p1 || !p2 || p1 === p2) return false;
  const pares: Array<[MuscleId[], MuscleId[]]> = [
    [['pecho', 'hombros'], ['dorsales', 'trapecios']],
    [['biceps'], ['triceps']],
    [['cuadriceps'], ['isquios', 'gluteos']],
    [['pecho', 'dorsales', 'hombros', 'biceps', 'triceps'], ['gemelos', 'abdomen']]
  ];
  return pares.some(([g1, g2]) => (g1.includes(p1) && g2.includes(p2)) || (g1.includes(p2) && g2.includes(p1)));
}
