/**
 * "¿Cómo se hace?": el movimiento y tres pasos cortos por ejercicio, para quien nunca ha ido al gym.
 * Solo sale en los planes suaves (python-engine/cuidados.py). Los archivos estan en public/guia/.
 */
export interface Guia {
  /** Nombre del archivo en public/guia/. Con `mueve`, existe tambien <archivo>-fija.webp para la pausa. */
  archivo: string;
  tipo: 'video' | 'foto' | 'dibujo';
  ajusta: string;
  haz: string;
  siente: string;
  no: string;
}
const g = (archivo: string, tipo: Guia['tipo'], ajusta: string, haz: string, siente: string, no: string): Guia => ({ archivo, tipo, ajusta, haz, siente, no });

export const GUIAS: Record<string, Guia> = {
  'Prensa de Piernas 45 grados': g('prensa', 'video',
    'Espalda y cadera pegadas al respaldo. Pies al centro de la plataforma, separados como tus hombros.',
    'Quita los seguros. Baja contando 3 y empuja con los talones soltando el aire. Al terminar, pon los seguros.',
    'El frente de los muslos y los glúteos.',
    'No bajes tanto que la cadera se despegue, ni estires de golpe las rodillas.'),
  'Press Pecho en Maquina': g('pecho', 'foto',
    'Sube o baja el asiento hasta que las manijas queden a la altura de tu pecho.',
    'Empuja al frente soltando el aire y regresa contando 3.',
    'El pecho y la parte de atrás de los brazos.',
    'No subas los hombros a las orejas ni despegues la espalda.'),
  'Remo en Maquina Martillo': g('remo', 'video',
    'Pecho apoyado en el cojín y pies firmes. Alcanza las manijas sin estirarte de más.',
    'Jala los codos hacia atrás soltando el aire, junta los omóplatos y regresa lento.',
    'La espalda alta, entre los omóplatos.',
    'No te eches hacia atrás para jalar: si lo necesitas, baja el peso.'),
  'Curl de Isquios Sentado (Maquina)': g('isquios', 'video',
    'Espalda en el respaldo, rodillas justo donde gira la máquina y el rodillo arriba de los talones.',
    'Lleva los talones hacia abajo y atrás. Regresa contando 3.',
    'La parte de atrás de los muslos.',
    'No des tirones. Si sientes corriente o adormecimiento en la pierna, para.'),
  'Abduccion de Cadera en Maquina': g('abduccion', 'video',
    'Siéntate hasta atrás, con los cojines por fuera de las rodillas.',
    'Abre las piernas despacio, pausa 1 segundo y regresa lento.',
    'El costado de los glúteos.',
    'No te impulses con el cuerpo ni dejes que las pesas choquen.'),
  'Aduccion de Cadera en Maquina': g('aduccion', 'video',
    'Siéntate hasta atrás, con los cojines por dentro de las rodillas. Empieza con poca apertura.',
    'Junta las piernas despacio y regresa lento.',
    'La parte de adentro de los muslos.',
    'No abras de más al regresar: solo hasta donde sea cómodo.'),
  'Extension Triceps Polea Cuerda': g('triceps', 'video',
    'Polea arriba con la cuerda. Un paso atrás y rodillas suaves.',
    'Con los codos pegados al cuerpo, baja la cuerda soltando el aire. Regresa lento.',
    'La parte de atrás de los brazos.',
    'No separes los codos ni te cuelgues de la cuerda con el cuerpo.'),
  'Pallof Press en Polea': g('pallof', 'dibujo',
    'Polea a la altura del pecho. Ponte de lado, con los pies separados y la manija en el pecho.',
    'Estira los brazos al frente soltando el aire, aguanta 2 segundos y regresa. Luego el otro lado.',
    'El abdomen, evitando que el cable te gire.',
    'No gires la cadera ni los hombros. No aguantes el aire.'),
  'Jalon Agarre Neutro': g('jalon', 'video',
    'Ajusta el cojín sobre los muslos. Toma las manijas con las palmas viéndose.',
    'Baja las manijas al pecho llevando los codos a los costados. Sube contando 3.',
    'La espalda, a los lados.',
    'No jales detrás de la nuca ni te balancees.'),
  'Press Hombro en Maquina': g('hombro', 'video',
    'Asiento a una altura en la que las manijas queden junto a tus hombros. Espalda en el respaldo.',
    'Empuja hacia arriba soltando el aire y baja contando 3.',
    'Los hombros.',
    'No arquees la espalda ni trabes los codos arriba.'),
  'Patada de Gluteo en Maquina': g('gluteo', 'dibujo',
    'Pecho apoyado en el cojín, manos en las manijas y un pie en la plataforma.',
    'Empuja el talón hacia atrás soltando el aire y regresa lento. Termina una pierna y sigue con la otra.',
    'El glúteo de la pierna que empuja.',
    'No arquees la espalda para llegar más lejos.'),
  'Elevaciones de Pantorrilla Sentado': g('pantorrilla', 'video',
    'La punta de los pies en la plataforma y el cojín sobre los muslos.',
    'Sube los talones, pausa 1 segundo y baja lento.',
    'Las pantorrillas.',
    'No rebotes abajo.'),
  'Pec Deck Invertido': g('pecdeck', 'video',
    'Siéntate viendo hacia la máquina, con el pecho apoyado y las manijas a la altura de los hombros.',
    'Abre los brazos con los codos suaves y regresa lento.',
    'Atrás de los hombros y la espalda alta.',
    'No subas los hombros a las orejas. Aquí va poco peso.'),
  'Curl Polea Baja Cuerda': g('curl', 'video',
    'Polea abajo con la cuerda. De pie, rodillas suaves y codos junto al cuerpo.',
    'Dobla los brazos subiendo la cuerda y baja lento.',
    'El frente de los brazos.',
    'No te columpies ni adelantes los codos.'),
  'Elevaciones Laterales en Maquina': g('laterales', 'video',
    'Ajusta el asiento para que los cojines queden sobre tus brazos, con los codos doblados.',
    'Sube los codos hacia los lados hasta la altura del hombro y baja lento.',
    'El costado de los hombros.',
    'No encojas el cuello ni subas más arriba del hombro.'),
  'Bicicleta Estatica': g('bici', 'foto',
    'Asiento alto: abajo, tu rodilla queda casi estirada. Poca resistencia.',
    'Pedalea a un ritmo en el que puedas platicar. Los últimos 3 minutos, más lento.',
    'Que respiras más rápido, pero sin ahogarte.',
    'No pares de golpe ni te encorves sobre el manubrio.'),
  'Caminata en Banda': g('caminadora', 'foto',
    'Párate en los lados, pon la velocidad más baja y sujeta el seguro a tu ropa.',
    'Camina erguida, viendo al frente. Sube la velocidad poco a poco. Los últimos 3 minutos, más lento.',
    'Un ritmo en el que puedas platicar.',
    'No te bajes con la banda andando ni te cuelgues de las manijas.')
};

export const guiaDe = (ejercicio: string): Guia | null => GUIAS[ejercicio] ?? null;
export const imagenDe = (x: Guia, quieta = false): string =>
  `guia/${x.archivo}${quieta && (x.tipo === 'video' || x.archivo === 'pecho') ? '-fija' : ''}.${x.tipo === 'dibujo' ? 'svg' : 'webp'}`;

/** Se bajan al abrir la rutina: en el gym a veces no hay señal. */
export function precargarGuias(ejercicios: string[]): void {
  for (const e of ejercicios) {
    const x = guiaDe(e);
    if (x) new Image().src = imagenDe(x);
  }
}
