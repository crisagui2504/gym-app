import { CommonModule } from '@angular/common';
import { Component, HostListener, OnDestroy, OnInit, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { forkJoin, map, retry } from 'rxjs';
import { EjercicioPlan, FeedbackItem, RutinaApiService, SerieHistorial, SeriePayload } from './rutina-api.service';
import { MuscleMapComponent } from './muscle-map.component';
import { AcentosPipe } from './acentos';
import * as almacen from './almacen';
import { GuiaComponent } from './guia.component';
import { DiaInicio, InicioComponent } from './inicio.component';
import { PerfilComponent } from './perfil.component';
import { RitmoComponent } from './ritmo.component';
import { precargarGuias } from './guia-ejercicio';
import { DemoApiService, ES_DEMO, entrarDemo, salirDemo } from './demo';
import { NutricionService } from './nutricion';
import { UltimaImportacion, leerExportSalud, resumenCorto } from './salud';
import { CronometroComponent } from './cronometro.component';
import { PlanCardio, planCardio } from './intervalos';
import { CambioFila, FilaPlan, acomodarAccesorios, cambiosContra, estorbaLugar, planOriginal, textoAjustes } from './accesorios';
import { Carga as CargaMuscular, acomodar, avisosDelDia, cargaDeSesion } from './semana-plan';
import { horarioValido } from './horario';
import { DESCANSO_PAR_SEG, admiteTramos, esPesoCorporal, pesoSuave, sesionCorta, tecnicaSuave, textoTramos } from './sesion-hoy';
import { environment } from '../environments/environment';
import {
  ajusteIntraSesion,
  Alternativa,
  barraDe,
  Calentamiento,
  Carga,
  discosPorLado,
  MUSCLE_LABEL,
  MuscleId,
  Tecnica,
  alternativasDe,
  calentamientoDe,
  cargaBackoffRts,
  descansoPorTecnica,
  CARITAS,
  caritaDe,
  conCaritas,
  esSuave,
  explicacionTecnica,
  fatigaMuscular,
  fechaLocal,
  Medida,
  medidaDe,
  musculosDe,
  norm,
  nSeriesDe,
  pasoCarga,
  esLiga,
  COLORES_LIGA,
  LIGAS_LB,
  partesNombre,
  textoSobre,
  tubosDe,
  textoTubos,
  Tubos,
  RPE_INFO,
  rpeMaxDe,
  rpeObjetivoDe,
  rpeSignificado,
  seriesAproximacion,
  textoDiscos
} from './entreno-data';

interface SerieVM {
  planId: number;        // fila del plan a la que pertenece esta serie
  numeroSerie: number;   // indice dentro de su fila (1-based)
  tecnica: string | null;
  etiqueta: string;      // "Top Set", "Back-off", "Al fallo (AMRAP)", "Serie N"
  alFallo: boolean;
  descanso: number;      // segundos de descanso de esta serie
  repsObjetivo: string;  // "6-8" para mostrar de guia
  reps: number;
  peso: number;
  rpe: number;
  hecho: boolean;
  abierta: boolean;      // desplegada a mano para editarla (si no, solo la activa lo esta)
  repsMin: number | null;
  repsMax: number | null;
  manual: boolean;       // el usuario toco el peso: la autorregulacion ya no lo cambia
  tramos: number[];      // Rest-Pause / Drop Set: reps de los tramos DESPUES del primero
  /** Como venia en el plan (para deshacer el dia suave); null si no se ha suavizado. */
  antesDeSuave: { peso: number; tecnica: string | null; etiqueta: string; alFallo: boolean; repsObjetivo: string } | null;
}

type EntrenoPendiente = { fecha: string; items: SeriePayload[] };
type FeedbackPendiente = { fecha: string; items: FeedbackItem[] };

/** Foto del entreno EN CURSO (lo que ya marcaste antes de pulsar Guardar). */
interface EnCurso {
  fecha: string;
  sesion: number;
  cards: Array<{
    plan: number;            // planId de la primera serie: identifica la tarjeta
    ejercicio: string;       // puede ser una alternativa elegida en el gym
    miNota: string;
    series: Array<{ planId: number; numeroSerie: number; peso: number; reps: number; rpe: number; hecho: boolean; manual: boolean;
      tramos?: number[]; antes?: SerieVM['antesDeSuave'] }>;
  }>;
}

/** Resumen que se muestra al guardar el entreno. */
interface Resumen {
  series: number;
  volumen: number;              // kg x reps de las series hechas (sin las asistidas)
  minutos: number | null;
  prs: string[];
  cambioVolumen: number | null; // vs la ultima vez de ESOS ejercicios (fraccion: 0.08 = +8%)
  comparando: boolean;          // esperando el historial del servidor
  sinConexion: boolean;
  ejercicios: Array<{ nombre: string; volumen: number; e1rm: number; cambioE1rm: number | null; cambioVolumen: number | null }>;
}

interface EjercicioVM {
  ejercicio: string;
  nombre_dia: string;
  bloque: string | null;
  medida: Medida;        // que campos/unidades mostrar (se adapta al ejercicio)
  musculos: MuscleId[];
  tecnicas: string[];    // tecnicas distintas (para los chips)
  series: SerieVM[];     // todas las series del ejercicio, juntas
  mostrarAlt: boolean;
  alternativas: Alternativa[];
  barra: number | null;  // kg de la barra si se carga con discos (calculadora); null si no
  notasMotor: string[];  // lo que explica el motor (de donde sale el peso, por que no subio...)
  verNotas: boolean;     // notas del motor desplegadas
  miNota: string;        // nota propia ("asiento en 4"): se guarda y reaparece la proxima vez
  aviso: { texto: string; sube: boolean } | null; // ajuste automatico de las series siguientes
  /** Modo 30/45 min: con quien va en superserie, y si va primero (pasa al otro sin descansar). */
  pareja: { nombre: string; primero: boolean } | null;
  /** Abierta o cerrada a mano; null = solo la que toca (y su pareja de superserie). */
  abierto: boolean | null;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, MuscleMapComponent, AcentosPipe, CronometroComponent, GuiaComponent, InicioComponent, PerfilComponent, RitmoComponent],
  templateUrl: './app.component.html'
})
export class AppComponent implements OnInit, OnDestroy {
  private readonly api = inject(RutinaApiService);
  private readonly nutricion = inject(NutricionService);

  readonly cargando = signal(true);
  readonly guardando = signal(false);
  readonly mensaje = signal('');
  // Blindaje del guardado: cola offline + no duplicar el envio del dia
  readonly pendientes = signal(0);
  readonly reintentando = signal(false);
  readonly yaGuardadoHoy = signal(false);
  /** Series que se mandaron en el ultimo guardado de hoy: si marcas mas despues,
   *  el boton pasa a "Actualizar entreno (+N)" (reemplaza, no duplica). */
  readonly seriesGuardadas = signal(0);
  readonly porActualizar = computed(() =>
    this.yaGuardadoHoy() ? Math.max(0, this.progreso().hechas - this.seriesGuardadas()) : 0);
  /** Ventana "¿terminar y guardar?" (antes un toque sin querer guardaba a la mitad). */
  readonly confirmarGuardado = signal(false);
  readonly modoOffline = signal(false);
  private readonly onOnline = () => {
    void this.nutricion.reenviarPendiente();
    this.reenviarPendientes();
    this.reenviarFeedback();
    this.sincronizarHorario();
  };
  readonly fecha = fechaLocal();
  readonly nombreDia = signal('Rutina de hoy');
  readonly ejercicios = signal<EjercicioVM[]>([]);
  readonly rpeValores = [5, 6, 7, 8, 9, 10];
  readonly caritas = CARITAS;
  readonly caritaDe = caritaDe;
  /** Plan suave: con la guia "¿Cómo se hace?" en cada ejercicio. */
  readonly planSuave = computed(() => esSuave(this.nombreDia()));
  readonly etiquetas = MUSCLE_LABEL;

  // ----- Secciones de la app -----
  /** Hoy, Entreno (sin barra de secciones, para no distraer), Semana y Perfil. La comida es Nutri. */
  readonly vista = signal<'hoy' | 'entreno' | 'semana' | 'perfil'>('hoy');
  readonly saludo = ((h) => (h < 12 ? 'Buenos días' : h < 19 ? 'Buenas tardes' : 'Buenas noches'))(new Date().getHours());
  readonly tituloVista = computed(() => ({ hoy: this.fechaLarga, entreno: '', semana: 'Mi semana', perfil: 'Perfil' })[this.vista()]);
  private readonly fechaLarga = ((t) => t[0].toUpperCase() + t.slice(1))(new Date().toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric' }));
  readonly tituloDia = computed(() => this.sinSuave(this.nombreDia()));
  readonly diasInicio = computed<DiaInicio[]>(() => this.semana().map((d) => ({
    letra: 'LMMJVSD'[d.cal - 1], hoy: d.hoy, pasado: d.pasado,
    tipo: d.descanso ? 'descanso' : d.deporte ? 'deporte' : /cardio/i.test(d.nombre) ? 'cardio' : 'pesas'
  })));
  sinSuave(nombre: string): string {
    return nombre.replace(/\s*\(Suave\)/i, '');
  }
  /** Lo que dura la sesion, con la misma cuenta que el motor. */
  readonly minutosPlan = computed(() => {
    const es = this.ejercicios();
    if (es[0]?.medida.cardio) return es.reduce((s, e) => s + (Number(e.series[0]?.reps) || 0), 0);
    return Math.round((6 + es.reduce((s, e) => s + 1 + e.series.reduce((x, r) => x + 45 + (r.descanso || 0), 0) / 60, 0)) / 5) * 5;
  });

  // ----- Un ejercicio a la vez -----
  readonly modoPaso = signal(false);
  readonly paso = signal(-1);
  readonly ritmo = signal<{ ej: EjercicioVM; s: SerieVM } | null>(null);

  /** En modo paso a paso solo se ve el que toca (y su pareja, si es superserie). */
  enEstePaso(ej: EjercicioVM, n: number): boolean {
    if (!this.modoPaso() || n === this.paso()) return true;
    const este = this.ejercicios().at(this.paso());
    if (this.paso() < 0) return false;
    return !!este?.pareja && (este.pareja.nombre === ej.ejercicio || ej.pareja?.nombre === este.ejercicio);
  }

  enPrimerPaso(): boolean {
    return !this.modoPaso() || this.paso() === -1;
  }

  /** La guia de ritmo es para repeticiones con pausa: en plan suave siempre, y en los demas si van paso a paso. */
  conRitmo(ej: EjercicioVM): boolean {
    return ej.medida.rpe && ej.medida.cuenta?.unidad === 'reps' && (this.conCaras(ej) || this.modoPaso());
  }

  /** Cada seccion deja su huella para que el gesto de "atras" del telefono regrese a Hoy en vez de cerrar la app. */
  irA(v: 'hoy' | 'entreno' | 'semana' | 'perfil'): void {
    if (v === this.vista()) return this.arriba();
    if (v === 'hoy' && history.state?.seccion) return history.back();
    if (v !== 'hoy') history[history.state?.seccion ? 'replaceState' : 'pushState']({ seccion: v }, '');
    this.mostrar(v);
  }

  @HostListener('window:popstate')
  alRegresar(): void {
    this.ritmo.set(null);
    this.mostrar(history.state?.seccion ?? 'hoy');
  }

  private mostrar(v: 'hoy' | 'entreno' | 'semana' | 'perfil'): void {
    this.vista.set(v);
    this.mostrarSemana.set(v === 'semana');
    if (v === 'semana') this.abrirSemana();
    if (v === 'perfil') this.abrirHistorial();
    if (v === 'entreno') this.irAlPaso(this.pasoPendiente());
    this.arriba();
  }

  private arriba(): void {
    setTimeout(() => this.desplazador().scrollTo({ top: 0 }));
  }

  /** -1 = antes de empezar: como te sientes y el calentamiento. */
  private pasoPendiente(): number {
    if (this.progreso().hechas === 0) return -1;
    const i = this.ejercicios().findIndex((e) => !this.ejercicioHecho(e));
    return i < 0 ? Math.max(0, this.ejercicios().length - 1) : i;
  }

  irAlPaso(i: number): void {
    this.paso.set(Math.max(-1, Math.min(this.ejercicios().length - 1, i)));
    this.arriba();
  }

  alternarPaso(): void {
    this.modoPaso.update((x) => !x);
    localStorage.setItem('modo-paso', this.modoPaso() ? '1' : '0');
  }

  /** La serie que toca en el paso que se ve (primero la de la tarjeta, luego la de su pareja). */
  serieDelPaso(): { ej: EjercicioVM; s: SerieVM } | null {
    if (this.paso() < 0) return null;
    const vistos = this.ejercicios().filter((e, i) => this.enEstePaso(e, i));
    // en superserie se alterna: va la que lleva menos series hechas
    const ej = vistos.filter((e) => this.serieActiva(e)).sort((a, b) => a.series.filter((s) => s.hecho).length - b.series.filter((s) => s.hecho).length)[0];
    const s = ej && this.serieActiva(ej);
    return s ? { ej, s } : null;
  }

  siguientePendiente(): number {
    const i = this.ejercicios().findIndex((e, k) => k > this.paso() && !this.ejercicioHecho(e));
    return i < 0 ? this.pasoPendiente() : i;
  }

  readonly cierre = signal<{ ej: EjercicioVM; s: SerieVM } | null>(null);

  /** Con caritas y paso a paso, antes de la palomita se pregunta como salio. */
  marcar(ej: EjercicioVM, s: SerieVM): void {
    if (!s.hecho && this.modoPaso() && this.conCaras(ej) && ej.medida.rpe) this.cierre.set({ ej, s });
    else this.toggleSerie(ej, s);
  }

  cerrarSerie(rpe: number): void {
    const x = this.cierre();
    this.cierre.set(null);
    if (!x) return;
    this.setRpe(x.s, rpe);
    this.toggleSerie(x.ej, x.s);
  }

  /** La guia conto las repeticiones: quedan puestas y se cierra la serie. */
  ritmoListo(reps: number): void {
    const r = this.ritmo();
    this.ritmo.set(null);
    if (!r) return;
    if (reps > 0) r.s.reps = reps;
    this.guardarEnCurso();
    if (reps > 0) this.marcar(r.ej, r.s);
  }

  readonly tema = signal<'light' | 'dark'>('light');
  // Avisos push: 'on' suscrito, 'off' no, 'instalar' = iPhone sin instalar la app
  // (Safari solo da push a apps en la pantalla de inicio), 'no' = sin soporte.
  readonly avisos = signal<'on' | 'off' | 'instalar' | 'no'>('off');
  readonly cambiandoAvisos = signal(false);
  readonly racha = signal(0);
  readonly mostrarCalentamiento = signal(false);

  // Readiness: como llegas hoy -> modula el objetivo de RPE del dia
  readonly readiness = signal<'bien' | 'normal' | 'baja' | null>(null);
  readonly sueno = signal<1 | 2 | 3 | null>(null);   // 1 bien | 2 regular | 3 mal

  // ----- Encuesta de la sesion (el motor ajusta el volumen con esto) -----
  /** Musculos PRINCIPALES de hoy (el primero de cada ejercicio de pesas). */
  readonly musculosHoy = computed<MuscleId[]>(() => {
    const out: MuscleId[] = [];
    for (const e of this.ejercicios()) {
      const m = e.musculos[0];
      if (!e.medida.cardio && e.medida.rpe && m && !out.includes(m)) out.push(m);
    }
    return out;
  });
  readonly agujetas = signal<Partial<Record<MuscleId, number>>>({});
  readonly mostrarEncuesta = signal(false);
  readonly resumen = signal<Resumen | null>(null);
  readonly encBombeo = signal<Partial<Record<MuscleId, number>>>({});
  readonly encCarga = signal<Partial<Record<MuscleId, number>>>({});
  readonly encDolor = signal<string[]>([]);
  readonly opcionesAgujetas = [
    { v: 1, t: 'Nada' }, { v: 2, t: 'Un poco' }, { v: 3, t: 'Todavía duele' }
  ];
  readonly opcionesBombeo = [{ v: 1, t: 'Poco' }, { v: 2, t: 'Bueno' }, { v: 3, t: 'Brutal' }];
  readonly opcionesCarga = [{ v: 1, t: 'Fácil' }, { v: 2, t: 'Justa' }, { v: 3, t: 'Demasiado' }];

  // Mapa de recuperacion (dias de descanso y de deporte)
  readonly recuperacion = signal<{
    niveles: Partial<Record<MuscleId, number>>;
    cargados: string[];
    medios: string[];
    listos: string[];
  } | null>(null);

  // ----- Modo demo (oculto: 5 toques al logo) -----
  readonly esDemo = ES_DEMO;
  readonly demo = ES_DEMO ? inject(DemoApiService) : null;
  readonly diaDemo = signal(((new Date().getDay() + 6) % 7) + 1);
  private toquesLogo: number[] = [];

  /** 5 toques al logo en menos de 3 s abren la demo (o la cierran si ya estas dentro). */
  tocarLogo(): void {
    const ahora = Date.now();
    this.toquesLogo = [...this.toquesLogo.filter((t) => ahora - t < 3000), ahora];
    if (this.toquesLogo.length >= 5) {
      this.toquesLogo = [];
      if (this.esDemo) salirDemo();
      else entrarDemo();
    }
  }

  verDiaDemo(dia: number): void {
    this.diaDemo.set(dia);
    this.mostrarSemana.set(false);
    this.cargarSesion(dia);
  }

  /** Otra semana del mesociclo (S1..S5) u otro tipo de entreno: el motor lo genera. */
  cambiarDemo(cambio: { enfoque?: string; split?: string; duracion?: number; semana?: number }): void {
    this.demo?.cambiar(cambio);
    this.semanaLeida.hora = 0;
    this.verDiaDemo(this.diaDemo());
  }

  salirDemo(): void {
    salirDemo();
  }

  // "Usar siempre": reemplazo (normalizado) -> ejercicio original del plan
  readonly preferencias = signal<Record<string, string>>({});

  // Ultima nota propia por ejercicio (clave normalizada). Cacheada en el
  // telefono para que aparezca tambien sin conexion.
  private notasUsuario: Record<string, string> = {};

  // Historial (ultimas sesiones, desde el servidor)
  readonly mostrarHistorial = signal(false);
  readonly cargandoHistorial = signal(false);
  readonly historial = signal<Array<{ fecha: string; items: Array<{ ejercicio: string; mejor: string }> }>>([]);

  // ----- Reprogramar la semana (mover dias; lo demas se acomoda por recuperacion) -----
  readonly diasLabel = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'];
  private readonly diasLargo = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'];
  readonly mostrarSemana = signal(false);
  readonly cargandoSemana = signal(false);
  readonly semana = signal<{ cal: number; sesion: number; nombre: string; descanso: boolean; deporte: boolean; hoy: boolean;
                             pasado: boolean; aviso: string; nota: string }[]>([]);
  /** Dia que elegiste mover (esperando a que toques a donde va). */
  readonly moviendo = signal<number | null>(null);
  private nombresSesion: string[] = [];
  private bloquesSesion: string[] = [];
  /** Series por musculo de cada sesion del plan (para acomodar por recuperacion). */
  private cargasSesion: CargaMuscular[] = [];
  /** El plan de cada sesion, y como puso el motor los accesorios que ya cambiaron de dia. */
  private filasSesion: FilaPlan[][] = [];
  private originales: FilaPlan[] = [];
  /** Cuando se leyo (y de que semana): la app se queda abierta dias en el telefono. */
  private semanaLeida = { semana: '', hora: 0 };
  readonly esDiaDescanso = computed(() => /descanso/i.test(this.nombreDia()));
  /** Dia de DEPORTE (basquet, futbol...): no es gym ni descanso. Se detecta por
   *  el bloque, no por el nombre — el nombre lo pone el usuario en su config.
   *  Sin esto se dibujaba una tarjeta de ejercicio con 1 serie a 0 kg y slider
   *  de RPE pidiendo registrar una serie de basquet (nSeriesDe(0) devuelve 1). */
  readonly esDiaDeporte = computed(() => {
    const e = this.ejercicios();
    return e.length > 0 && e.every((x) => /deporte/i.test(x.bloque || ''));
  });
  readonly calentamiento = computed<Calentamiento>(() => calentamientoDe(this.nombreDia(), this.enCasa()));
  readonly aproximacion = computed<{ ejercicio: string; barra: number | null; series: ReturnType<typeof seriesAproximacion> } | null>(() => {
    // en un dia de cardio no hay nada pesado que aproximar (salia una rampa para el crunch), y en un
    // plan suave tampoco: su calentamiento ya trae una vuelta casi sin peso
    const primero = this.ejercicios()[0];
    if (primero?.medida.cardio || primero?.tecnicas.some(esSuave)) return null;
    // la rampa es para el Top Set del dia (el peso mas alto puede ser el de una polea)
    const conTop = this.ejercicios().filter((e) => e.tecnicas.some((x) => /top set/i.test(x)) && !this.esAsistida(e));
    let mejor: EjercicioVM | null = null;
    let maxPeso = 0;
    for (const e of conTop.length ? conTop : this.ejercicios()) {
      const p = e.series[0]?.peso ?? 0;
      if (p > maxPeso) {
        maxPeso = p;
        mejor = e;
      }
    }
    if (!mejor || maxPeso < 10) return null;
    const series = seriesAproximacion(maxPeso, esLiga(mejor.ejercicio));
    return series.length ? { ejercicio: mejor.ejercicio, barra: mejor.barra, series } : null;
  });

  readonly tecnicaActiva = signal<Tecnica | null>(null);

  // Progreso de la sesion (series completadas / totales) para la barra superior
  readonly progreso = signal<{ hechas: number; total: number; pct: number }>({ hechas: 0, total: 0, pct: 0 });

  private recalcularProgreso(): void {
    let hechas = 0;
    let total = 0;
    for (const e of this.ejercicios()) {
      for (const s of e.series) {
        total++;
        if (s.hecho) hechas++;
      }
    }
    this.progreso.set({ hechas, total, pct: total ? Math.round((hechas / total) * 100) : 0 });
  }

  // Cronometro de descanso
  readonly tmrActivo = signal(false);
  readonly tmrSeg = signal(0);
  readonly tmrTotal = signal(0);
  readonly tmrNombre = signal('');
  readonly tmrTexto = computed(() => {
    const s = this.tmrSeg();
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${m}:${r.toString().padStart(2, '0')}`;
  });
  readonly tmrPct = computed(() => (this.tmrTotal() ? (this.tmrSeg() / this.tmrTotal()) * 100 : 0));
  private intervalo: ReturnType<typeof setInterval> | null = null;

  // Pantalla siempre encendida mientras hay un entreno en curso (Screen Wake
  // Lock). Sin esto el telefono se bloquea entre series y hay que desbloquearlo
  // para marcar cada una. iPhone: funciona con la app instalada desde iOS 18.4+.
  private wakeLock: WakeLockSentinel | null = null;
  readonly pantallaFija = signal(false);
  private finAt = 0;            // timestamp (ms) en que termina el descanso
  private alarmaSonada = false;
  // recalcula al volver a la app (el setInterval se frena en segundo plano)
  // Colas de envio pendiente: en memoria y persistidas en IndexedDB (almacen.ts)
  private cola: EntrenoPendiente[] = [];
  private colaFb: FeedbackPendiente[] = [];
  private sesionMostrada = 0;
  private guardadoEnCursoProgramado: ReturnType<typeof setTimeout> | null = null;
  private readonly onSalir = () => this.guardarEnCurso(true);

  // ----- iPhone (iOS 26): barra inferior "flotando" tras cerrar el teclado -----
  // Regresion de WebKit: al cerrar el teclado (al escribir un peso) iOS deja el
  // viewport encogido / desplazado y los position:fixed de abajo (barra de
  // acciones, cronometro) quedan a media pantalla. Apple no lo ha arreglado
  // (developer.apple.com/forums/thread/800125).
  // Remedio 1 (el de fondo): con la app instalada el que se desplaza es el body y
  // no la pagina (html.app-inicio en styles.css). La pagina nunca se mueve, asi
  // que iOS no tiene un viewport "corrido" con el que descolocar la barra; en
  // las capturas del 2026-11-25 la barra se iba con el contenido, anclada donde
  // estaba el teclado.
  // Remedio 2 (red de seguridad): forzar que WebKit vuelva a medir el viewport
  // ocultando y mostrando la raiz de la app, tambien cuando la barra quedo fuera
  // de su sitio aunque las medidas del viewport ya digan que todo esta bien.
  private alturaMax = window.innerHeight;
  private reparoProgramado: ReturnType<typeof setTimeout> | null = null;
  private revisionScroll: ReturnType<typeof setTimeout> | null = null;
  private readonly onResizeVentana = () => {
    if (window.innerHeight > this.alturaMax) this.alturaMax = window.innerHeight;
  };
  private readonly onFocoEntra = (e: FocusEvent) => {
    if (this.esCampo(e.target)) document.body.classList.add('teclado');
  };
  private readonly onFocoSale = (e: FocusEvent) => {
    if (!this.esCampo(e.target)) return;
    setTimeout(() => {
      if (this.esCampo(document.activeElement)) return; // paso a otro campo: el teclado sigue
      document.body.classList.remove('teclado');
      this.repararViewport();
      // el teclado tarda ~300 ms en bajar: segunda pasada con el viewport ya quieto
      setTimeout(() => this.repararViewport(), 450);
    }, 150);
  };
  /** El visual viewport quedo corrido sin un campo con foco: tambien se repara. */
  private readonly onViewport = () => {
    if (this.esCampo(document.activeElement)) return;
    if (this.reparoProgramado) clearTimeout(this.reparoProgramado);
    this.reparoProgramado = setTimeout(() => this.repararViewport(), 250);
  };
  /** Al terminar de desplazar se revisa que la barra siga pegada abajo
   *  (como mucho un reparo cada 1.5 s, para no parpadear si no se deja). */
  private readonly onScrollCuerpo = () => {
    if (this.revisionScroll) clearTimeout(this.revisionScroll);
    this.revisionScroll = setTimeout(() => {
      if (Date.now() - this.ultimoReparo > 1500 && this.barraFuera()) this.repararViewport();
    }, 200);
  };
  private ultimoReparo = 0;

  /** Campo que abre el teclado (un selector de archivo o un slider no lo abren). */
  private esCampo(t: EventTarget | null): boolean {
    return (t instanceof HTMLInputElement && !/^(file|checkbox|radio|range|button|submit|color)$/.test(t.type))
      || t instanceof HTMLTextAreaElement;
  }

  /** Lo que se desplaza: el body en la app instalada, la pagina en el navegador. */
  private desplazador(): Element {
    return document.documentElement.classList.contains('app-inicio')
      ? document.body
      : (document.scrollingElement ?? document.documentElement);
  }

  /** ¿La barra de abajo quedo despegada del borde inferior de la pantalla? */
  private barraFuera(): boolean {
    const barra = document.querySelector('.actionbar');
    if (!barra || document.body.classList.contains('teclado')) return false;
    const r = barra.getBoundingClientRect();
    return r.height > 0 && Math.abs(r.bottom - window.innerHeight) > 2;
  }

  private repararViewport(): void {
    if (this.esCampo(document.activeElement)) return;
    const vv = window.visualViewport;
    const encogido = this.alturaMax - window.innerHeight > 4;
    const corrido = !!vv && vv.offsetTop > 1;
    const inicio = document.documentElement.classList.contains('app-inicio');
    // con el body como desplazador la pagina debe quedarse en 0 siempre
    const paginaMovida = inicio && (window.scrollY !== 0 || window.scrollX !== 0);
    if (!encogido && !corrido && !paginaMovida && !this.barraFuera()) return;
    this.ultimoReparo = Date.now();
    const sc = this.desplazador();
    const y = sc.scrollTop;
    const raiz = document.querySelector('app-root') as HTMLElement | null;
    if (raiz) {
      raiz.style.display = 'none';
      void raiz.offsetHeight; // reflujo sincrono: WebKit vuelve a medir el viewport
      raiz.style.display = '';
    }
    if (inicio) window.scrollTo(0, 0);
    sc.scrollTop = y;
  }

  // ----- Actualizar la app (instalada en inicio no tiene boton de recargar) -----
  // iOS no recarga una app de inicio al volver a ella: la "reanuda". Por eso:
  //  1) jalar hacia abajo desde arriba recarga (solo instalada; en Safari ya existe),
  //     con un tiron largo (~140 px de dedo) para que no pase por accidente;
  //  2) al volver a la app se revisa si hay version nueva y sale un aviso chico.
  readonly jalando = signal(0);              // px que baja el indicador (con resistencia)
  readonly actualizando = signal(false);
  readonly versionNueva = signal(false);
  readonly UMBRAL_JALAR = 70;
  private readonly instalada = typeof window !== 'undefined'
    && (window.matchMedia?.('(display-mode: standalone)').matches || (navigator as { standalone?: boolean }).standalone === true);
  private inicioJalon: { x: number; y: number } | null = null;
  private ultimaRevision = 0;

  private readonly onTouchStart = (e: TouchEvent) => {
    this.inicioJalon = null;
    if (!this.instalada || this.actualizando() || e.touches.length !== 1 || this.desplazador().scrollTop > 0) return;
    const t = e.target instanceof Element ? e.target : null;
    // ni en campos, ni en sliders, ni dentro de una ventana (encuesta, resumen...)
    if (t?.closest('input, textarea, select, [contenteditable], .enc-modal, .res-modal, [role="dialog"]')) return;
    this.inicioJalon = { x: e.touches[0].clientX, y: e.touches[0].clientY };
  };

  private readonly onTouchMove = (e: TouchEvent) => {
    if (!this.inicioJalon) return;
    const dy = e.touches[0].clientY - this.inicioJalon.y;
    const dx = Math.abs(e.touches[0].clientX - this.inicioJalon.x);
    if (dy <= 0 || dx > dy || this.desplazador().scrollTop > 0) {
      this.inicioJalon = null;
      this.jalando.set(0);
      return;
    }
    this.jalando.set(Math.min(dy * 0.5, 90));
  };

  private readonly onTouchEnd = () => {
    if (!this.inicioJalon) return;
    this.inicioJalon = null;
    if (this.jalando() >= this.UMBRAL_JALAR) this.actualizarApp();
    else this.jalando.set(0);
  };

  /** Recarga con la version mas nueva (el entreno en curso se guarda antes y se restaura). */
  async actualizarApp(): Promise<void> {
    if (this.actualizando()) return;
    this.actualizando.set(true);
    this.guardarEnCurso(true);
    try {
      const reg = await navigator.serviceWorker?.getRegistration();
      await reg?.update();
    } catch {
      /* sin red o sin service worker: igual se recarga */
    }
    location.reload();
  }

  /** ¿El servidor ya tiene otra version? Compara el bundle cargado con el de index.html. */
  private async revisarVersion(): Promise<void> {
    if (Date.now() - this.ultimaRevision < 60_000) return;
    this.ultimaRevision = Date.now();
    const actual = [...document.scripts].map((s) => s.src.match(/main-[A-Za-z0-9]+\.js/)?.[0]).find(Boolean);
    if (!actual) return;                                   // ng serve: sin hash, nada que comparar
    try {
      const html = await fetch('index.html', { cache: 'no-store', credentials: 'include' }).then((r) => r.text());
      const servidor = html.match(/main-[A-Za-z0-9]+\.js/)?.[0];
      // si InfinityFree contesta con su pagina antibot no hay main-*.js: no se avisa
      if (servidor && servidor !== actual) this.versionNueva.set(true);
    } catch {
      /* sin red */
    }
  }

  private readonly onVisibilidad = () => {
    if (document.hidden) {
      // el sistema puede matar la app en segundo plano: se guarda YA
      this.guardarEnCurso(true);
      return;
    }
    void this.revisarVersion();
    if (this.finAt > 0) this.tick();
    // el sistema suelta el wake lock al salir de la app: se vuelve a pedir
    if (this.entrenoEnCurso()) this.fijarPantalla();
  };

  ngOnInit(): void {
    // instalada en inicio: el body se desplaza, no la pagina (ver repararViewport)
    if (this.instalada) document.documentElement.classList.add('app-inicio');
    const guardado = localStorage.getItem('apariencia');
    if (history.state?.seccion) history.replaceState(null, '');   // al recargar se empieza en Hoy
    this.aplicarTema(guardado === 'dark' ? 'dark' : 'light');
    this.cargarRacha();

    this.restaurarTimer();
    document.addEventListener('visibilitychange', this.onVisibilidad);
    window.addEventListener('touchstart', this.onTouchStart, { passive: true });
    window.addEventListener('touchmove', this.onTouchMove, { passive: true });
    window.addEventListener('touchend', this.onTouchEnd, { passive: true });
    window.addEventListener('touchcancel', this.onTouchEnd, { passive: true });
    setTimeout(() => void this.revisarVersion(), 5000);

    // readiness del dia (persiste si recargas la app en el gym)
    const ui = localStorage.getItem('readiness-ui-' + this.fecha);
    if (ui === '0' || ui === '1') this.readinessManual.set(ui === '1');
    const tm = Number(localStorage.getItem('tiempo-' + this.fecha));
    if (tm === 30 || tm === 45) this.tiempoHoy.set(tm);
    this.aproxHechas.set(this.leerAprox());
    const r = localStorage.getItem('readiness-' + this.fecha);
    if (r === 'bien' || r === 'normal' || r === 'baja') this.readiness.set(r);
    const sn = Number(localStorage.getItem('sueno-' + this.fecha));
    if (sn === 1 || sn === 2 || sn === 3) this.sueno.set(sn);
    try {
      this.agujetas.set(JSON.parse(localStorage.getItem('agujetas-' + this.fecha) ?? '{}'));
    } catch {
      /* noop */
    }

    // guardado blindado: colas en IndexedDB y reintento automatico
    this.yaGuardadoHoy.set(localStorage.getItem('ultimoGuardado') === this.fecha);
    const [fGuardado, nGuardado] = (localStorage.getItem('guardadoSeries') ?? '').split('|');
    this.seriesGuardadas.set(fGuardado === this.fecha ? Number(nGuardado) || 0 : 0);
    window.addEventListener('online', this.onOnline);
    window.addEventListener('pagehide', this.onSalir);
    window.addEventListener('resize', this.onResizeVentana);
    document.addEventListener('focusin', this.onFocoEntra);
    document.addEventListener('focusout', this.onFocoSale);
    window.visualViewport?.addEventListener('resize', this.onViewport);
    document.body.addEventListener('scroll', this.onScrollCuerpo, { passive: true });
    this.cargarColas().then(() => {
      this.reenviarPendientes();
      this.reenviarFeedback();
      void this.nutricion.reenviarPendiente();
    });

    this.cargarNotas();
    this.cargarPreferencias();
    this.cargarSesion(this.sesionDe(this.weekdayHoy()));
    this.sincronizarHorario();
    this.estadoAvisos();
    if (localStorage.getItem('inicio-' + this.fecha)) this.arrancarReloj();
  }

  // ----- Mapa de recuperacion -----
  /** En descanso / deporte: que musculos siguen cargados segun las series de los
   *  ultimos dias (y el partido de hoy o de ayer). Estimacion, no medicion. */
  private cargarRecuperacion(): void {
    this.recuperacion.set(null);
    if (!this.esDiaDescanso() && !this.esDiaDeporte()) return;
    const ayer = new Date();
    ayer.setDate(ayer.getDate() - 1);
    forkJoin([this.api.getHistorial(4), this.api.getRutinaHoy(ayer)]).subscribe({
      next: ([hist, rutAyer]) => {
        const series = (hist.series ?? []).map((s) => ({
          fecha: String(s.fecha_entreno).slice(0, 10),
          ejercicio: s.ejercicio,
          rpe: Number(s.rpe) || 0
        }));
        const deporte: string[] = [];
        if (this.esDiaDeporte()) deporte.push(this.fecha);
        if ((rutAyer.rutina ?? []).some((f) => /deporte/i.test(f.bloque ?? ''))) deporte.push(fechaLocal(ayer));
        const niveles = fatigaMuscular(series, new Date(), deporte);
        const todos = Object.keys(MUSCLE_LABEL) as MuscleId[];
        const de = (min: number, max: number) =>
          todos.filter((m) => (niveles[m] ?? 0) >= min && (niveles[m] ?? 0) < max).map((m) => MUSCLE_LABEL[m]);
        this.recuperacion.set({ niveles, cargados: de(0.6, 2), medios: de(0.25, 0.6), listos: de(0, 0.25) });
      },
      error: () => undefined // sin conexion: simplemente no se muestra
    });
  }

  // ----- Avisos push -----
  private esIosSinInstalar(): boolean {
    const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    const instalada = window.matchMedia?.('(display-mode: standalone)').matches
      || (navigator as unknown as { standalone?: boolean }).standalone === true;
    return ios && !instalada;
  }

  private async estadoAvisos(): Promise<void> {
    if (this.esDemo) return this.avisos.set('no');   // la demo no toca la suscripcion real
    if (this.esIosSinInstalar()) return this.avisos.set('instalar');
    if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) {
      return this.avisos.set('no');
    }
    try {
      const reg = await navigator.serviceWorker.getRegistration();
      const sub = await reg?.pushManager.getSubscription();
      this.avisos.set(sub && Notification.permission === 'granted' ? 'on' : 'off');
    } catch {
      this.avisos.set('off');
    }
  }

  async toggleAvisos(): Promise<void> {
    if (this.esDemo) {
      this.mensaje.set('Los avisos no están disponibles en la demo.');
      return;
    }
    const estado = this.avisos();
    if (estado === 'instalar') {
      this.mensaje.set('🔔 En iPhone los avisos solo llegan con la app instalada: Compartir → «Agregar a inicio», y actívalos desde ahí.');
      return;
    }
    if (estado === 'no') {
      this.mensaje.set('Este navegador no admite avisos push.');
      return;
    }
    if (this.cambiandoAvisos()) return;
    this.cambiandoAvisos.set(true);
    try {
      const reg = await navigator.serviceWorker.ready;
      if (estado === 'on') {
        const sub = await reg.pushManager.getSubscription();
        if (sub) {
          this.api.guardarSuscripcion({ endpoint: sub.endpoint, baja: true }).subscribe({ error: () => undefined });
          await sub.unsubscribe();
        }
        this.avisos.set('off');
        this.mensaje.set('🔕 Avisos desactivados.');
        return;
      }
      const permiso = await Notification.requestPermission();
      if (permiso !== 'granted') {
        this.mensaje.set('Sin permiso de notificaciones: actívalo en los ajustes del navegador para recibir avisos.');
        return;
      }
      const sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: this.claveVapid(environment.vapidPublica)
      });
      this.api.guardarSuscripcion(sub.toJSON()).subscribe({
        next: () => {
          this.avisos.set('on');
          this.mensaje.set('🔔 Avisos activados: rutina lista el domingo y recordatorio si un día de gym no has registrado.');
        },
        error: () => {
          sub.unsubscribe().catch(() => undefined);
          this.mensaje.set('No se pudo activar los avisos (sin conexión con el servidor). Inténtalo de nuevo.');
        }
      });
    } catch {
      this.mensaje.set('No se pudo activar los avisos en este dispositivo.');
    } finally {
      this.cambiandoAvisos.set(false);
    }
  }

  /** Clave VAPID base64url -> bytes (lo que pide pushManager.subscribe). */
  private claveVapid(b64: string): Uint8Array<ArrayBuffer> {
    const pad = '='.repeat((4 - (b64.length % 4)) % 4);
    const bin = atob((b64 + pad).replace(/-/g, '+').replace(/_/g, '/'));
    const out = new Uint8Array(new ArrayBuffer(bin.length));
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  /** Notas propias por ejercicio: primero la copia del telefono, luego el servidor. */
  private cargarNotas(): void {
    try {
      this.notasUsuario = JSON.parse(localStorage.getItem('notasEjercicio') ?? '{}');
    } catch {
      this.notasUsuario = {};
    }
    this.api.getNotas().subscribe({
      next: (res) => {
        const m: Record<string, string> = {};
        for (const n of res.notas ?? []) {
          const propia = (n.notas ?? '').replace(/(^| · )Tramos: [\d+]+$/, '').trim();   // sin los tramos del Rest-Pause
          if (propia) m[norm(n.ejercicio)] = propia;
        }
        this.notasUsuario = m;
        try {
          localStorage.setItem('notasEjercicio', JSON.stringify(m));
        } catch {
          /* noop */
        }
        // si las tarjetas ya estaban pintadas, rellena las notas que falten
        for (const e of this.ejercicios()) if (!e.miNota) e.miNota = m[norm(e.ejercicio)] ?? '';
      },
      error: () => undefined // sin conexion: vale la copia local
    });
  }

  /** Carga la sesion (dia del plan) que corresponde mostrar hoy.
   *  El plan se cachea en el telefono: si el servidor no responde (InfinityFree
   *  caido o sin datos en el gym), se usa la ultima copia descargada. */
  private cargarSesion(sessionWeekday: number): void {
    this.cargando.set(true);
    this.mensaje.set('');
    this.modoOffline.set(false);
    const cacheKey = 'plan-' + fechaLocal(this.fechaDeSesion(sessionWeekday));
    this.api.getRutinaHoy(this.fechaDeSesion(sessionWeekday)).subscribe({
      next: (res) => {
        this.pintarSesion(sessionWeekday, res.rutina);
        this.cargarRecuperacion();
        this.guardarPlanLocal(sessionWeekday, res.rutina);
      },
      error: () => {
        const cache = localStorage.getItem(cacheKey);
        if (cache) {
          try {
            this.pintarSesion(sessionWeekday, JSON.parse(cache) as EjercicioPlan[]);
            this.modoOffline.set(true);
            this.mensaje.set('📡 Sin conexion: mostrando la rutina guardada en el telefono. Puedes entrenar normal; el entreno se sincronizara despues.');
            return;
          } catch {
            /* cache corrupta: cae al mensaje de error */
          }
        }
        this.mensaje.set('No se pudo cargar la rutina. Revisa tu conexion.');
        this.cargando.set(false);
      }
    });
  }

  private pintarSesion(sesion: number, rutina: EjercicioPlan[]): void {
    this.nombreDia.set(rutina.length ? rutina[0].nombre_dia : 'Descanso');
    this.ejercicios.set(this.agrupar(rutina));
    this.sesionMostrada = sesion;
    const guardado = localStorage.getItem('modo-paso');
    this.modoPaso.set(guardado ? guardado === '1' : this.planSuave());
    if (this.planSuave()) precargarGuias(rutina.map((x) => x.ejercicio));
    void this.prepararSesion();
    this.cargando.set(false);
    if (!this.semanaLeida.hora) this.cargarSemana();      // la tira de dias de Hoy
  }

  /** La copia del plan en el telefono, para abrirlo sin conexion. */
  private guardarPlanLocal(sesion: number, rutina: EjercicioPlan[]): void {
    try {
      localStorage.setItem('plan-' + fechaLocal(this.fechaDeSesion(sesion)), JSON.stringify(rutina));
    } catch {
      /* almacenamiento lleno: seguimos sin cache */
    }
  }

  /** Lo que se ajusta HOY encima del plan: lo que ya llevabas, el dia suave y el tiempo que tienes. */
  private async prepararSesion(): Promise<void> {
    this.rutinaCompleta = this.ejercicios();
    this.recalcularProgreso();
    await this.restaurarEnCurso();
    // se cerro a media sesion: se vuelve directo a ella
    if (this.vista() === 'hoy' && this.progreso().hechas > 0 && !this.yaGuardadoHoy()) this.irA('entreno');
    this.paso.set(this.pasoPendiente());
    this.ajustarDiaSuave();
    this.aplicarTiempo();
  }

  // ----- Hoy tengo 30 / 45 min -----
  /** Minutos que tienes hoy (0 = la sesion completa). */
  readonly tiempoHoy = signal<0 | 30 | 45>(0);
  readonly opcionesTiempo: Array<{ v: 0 | 30 | 45; t: string }> = [{ v: 0, t: 'Completo' }, { v: 45, t: '45 min' }, { v: 30, t: '30 min' }];
  readonly textoTiempo = signal('');
  /** Todas las tarjetas del plan, en su orden (las que no caben hoy se guardan aqui). */
  private rutinaCompleta: EjercicioVM[] = [];
  /** Series que hoy no caben, para devolverlas si cambias de idea. */
  private readonly seriesFuera = new Map<EjercicioVM, SerieVM[]>();

  elegirTiempo(v: 0 | 30 | 45): void {
    this.tiempoHoy.set(v);
    try {
      if (v) localStorage.setItem('tiempo-' + this.fecha, String(v));
      else localStorage.removeItem('tiempo-' + this.fecha);
    } catch {
      /* sin espacio: solo esta vez */
    }
    this.aplicarTiempo();
    this.guardarEnCurso();
  }

  private aplicarTiempo(): void {
    // siempre se parte de la sesion completa: cambiar de 30 a 45 devuelve lo que ya cabe
    for (const [ej, fuera] of this.seriesFuera) ej.series = [...ej.series, ...fuera];
    this.seriesFuera.clear();
    const todas = this.rutinaCompleta;
    for (const ej of todas) ej.pareja = null;
    const min = this.tiempoHoy();
    if (!min || !todas.length) {
      this.textoTiempo.set('');
      this.ejercicios.set([...todas]);
      this.recalcularProgreso();
      return;
    }
    const r = sesionCorta(todas.map((e) => ({
      bloque: e.bloque, musculos: e.musculos, cardio: e.medida.cardio,
      superserie: e.tecnicas.some((t) => /super/i.test(t)), sinPareja: e.tecnicas.some(esSuave), series: e.series
    })), min);
    for (const [a, b] of r.pares) {
      todas[a].pareja = { nombre: todas[b].ejercicio, primero: true };
      todas[b].pareja = { nombre: todas[a].ejercicio, primero: false };
    }
    todas.forEach((e, i) => {
      if (r.series[i] > 0 && r.series[i] < e.series.length) {
        this.seriesFuera.set(e, e.series.slice(r.series[i]));
        e.series = e.series.slice(0, r.series[i]);
      }
    });
    const quitados = todas.filter((_, i) => r.series[i] === 0).map((e) => e.ejercicio);
    const menos = [...this.seriesFuera.keys()].map((e) => e.ejercicio);
    const partes = [`Quedan ~${r.minutos} min con el calentamiento corto.`];
    if (r.pares.length) partes.push('En superserie: ' + r.pares.map(([a, b]) => `${todas[a].ejercicio} + ${todas[b].ejercicio}`).join(', ') + '.');
    if (quitados.length) partes.push('Hoy no: ' + quitados.join(', ') + '.');
    if (menos.length) partes.push('Con menos series: ' + menos.join(', ') + '.');
    if (r.minutos > min) partes.push('Es lo mínimo: lo pesado no se recorta.');
    this.textoTiempo.set(partes.join(' '));
    this.ejercicios.set(r.orden.map((i) => todas[i]));
    this.recalcularProgreso();
  }

  // ----- Dia suave: menos peso y nada al fallo -----
  /** Pone (o quita) el dia suave en las series que faltan; las hechas y las que
   *  editaste a mano se quedan como estan. */
  private ajustarDiaSuave(): void {
    const suave = this.diaSuave();
    for (const ej of this.rutinaCompleta) {
      if (ej.medida.cardio || !ej.medida.rpe) continue;
      const todas = [...ej.series, ...(this.seriesFuera.get(ej) ?? [])];
      todas.forEach((s, i) => {
        if (s.hecho) return;
        if (suave && !s.antesDeSuave) {
          s.antesDeSuave = { peso: s.peso, tecnica: s.tecnica, etiqueta: s.etiqueta, alFallo: s.alFallo, repsObjetivo: s.repsObjetivo };
          if (!s.manual) {
            s.peso = pesoSuave({ peso: s.peso, paso: pasoCarga(ej.ejercicio, s.peso), barra: ej.barra, asistida: this.esAsistida(ej) });
          }
          const tec = tecnicaSuave(s.tecnica);
          if (tec !== s.tecnica) {
            s.tecnica = tec;
            s.etiqueta = `Serie ${i + 1}`;
            s.alFallo = false;
            if (s.repsMin) s.repsObjetivo = `${s.repsMin}${s.repsMax ? '-' + s.repsMax : ''} reps`;
            s.tramos = [];
          }
        } else if (!suave && s.antesDeSuave) {
          const a = s.antesDeSuave;
          if (!s.manual) s.peso = a.peso;
          Object.assign(s, { tecnica: a.tecnica, etiqueta: a.etiqueta, alFallo: a.alFallo, repsObjetivo: a.repsObjetivo, antesDeSuave: null });
        }
      });
      ej.tecnicas = [...new Set(todas.map((s) => s.tecnica).filter((t): t is string => !!t))];
      if (suave) ej.aviso = null;
    }
  }

  // ----- Helpers de fechas / semana -----
  private weekdayHoy(): number {
    return ((new Date().getDay() + 6) % 7) + 1; // 1=Lun .. 7=Dom
  }

  private mondayActual(): Date {
    const d = new Date();
    d.setHours(12, 0, 0, 0);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
    return d;
  }

  private fechaDeSesion(sessionWeekday: number): Date {
    const d = this.mondayActual();
    d.setDate(d.getDate() + (sessionWeekday - 1));
    return d;
  }

  private overrideKey(): string {
    return 'horario-' + fechaLocal(this.mondayActual());
  }

  private cargarOverrideMap(): Record<number, number> {
    try {
      return JSON.parse(localStorage.getItem(this.overrideKey()) || '{}');
    } catch {
      return {};
    }
  }

  /** Sesion del plan (1-7) que se muestra en un dia calendario, con override. */
  sesionDe(cal: number): number {
    const m = this.cargarOverrideMap();
    return m[cal] ?? cal;
  }

  // ----- Panel "Mi semana" -----
  private abrirSemana(): void {
    const { semana, hora } = this.semanaLeida;
    if (semana === fechaLocal(this.mondayActual()) && Date.now() - hora < 10 * 60000) this.reconstruirSemana();
    else this.cargarSemana();
  }

  private cargarSemana(): void {
    const semana = fechaLocal(this.mondayActual());
    // el hosting falla de vez en cuando con varias a la vez: se reintenta antes de rendirse
    this.cargandoSemana.set(!this.semana().length);
    this.api.getSemana(semana).pipe(
      retry({ count: 2, delay: 800 }),
      map((r) => ({ dias: r.dias.map((rutina) => ({ rutina })), horario: r.horario }))
    ).subscribe({
      next: ({ dias, horario }) => {
        this.nombresSesion = dias.map((r) => (r.rutina[0]?.nombre_dia ?? '—'));
        this.bloquesSesion = dias.map((r) => (r.rutina[0]?.bloque ?? ''));
        this.ponerPlan(dias.map((r) => r.rutina), horario.originales ?? []);
        this.semanaLeida = { semana, hora: Date.now() };
        this.reconstruirSemana();
        this.cargandoSemana.set(false);
      },
      error: () => {
        if (this.vista() === 'semana') this.mensaje.set('No se pudo cargar la semana.');
        this.cargandoSemana.set(false);
      }
    });
  }

  private ponerPlan(filas: FilaPlan[][], originales: FilaPlan[]): void {
    this.filasSesion = filas;
    this.originales = originales;
    this.cargasSesion = this.cargasDe(filas);
  }

  private cargasDe(filas: FilaPlan[][]): CargaMuscular[] {
    return filas.map((f, i) => cargaDeSesion(f, /deporte/i.test(this.bloquesSesion[i])));
  }

  /** Sesiones cuyo contenido ya no se cambia: las de dias pasados y la que llevas hoy. */
  private sesionesFijas(orden: number[]): Set<number> {
    const fijas = new Set(orden.slice(0, this.weekdayHoy() - 1));
    if (this.progreso().hechas > 0 || this.yaGuardadoHoy()) fijas.add(this.sesionMostrada);
    return fijas;
  }

  private reconstruirSemana(): void {
    const hoy = this.weekdayHoy();
    const orden = [1, 2, 3, 4, 5, 6, 7].map((cal) => this.sesionDe(cal));
    this.semana.set(
      orden.map((s, i) => {
        const cal = i + 1;
        const nombre = this.nombresSesion[s - 1] ?? '—';
        return {
          cal, sesion: s, nombre,
          descanso: /descanso/i.test(nombre),
          deporte: /deporte/i.test(this.bloquesSesion[s - 1] ?? ''),
          hoy: cal === hoy,
          pasado: cal < hoy,
          ...avisosDelDia(orden, this.cargasSesion, cal)
        };
      })
    );
  }

  private fijosKey(): string {
    return 'horario-fijos-' + fechaLocal(this.mondayActual());
  }

  /** Intercambia dos dias (gym, deporte o descanso) y acomoda los dias de gym que
   *  siguen, y despues sus accesorios, para que el mismo musculo no se repita sin
   *  recuperarse. No se tocan los dias pasados, hoy (si no lo moviste tu), los de
   *  deporte ni los que ya moviste. */
  moverDia(a: number, b: number): void {
    this.moviendo.set(null);
    if (a === b || this.cambioLaSemana()) return;
    const hoy = this.weekdayHoy();
    if (a < hoy || b < hoy) return;                    // lo que ya paso no se mueve
    const orden = [1, 2, 3, 4, 5, 6, 7].map((cal) => this.sesionDe(cal));
    [orden[a - 1], orden[b - 1]] = [orden[b - 1], orden[a - 1]];
    let tuyos: number[] = [];
    try {
      tuyos = JSON.parse(localStorage.getItem(this.fijosKey()) || '[]');
    } catch {
      tuyos = [];
    }
    tuyos = [...new Set([...tuyos, a, b])];
    const fijos = new Set([1, 2, 3, 4, 5, 6, 7].filter((cal) =>
      cal <= hoy || tuyos.includes(cal) || /deporte/i.test(this.bloquesSesion[orden[cal - 1] - 1] ?? '')));
    // se parte siempre del plan del motor: mover dos veces no acumula cambios
    const base = planOriginal(this.filasSesion, this.originales, this.sesionesFijas(orden));
    const cargas = this.cargasDe(base);
    const estorba = estorbaLugar(base);
    const r = cargas.length ? acomodar(orden, cargas, fijos, cargas[0], estorba) : { orden, movidos: [] };
    const full: Record<number, number> = {};
    r.orden.forEach((s, i) => (full[i + 1] = s));
    try {
      localStorage.setItem(this.overrideKey(), JSON.stringify(full));
      localStorage.setItem(this.fijosKey(), JSON.stringify(tuyos));
    } catch {
      /* sin espacio: solo esta vez */
    }
    // de vuelta al orden original manda el plan del motor, sin retoques
    const acc = horarioValido(r.orden) ? acomodarAccesorios(base, r.orden, this.sesionesFijas(r.orden)) : { sesiones: base, ajustes: [] };
    this.guardarSemanaMovida(r.orden, acc.sesiones, base);

    const nom = (s: number) => this.nombresSesion[s - 1] ?? 'su entreno';
    let txt = `${nom(r.orden[a - 1])} pasa al ${this.diasLargo[a - 1]} y ${nom(r.orden[b - 1])} al ${this.diasLargo[b - 1]}.`;
    if (r.movidos.length) {
      txt += ' Para que cada músculo descanse, también acomodé: '
        + r.movidos.map((m) => `${nom(m.sesion)} → ${this.diasLargo[m.a - 1]}`).join(', ') + '.';
    }
    if (acc.ajustes.length) txt += ' ' + textoAjustes(acc.ajustes, r.orden);
    // lo que tu elegiste manda, pero si no se puede ese dia o deja un musculo grande sin 48 h se dice
    const sinGym = this.semana().filter((d) => !d.pasado && estorba(d.sesion, d.cal));
    if (sinGym.length) {
      txt += ' Ojo: ' + sinGym.map((d) => `${d.nombre} necesita gym y el ${this.diasLargo[d.cal - 1]} ya entrenas en casa`).join('; ') + '.';
    }
    const ojo = this.semana().filter((d) => d.aviso && !d.pasado);
    if (ojo.length) {
      txt += ' Ojo: ' + ojo.map((d) => `el ${this.diasLargo[d.cal - 1]} quedan ${d.aviso}`).join('; ') + '.';
    } else if (!r.movidos.length && !acc.ajustes.length && !sinGym.length) {
      txt += ' Lo demás ya quedaba bien para recuperarte.';
    }
    this.mensaje.set(txt);
  }

  /** El panel seguia abierto con la semana pasada (de domingo a lunes): se lee la nueva. */
  private cambioLaSemana(): boolean {
    if (!this.semanaLeida.semana || this.semanaLeida.semana === fechaLocal(this.mondayActual())) return false;
    this.cargarSemana();
    this.mensaje.set('Empezó otra semana: ya la actualicé. Elige de nuevo el día.');
    return true;
  }

  restaurarSemana(): void {
    this.moviendo.set(null);
    if (this.cambioLaSemana()) return;
    localStorage.removeItem(this.fijosKey());
    localStorage.removeItem(this.overrideKey());
    const orden = [1, 2, 3, 4, 5, 6, 7];
    const base = planOriginal(this.filasSesion, this.originales, this.sesionesFijas(orden));
    this.guardarSemanaMovida(orden, base, base);
    this.mensaje.set('Semana restaurada al horario original.');
  }

  /** Deja la semana asi en el telefono y la manda al servidor. `base` = sin retoques. */
  private guardarSemanaMovida(orden: number[], filas: FilaPlan[][], base: FilaPlan[][]): void {
    const hoy = this.sesionDe(this.weekdayHoy());
    if (!filas.length) {                                   // el panel no alcanzo a cargar: solo los dias
      this.subirHorario(orden, []);
      this.cargarSesion(hoy);
      return;
    }
    const { cambios, originales } = cambiosContra(filas, base, this.originales);
    this.ponerPlan(filas, originales);
    filas.forEach((f, i) => this.guardarPlanLocal(i + 1, f));
    this.subirHorario(orden, cambios);
    this.reconstruirSemana();
    if (hoy === this.sesionMostrada && this.progreso().hechas > 0) return;   // ya vas a media sesion: no cambio
    // con lo que ya hay en el telefono: pedirlo ahora podria traer el plan de antes del cambio
    this.pintarSesion(hoy, filas[hoy - 1]);
    this.cargarRecuperacion();
  }

  // ----- La semana que moviste, tambien en el servidor -----
  // Nutri la usa para darte las calorias del dia que de verdad entrenas y el
  // recordatorio de las 6 pm para no avisarte en un descanso. Sin red queda pendiente.
  private subirHorario(orden: number[] | null, cambios?: CambioFila[]): void {
    const semana = fechaLocal(this.mondayActual());
    try {
      localStorage.setItem('horario-pend', JSON.stringify({ semana, orden: horarioValido(orden), cambios }));
    } catch {
      /* sin espacio: se intenta solo esta vez */
    }
    this.enviarHorario(semana, horarioValido(orden), cambios);
  }

  private enviarHorario(semana: string, orden: number[] | null, cambios?: CambioFila[], releer = false): void {
    this.api.guardarHorario(semana, orden, cambios).subscribe({
      next: (r) => {
        // solo se borra si no lo volviste a mover mientras viajaba
        const ultimo = localStorage.getItem('horario-pend');
        if (ultimo && ultimo !== JSON.stringify({ semana, orden, cambios })) return;
        localStorage.removeItem('horario-pend');
        // si algun accesorio no se pudo mover, lo que vale es lo que tiene el servidor
        if (cambios && (releer || (r.aplicados ?? 0) < cambios.length)) {
          this.semanaLeida.hora = 0;
          if (this.mostrarSemana()) this.cargarSemana();
          if (this.progreso().hechas === 0) this.cargarSesion(this.sesionDe(this.weekdayHoy()));
        }
        try {
          localStorage.setItem('horario-sync', semana);
        } catch {
          /* noop */
        }
      },
      error: () => undefined        // se reintenta al volver internet o al abrir la app
    });
  }

  /** Al abrir: manda lo pendiente; si no hay, adopta lo del servidor (otro telefono o navegador). */
  private sincronizarHorario(): void {
    const semana = fechaLocal(this.mondayActual());
    try {
      const p = JSON.parse(localStorage.getItem('horario-pend') ?? 'null');
      if (p?.semana === semana) return this.enviarHorario(semana, horarioValido(p.orden), p.cambios, true);
      localStorage.removeItem('horario-pend');            // de una semana que ya paso
    } catch {
      localStorage.removeItem('horario-pend');
    }
    this.api.getHorario(semana).subscribe({
      next: (r) => {
        const servidor = horarioValido(r.orden);
        const aqui = horarioValido([1, 2, 3, 4, 5, 6, 7].map((cal) => this.sesionDe(cal)));
        if (servidor?.join() === aqui?.join()) return;
        if (!servidor && localStorage.getItem('horario-sync') !== semana) {
          return this.subirHorario(aqui);                   // lo moviste antes de que esto existiera
        }
        if (this.progreso().hechas > 0) return;             // a mitad del entreno no se cambia nada
        if (servidor) {
          localStorage.setItem(this.overrideKey(), JSON.stringify(Object.fromEntries(servidor.map((s, i) => [i + 1, s]))));
        } else {
          localStorage.removeItem(this.overrideKey());
          localStorage.removeItem(this.fijosKey());
        }
        localStorage.setItem('horario-sync', semana);
        if (this.semana().length) this.reconstruirSemana();
        if (this.sesionDe(this.weekdayHoy()) !== this.sesionMostrada) this.cargarSesion(this.sesionDe(this.weekdayHoy()));
      },
      error: () => undefined          // sin red: vale lo del telefono
    });
  }

  ngOnDestroy(): void {
    window.removeEventListener('pagehide', this.onSalir);
    window.removeEventListener('resize', this.onResizeVentana);
    document.removeEventListener('focusin', this.onFocoEntra);
    document.removeEventListener('focusout', this.onFocoSale);
    window.visualViewport?.removeEventListener('resize', this.onViewport);
    document.body.removeEventListener('scroll', this.onScrollCuerpo);
    this.soltarPantalla();
    if (this.relojSesion) clearInterval(this.relojSesion);
    if (this.intervalo) clearInterval(this.intervalo);
    document.removeEventListener('visibilitychange', this.onVisibilidad);
    window.removeEventListener('touchstart', this.onTouchStart);
    window.removeEventListener('touchmove', this.onTouchMove);
    window.removeEventListener('touchend', this.onTouchEnd);
    window.removeEventListener('touchcancel', this.onTouchEnd);
    window.removeEventListener('online', this.onOnline);
  }

  /** Une filas consecutivas del mismo ejercicio en una sola tarjeta. */
  private agrupar(rutina: EjercicioPlan[]): EjercicioVM[] {
    const cards: EjercicioVM[] = [];
    for (const ej of rutina) {
      const ultima = cards[cards.length - 1];
      const mismaCarta =
        ultima && norm(ultima.ejercicio) === norm(ej.ejercicio) && ultima.bloque === ej.bloque;
      if (!mismaCarta) {
        cards.push({
          ejercicio: ej.ejercicio,
          nombre_dia: ej.nombre_dia,
          bloque: ej.bloque,
          medida: medidaDe(ej.ejercicio, ej.bloque),
          musculos: musculosDe(ej.ejercicio),
          tecnicas: [],
          series: [],
          mostrarAlt: false,
          alternativas: [],
          barra: barraDe(ej.ejercicio),
          notasMotor: [],
          verNotas: false,
          miNota: this.notasUsuario[norm(ej.ejercicio)] ?? '',
          aviso: null,
          pareja: null,
          abierto: null
        });
      }
      this.agregarSegmento(cards[cards.length - 1], ej);
    }
    return cards;
  }

  /** Agrega las series de una fila del plan a su tarjeta, segun su medida. */
  private agregarSegmento(card: EjercicioVM, ej: EjercicioPlan): void {
    if (ej.tecnica && !card.tecnicas.includes(ej.tecnica)) card.tecnicas.push(ej.tecnica);
    const nota = (ej.notas ?? '').trim();
    if (nota && !card.notasMotor.includes(nota)) card.notasMotor.push(nota);

    const med = card.medida;
    const unidad = med.cuenta?.unidad ?? '';
    const peso = Number(ej.peso_sugerido ?? 0);
    const n = med.cardio ? 1 : nSeriesDe(ej.series_objetivo);
    const esAmrap = /amrap/i.test(ej.tecnica ?? '');
    const hayReps = ej.reps_min != null || ej.reps_max != null;
    const valor = hayReps ? (ej.reps_max ?? ej.reps_min ?? 0) : (med.cuenta?.def ?? 0);
    const rango = ej.reps_min ? `${ej.reps_min}${ej.reps_max && ej.reps_max !== ej.reps_min ? '-' + ej.reps_max : ''}` : '';

    for (let i = 0; i < n; i++) {
      const ultima = i === n - 1;
      const alFallo = esAmrap && ultima;
      const repsObjetivo = alFallo
        ? 'al fallo'
        : med.cardio && hayReps
        ? `${rango} ${unidad} ${/interval|hiit|cuerda|sprint/i.test(ej.ejercicio) ? 'en total' : 'continuos'}`
        : hayReps && rango
        ? `${rango} ${unidad}`
        : med.objetivo;
      card.series.push({
        planId: ej.id,
        numeroSerie: i + 1,
        tecnica: ej.tecnica,
        etiqueta: med.cardio ? (/interval|hiit|cuerda|sprint/i.test(ej.ejercicio) ? 'Por rondas' : 'Sesión continua') : this.etiquetaSerie(ej.tecnica, i, n, alFallo, card.series.length),
        alFallo,
        descanso: med.cardio ? 0 : (ej.descanso_seg && ej.descanso_seg > 0 ? ej.descanso_seg : descansoPorTecnica(ej.tecnica)),
        repsObjetivo,
        reps: valor,        // "reps" = el conteo (reps / min / seg / metros / rondas)
        peso,
        rpe: esSuave(ej.tecnica) ? 6 : med.rpe ? 8 : (med.cardio ? 6 : 8),
        hecho: false,
        abierta: false,
        repsMin: ej.reps_min,
        repsMax: ej.reps_max,
        manual: false,
        tramos: [],
        antesDeSuave: null
      });
    }
  }

  private etiquetaSerie(tec: string | null, i: number, n: number, alFallo: boolean, yaHay: number): string {
    const t = (tec ?? '').toLowerCase();
    if (t.includes('top set')) return 'Top Set';
    if (t.includes('back')) return 'Back-off';
    if (alFallo) return 'Al fallo (AMRAP)';
    if (t.includes('drop') && i === n - 1) return 'Drop set';
    if (t.includes('rest')) return 'Rest-Pause';
    if (t.includes('super')) return 'Superserie';
    return `Serie ${yaHay + 1}`;
  }

  // ----- Tema -----
  private aplicarTema(t: 'light' | 'dark'): void {
    this.tema.set(t);
    document.documentElement.classList.toggle('theme-dark', t === 'dark');
    localStorage.setItem('apariencia', t);
  }

  toggleTema(): void {
    this.aplicarTema(this.tema() === 'dark' ? 'light' : 'dark');
  }

  // ----- Racha -----
  private cargarRacha(): void {
    try {
      const r = localStorage.getItem('racha');
      if (r) this.racha.set(JSON.parse(r).count ?? 0);
    } catch {
      /* noop */
    }
  }

  private registrarRacha(): void {
    let count = 1;
    let last = '';
    try {
      const r = localStorage.getItem('racha');
      if (r) {
        const o = JSON.parse(r);
        count = o.count ?? 0;
        last = o.last ?? '';
      }
    } catch {
      /* noop */
    }
    const hoy = this.fecha;
    if (last !== hoy) {
      const ayer = fechaLocal(new Date(Date.now() - 86400000));
      count = last === ayer ? count + 1 : 1;
      localStorage.setItem('racha', JSON.stringify({ count, last: hoy }));
      this.racha.set(count);
    }
  }

  // ----- Series de aproximacion: un toque para marcarlas -----
  readonly aproxHechas = signal<number[]>([]);

  private leerAprox(): number[] {
    try {
      const v = JSON.parse(localStorage.getItem('aprox-' + this.fecha) ?? '[]');
      return Array.isArray(v) ? v.map(Number) : [];
    } catch {
      return [];
    }
  }

  aproxListas(total: number): number {
    return this.aproxHechas().filter((i) => i < total).length;
  }

  alternarAprox(i: number): void {
    const v = this.aproxHechas().includes(i) ? this.aproxHechas().filter((x) => x !== i) : [...this.aproxHechas(), i];
    this.aproxHechas.set(v);
    try {
      localStorage.setItem('aprox-' + this.fecha, JSON.stringify(v));
    } catch {
      /* noop */
    }
  }

  // ----- Tramos extra de Rest-Pause / Drop Set -----
  /** La serie donde van: la ultima de ese ejercicio con esa tecnica. */
  llevaTramos(ej: EjercicioVM, s: SerieVM): boolean {
    if (!admiteTramos(s.tecnica)) return false;
    const suyas = ej.series.filter((x) => x.tecnica === s.tecnica);
    return suyas[suyas.length - 1] === s;
  }

  esDrop(s: SerieVM): boolean {
    return /drop/i.test(s.tecnica ?? '');
  }

  /** Cada tramo suele salir en menos de la mitad de las reps del anterior. */
  agregarTramo(s: SerieVM): void {
    if (s.tramos.length >= 4) return;
    const antes = s.tramos[s.tramos.length - 1] ?? s.reps;
    s.tramos = [...s.tramos, Math.max(1, Math.round(antes * 0.4))];
    this.guardarEnCurso();
  }

  ajustarTramo(s: SerieVM, i: number, delta: number): void {
    s.tramos = s.tramos.map((r, k) => (k === i ? r + delta : r)).filter((r) => r > 0);
    this.guardarEnCurso();
  }

  // ----- Cronometro de cardio (HIIT, cuerda, Zona 2) -----
  readonly crono = signal<{ ej: EjercicioVM; serie: SerieVM; plan: PlanCardio } | null>(null);

  abrirCrono(ej: EjercicioVM, serie: SerieVM): void {
    this.crono.set({ ej, serie, plan: planCardio(ej.ejercicio, ej.notasMotor.join(' '), serie.reps || 20) });
    void this.fijarPantalla();
  }

  /** Terminar en el cronometro anota los minutos reales y marca la serie. */
  cerrarCrono(minutos: number | null): void {
    const c = this.crono();
    this.crono.set(null);
    if (!c || minutos === null) return;
    c.serie.reps = minutos;
    if (!c.serie.hecho) this.toggleSerie(c.ej, c.serie);
    else this.guardarEnCurso();
  }

  // ----- Ligas: titulo corto, anclaje y colores de tu kit -----
  titulo(nombre: string): string {
    return partesNombre(nombre).titulo;
  }

  soporte(nombre: string): string | null {
    return partesNombre(nombre).soporte;
  }

  readonly ligas = LIGAS_LB;
  readonly paleta = COLORES_LIGA;
  readonly eligiendoColor = signal(false);
  readonly coloresLiga = signal<Record<string, string>>(this.leerColores());

  private leerColores(): Record<string, string> {
    try {
      return JSON.parse(localStorage.getItem('ligas-colores') ?? '{}') as Record<string, string>;
    } catch {
      return {};
    }
  }

  colorDe(lb: number): string | null {
    return COLORES_LIGA.find((c) => c.id === this.coloresLiga()[lb])?.hex ?? null;
  }

  textoDe(lb: number): string | null {
    const c = this.colorDe(lb);
    return c ? textoSobre(c) : null;
  }

  ponerColor(lb: number, id: string): void {
    this.coloresLiga.update((c) => {
      const n = { ...c };
      if (n[lb] === id) delete n[lb];         // tocar el elegido lo quita
      else n[lb] = id;
      return n;
    });
    try {
      localStorage.setItem('ligas-colores', JSON.stringify(this.coloresLiga()));
    } catch {
      /* noop */
    }
  }

  // ----- Una tarjeta a la vez: la que toca abierta, lo demas en una linea -----
  /** La primera sin terminar es la que toca; con ella, su pareja de superserie. */
  private tocaAhora(): EjercicioVM[] {
    const todas = this.ejercicios();
    const i = todas.findIndex((e) => !this.ejercicioHecho(e));
    if (i < 0) return [];
    const ej = todas[i];
    const out = [ej];
    const otra = ej.pareja ? todas.find((x) => x.ejercicio === ej.pareja?.nombre)
      : ej.tecnicas.some((t) => /super/i.test(t))
        ? [todas[i + 1], todas[i - 1]].find((x) => x && x.tecnicas.some((t) => /super/i.test(t)) && !this.ejercicioHecho(x))
        : undefined;
    if (otra) out.push(otra);
    return out;
  }

  cartaAbierta(ej: EjercicioVM): boolean {
    if (this.modoPaso()) return true;
    return ej.abierto ?? this.tocaAhora().includes(ej);
  }

  alternarCarta(ej: EjercicioVM): void {
    ej.abierto = !this.cartaAbierta(ej);
  }

  /** "3 × 8-10 · 37.5 kg" lo que viene; "✓ 3 series · 37.5 kg" lo hecho. */
  resumenCarta(ej: EjercicioVM): string {
    const hechas = ej.series.filter((s) => s.hecho);
    const total = ej.series.length;
    const peso = (ss: SerieVM[]) => Math.max(0, ...ss.map((s) => s.peso));
    if (ej.medida.cardio) return hechas.length ? `${hechas[0].reps} ${ej.medida.cuenta?.unidad ?? 'min'}` : ej.series[0]?.repsObjetivo ?? '';
    const kg = (p: number) => (ej.medida.peso && p > 0 ? ` · ${p} ${this.unidadPeso(ej)}` : '');
    if (hechas.length === total) return `${total} serie${total !== 1 ? 's' : ''}${kg(peso(hechas))}`;
    if (hechas.length) return `${hechas.length} de ${total} series${kg(peso(hechas))}`;
    const s0 = ej.series[0];
    return `${total} × ${s0?.repsObjetivo ?? ''}${kg(s0?.peso ?? 0)}`.replace(/ +/g, ' ').trim();
  }

  /** Al terminar un ejercicio se cierra solo y se lleva la pantalla al siguiente. */
  private alSiguiente(ej: EjercicioVM): void {
    if (!this.ejercicioHecho(ej)) return;
    ej.abierto = null;
    if (this.modoPaso()) {
      if (this.progreso().pct < 100) setTimeout(() => this.irAlPaso(this.siguientePendiente()), 700);
      return;
    }
    const sig = this.tocaAhora()[0];
    if (!sig) return;
    sig.abierto = null;
    const i = this.ejercicios().indexOf(sig);
    setTimeout(() => document.getElementById('ej-' + i)?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 350);
  }

  // ----- "¿Como te sientes hoy?": se cierra al contestarlo -----
  /** null = abierto hasta que contestes todo; true/false = lo abriste o cerraste tu. */
  private readonly readinessManual = signal<boolean | null>(null);
  readonly readinessCompleta = computed(() =>
    this.readiness() !== null && this.sueno() !== null && this.musculosHoy().every((m) => this.agujetas()[m] != null));
  readonly readinessAbierta = computed(() => this.readinessManual() ?? !this.readinessCompleta());

  abrirReadiness(abierta: boolean): void {
    this.readinessManual.set(abierta);
    try {
      localStorage.setItem('readiness-ui-' + this.fecha, abierta ? '1' : '0');
    } catch {
      /* noop */
    }
  }

  /** "😃 Bien · durmiste bien · ⏱ 45 min · sin dolor" */
  readonly resumenReadiness = computed(() => {
    const r = this.readiness();
    const partes = [r === 'bien' ? '😃 Bien' : r === 'normal' ? '😐 Normal' : r === 'baja' ? '😫 Sin energía' : 'Hoy sin contestar cómo te sientes'];
    const s = this.sueno();
    if (s) partes.push(s === 1 ? 'dormiste bien' : s === 2 ? 'dormiste regular' : 'dormiste mal');
    if (this.tiempoHoy()) partes.push(`⏱ ${this.tiempoHoy()} min`);
    if (this.diaSuave()) partes.push('día suave');
    const duele = this.musculosHoy().filter((m) => this.agujetas()[m] === 3).map((m) => MUSCLE_LABEL[m]);
    if (duele.length) partes.push('aún duele: ' + duele.join(', '));
    else if (this.musculosHoy().some((m) => this.agujetas()[m] != null)) partes.push('sin dolor');
    return partes.join(' · ');
  });

  // ----- Calentamiento / tecnicas -----
  toggleCalentamiento(): void {
    this.mostrarCalentamiento.update((v) => !v);
  }

  abrirTecnica(tecnica: string | null): void {
    this.tecnicaActiva.set(explicacionTecnica(tecnica));
  }

  abrirRpe(): void {
    this.tecnicaActiva.set(RPE_INFO);
  }

  /** Series suaves: el esfuerzo se marca con caritas en lugar de RPE. */
  conCaras(ej: EjercicioVM): boolean {
    return ej.tecnicas.some(esSuave);
  }

  /** En un plan suave la tecnica ya esta en la guia: de la nota solo queda lo que paso la vez anterior. */
  notasDe(ej: EjercicioVM): string[] {
    if (!this.conCaras(ej)) return ej.notasMotor;
    const util = /^(Anterior|La vez pasada|Primera vez|Si al terminar|Semana ligera)/;
    return ej.notasMotor.map((n) => conCaritas(n).split(/\. (?=[A-ZÁÉÍÓÚ])/).filter((x) => util.test(x)).join('. ').replace(/^Anterior:/, 'La vez pasada:')).filter(Boolean);
  }

  rpeTexto(rpe: number): string {
    return rpeSignificado(rpe);
  }

  /** RPE objetivo de la serie (guia antes de registrar el real).
   *  En dia de baja energia (readiness) se entrena igual pero lejos del fallo:
   *  la autorregulacion diaria protege la recuperacion sin perder la sesion. */
  rpeObjetivo(s: SerieVM, ultima: boolean): string {
    if (esSuave(s.tecnica)) return rpeObjetivoDe(s.tecnica, ultima);
    if (this.diaSuave()) return 'RPE 7-8 · hoy sin fallo (RIR 3-4)';
    if (s.alFallo) return 'al fallo (RPE 10)';
    return rpeObjetivoDe(s.tecnica, ultima);
  }

  // ----- Readiness (como llegas hoy) -----
  setReadiness(v: 'bien' | 'normal' | 'baja'): void {
    this.readiness.set(v);
    try {
      localStorage.setItem('readiness-' + this.fecha, v);
    } catch {
      /* noop */
    }
    this.ajustarDiaSuave();
    this.guardarEnCurso();
    // al motor: varios dias "sin energia" en una semana adelantan la descarga
    this.enviarFeedback([{ tipo: 'dia', clave: 'energia', carga: v === 'bien' ? 1 : v === 'normal' ? 2 : 3 }]);
  }

  setSueno(v: 1 | 2 | 3): void {
    this.sueno.set(v);
    try {
      localStorage.setItem('sueno-' + this.fecha, String(v));
    } catch {
      /* noop */
    }
    this.ajustarDiaSuave();
    this.guardarEnCurso();
    this.enviarFeedback([{ tipo: 'dia', clave: 'sueno', carga: v }]);
  }

  /** Dia suave: sin energia o habiendo dormido mal -> nada al fallo. */
  diaSuave(): boolean {
    return this.readiness() === 'baja' || this.sueno() === 3;
  }

  // ----- Resumen al guardar -----
  /** e1RM de una serie (misma formula que los records de la app: Epley, reps <= 15). */
  private e1rmSerie(peso: number, reps: number): number {
    return peso > 0 && reps > 0 ? peso * (1 + Math.min(reps, 15) / 30) : 0;
  }

  /** Lo hecho hoy por ejercicio: volumen y mejor e1RM (solo series marcadas; si no
   *  se marco ninguna, todas las que se guardan). Las asistidas no suman volumen:
   *  su "peso" es la ayuda de la maquina. */
  private hechoHoy(): Resumen['ejercicios'] {
    const cards = this.ejercicios();
    const algunaMarcada = cards.some((e) => e.series.some((s) => s.hecho));
    return cards
      .filter((e) => !e.medida.cardio && !this.esAsistida(e))
      .map((e) => {
        const ss = e.series.filter((s) => s.hecho || !algunaMarcada);
        return {
          nombre: e.ejercicio,
          volumen: ss.reduce((a, s) => a + (s.peso > 0 ? s.peso * s.reps : 0), 0),
          e1rm: Math.max(0, ...ss.map((s) => this.e1rmSerie(s.peso, s.reps))),
          cambioE1rm: null,
          cambioVolumen: null
        };
      })
      .filter((x) => x.volumen > 0);
  }

  private abrirResumen(prs: string[], sinConexion: boolean): void {
    const ej = this.hechoHoy();
    const cards = this.ejercicios();
    const algunaMarcada = cards.some((e) => e.series.some((s) => s.hecho));
    this.resumen.set({
      series: cards.reduce((a, e) => a + e.series.filter((s) => s.hecho || !algunaMarcada).length, 0),
      volumen: Math.round(ej.reduce((a, x) => a + x.volumen, 0)),
      minutos: this.minutosSesion(),
      prs,
      cambioVolumen: null,
      comparando: !sinConexion,
      sinConexion,
      ejercicios: ej
    });
    if (sinConexion) return;
    // comparacion: la ULTIMA vez que hiciste cada uno de estos ejercicios
    this.api.getHistorial(60).subscribe({
      next: (res) => {
        const r = this.resumen();
        if (!r) return;
        const previas = (res.series ?? []).filter((s) => String(s.fecha_entreno).slice(0, 10) < this.fecha);
        let antes = 0;
        let ahora = 0;
        const ejercicios = r.ejercicios.map((x) => {
          const del = previas.filter((s) => norm(s.ejercicio) === norm(x.nombre));
          if (!del.length) return x;
          const ultima = del.reduce((m, s) => (String(s.fecha_entreno) > m ? String(s.fecha_entreno) : m), '');
          const sesion = del.filter((s) => String(s.fecha_entreno) === ultima);
          const vol = sesion.reduce((a, s) => a + (Number(s.peso_kg) || 0) * (Number(s.repeticiones) || 0), 0);
          const e1 = Math.max(0, ...sesion.map((s) => this.e1rmSerie(Number(s.peso_kg) || 0, Number(s.repeticiones) || 0)));
          if (vol > 0) {
            antes += vol;
            ahora += x.volumen;
          }
          return {
            ...x,
            cambioE1rm: e1 > 0 && x.e1rm > 0 ? x.e1rm / e1 - 1 : null,
            cambioVolumen: vol > 0 ? x.volumen / vol - 1 : null
          };
        });
        this.resumen.set({ ...r, ejercicios, comparando: false, cambioVolumen: antes > 0 ? ahora / antes - 1 : null });
      },
      error: () => {
        const r = this.resumen();
        if (r) this.resumen.set({ ...r, comparando: false });
      }
    });
  }

  cerrarResumen(): void {
    this.resumen.set(null);
    this.abrirEncuesta();
  }

  /** "+8%" / "-3%" / "=" para el resumen. */
  pct(x: number | null): string {
    if (x === null || !isFinite(x)) return '';
    const v = Math.round(x * 100);
    return v === 0 ? '=' : `${v > 0 ? '+' : ''}${v}%`;
  }

  // ----- Encuesta: agujetas al empezar, bombeo/carga/dolor al terminar -----
  agujetasTodo(v: number): void {
    for (const m of this.musculosHoy()) this.setAgujetas(m, v);
  }

  setAgujetas(m: MuscleId, v: number): void {
    this.agujetas.update((a) => ({ ...a, [m]: v }));
    try {
      localStorage.setItem('agujetas-' + this.fecha, JSON.stringify(this.agujetas()));
    } catch {
      /* noop */
    }
    this.enviarFeedback([{ tipo: 'musculo', clave: m, agujetas: v }]);
  }

  setEnc(campo: 'bombeo' | 'carga', m: MuscleId, v: number): void {
    (campo === 'bombeo' ? this.encBombeo : this.encCarga).update((a) => ({ ...a, [m]: v }));
  }

  toggleDolor(ejercicio: string): void {
    this.encDolor.update((d) => (d.includes(ejercicio) ? d.filter((x) => x !== ejercicio) : [...d, ejercicio]));
  }

  /** Ejercicios de pesas de hoy (para marcar dolor articular). */
  ejerciciosPesas(): string[] {
    return this.ejercicios().filter((e) => !e.medida.cardio && e.medida.rpe).map((e) => e.ejercicio);
  }

  private abrirEncuesta(): void {
    if (localStorage.getItem('encuesta-' + this.fecha) || !this.musculosHoy().length) return;
    this.encBombeo.set({});
    this.encCarga.set({});
    this.encDolor.set([]);
    this.mostrarEncuesta.set(true);
  }

  enviarEncuesta(): void {
    const items: FeedbackItem[] = [];
    for (const m of this.musculosHoy()) {
      const bombeo = this.encBombeo()[m] ?? null;
      const carga = this.encCarga()[m] ?? null;
      if (bombeo || carga) items.push({ tipo: 'musculo', clave: m, bombeo, carga });
    }
    for (const e of this.encDolor()) items.push({ tipo: 'ejercicio', clave: e, dolor: 1 });
    if (items.length) this.enviarFeedback(items);
    this.cerrarEncuesta();
    if (items.length) this.mensaje.set('✓ Gracias: con esto el motor ajusta tus series de la próxima semana.');
  }

  cerrarEncuesta(): void {
    this.mostrarEncuesta.set(false);
    try {
      localStorage.setItem('encuesta-' + this.fecha, '1');
    } catch {
      /* noop */
    }
  }

  /** Envia respuestas; si no hay conexion quedan en cola y se reenvian solas. */
  private enviarFeedback(items: FeedbackItem[], fecha = this.fecha): void {
    this.api.guardarFeedback(fecha, items).subscribe({
      error: () => {
        const cola = this.leerColaFeedback();
        cola.push({ fecha, items });
        this.escribirColaFeedback(cola);
      }
    });
  }

  private leerColaFeedback(): FeedbackPendiente[] {
    return [...this.colaFb];
  }

  private escribirColaFeedback(cola: FeedbackPendiente[]): void {
    this.colaFb = cola.slice(-40);
    almacen.guardar('colaFeedback', this.colaFb);
  }

  /** Reenvia la cola de encuestas (es un upsert: reenviar no duplica nada). */
  private reenviarFeedback(): void {
    const cola = this.leerColaFeedback();
    if (!cola.length) return;
    this.escribirColaFeedback([]);
    for (const e of cola) this.enviarFeedback(e.items, e.fecha);
  }

  /** Nutri vive en el mismo sitio y se abre desde aqui. */
  readonly otraApp = environment.otraApp;

  // ----- Reloj (Amazfit -> Zepp -> Salud): importar la exportacion de Salud -----
  // El .zip se lee AQUI, en el telefono (salud.ts); al servidor solo suben los
  // totales por dia. El motor los usa para la recuperacion, la duracion real de
  // la sesion y los pasos del check-in (python-engine/reloj.py).
  readonly reloj = signal<'' | 'leyendo' | 'subiendo' | 'listo' | 'error'>('');
  readonly relojAvance = signal(0);
  readonly relojMsg = signal('');
  readonly relojUltima = signal<UltimaImportacion | null>(this.leerRelojUltima());

  private leerRelojUltima(): UltimaImportacion | null {
    try {
      return JSON.parse(localStorage.getItem('reloj-ultima') ?? 'null');
    } catch {
      return null;
    }
  }

  async importarReloj(ev: Event): Promise<void> {
    const input = ev.target as HTMLInputElement;
    const archivo = input.files?.[0];
    input.value = '';
    if (!archivo || this.reloj() === 'leyendo' || this.reloj() === 'subiendo') return;
    if (typeof DecompressionStream === 'undefined') {
      this.reloj.set('error');
      this.relojMsg.set('Tu iPhone necesita iOS 16.4 o más nuevo para leer el .zip aquí.');
      return;
    }
    this.reloj.set('leyendo');
    this.relojAvance.set(0);
    this.relojMsg.set('');
    try {
      const r = await leerExportSalud(archivo, { progreso: (f) => this.relojAvance.set(Math.round(f * 100)) });
      if (!r.dias.length && !r.entrenos.length) {
        this.reloj.set('error');
        this.relojMsg.set('La exportación no trae datos de los últimos 4 meses. ¿Zepp está conectado a Salud?');
        return;
      }
      this.reloj.set('subiendo');
      this.api.guardarReloj({ dias: r.dias, entrenos: r.entrenos }).subscribe({
        next: () => {
          const c = resumenCorto(r);
          try {
            localStorage.setItem('reloj-ultima', JSON.stringify(c));
          } catch {
            /* sin almacenamiento: solo no se recuerda el resumen */
          }
          this.relojUltima.set(c);
          this.reloj.set('listo');
        },
        error: () => {
          this.reloj.set('error');
          this.relojMsg.set('Se leyó bien, pero no se pudo subir. Revisa tu conexión e inténtalo de nuevo.');
        }
      });
    } catch (e) {
      this.reloj.set('error');
      this.relojMsg.set(e instanceof Error ? e.message : 'No se pudo leer el archivo.');
    }
  }

  // ----- Historial (ultimas sesiones) -----
  fechaBonita(iso: string): string {
    const [a, m, d] = iso.split('-').map(Number);
    return new Date(a, m - 1, d).toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'short' });
  }

  private abrirHistorial(): void {
    this.mostrarHistorial.set(true);
    if (this.historial().length === 0) {
      this.cargandoHistorial.set(true);
      this.api.getHistorial(30).subscribe({
        next: (res) => {
          this.historial.set(this.agruparHistorial(res.series ?? []));
          this.cargandoHistorial.set(false);
        },
        error: () => {
          this.mensaje.set('No se pudo cargar el historial. Revisa tu conexion.');
          this.cargandoHistorial.set(false);
          this.mostrarHistorial.set(false);
        }
      });
    }
  }

  /** Agrupa las series por fecha y muestra la mejor serie de cada ejercicio. */
  private agruparHistorial(series: SerieHistorial[]): Array<{ fecha: string; items: Array<{ ejercicio: string; mejor: string }> }> {
    const porFecha = new Map<string, Map<string, { e1rm: number; label: string }>>();
    for (const s of series) {
      const fecha = String(s.fecha_entreno).slice(0, 10);
      const peso = Number(s.peso_kg) || 0;
      const reps = Number(s.repeticiones) || 0;
      const e1rm = peso > 0 ? peso * (1 + Math.min(reps, 15) / 30) : reps;
      const esfuerzo = this.planSuave() ? caritaDe(Number(s.rpe)).cara : `@RPE ${Number(s.rpe) || '—'}`;
      const label = `${peso > 0 ? `${peso} kg × ${reps}` : `${reps} reps`} ${esfuerzo}`;
      if (!porFecha.has(fecha)) porFecha.set(fecha, new Map());
      const dia = porFecha.get(fecha)!;
      const prev = dia.get(s.ejercicio);
      if (!prev || e1rm > prev.e1rm) dia.set(s.ejercicio, { e1rm, label });
    }
    return Array.from(porFecha.entries()).map(([fecha, dia]) => ({
      fecha,
      items: Array.from(dia.entries()).map(([ejercicio, v]) => ({ ejercicio, mejor: v.label }))
    }));
  }

  // ----- Records personales (e1RM) + celebracion -----
  /** Detecta PRs comparando el e1RM de hoy contra el record guardado. */
  private detectarPrs(items: SeriePayload[]): string[] {
    let prs: Record<string, number> = {};
    try {
      prs = JSON.parse(localStorage.getItem('prs') ?? '{}');
    } catch {
      prs = {};
    }
    const hoy = new Map<string, number>();
    for (const it of items) {
      const peso = Number(it.peso_kg) || 0;
      const reps = Number(it.repeticiones) || 0;
      if (peso <= 0 || reps <= 0) continue;
      const e1rm = peso * (1 + Math.min(reps, 15) / 30);
      if (e1rm > (hoy.get(it.ejercicio) ?? 0)) hoy.set(it.ejercicio, e1rm);
    }
    const nuevos: string[] = [];
    for (const [ej, e1rm] of hoy) {
      const record = prs[ej] ?? 0;
      if (record > 0 && e1rm > record + 0.01) nuevos.push(ej);
      if (e1rm > record) prs[ej] = Math.round(e1rm * 100) / 100;
    }
    try {
      localStorage.setItem('prs', JSON.stringify(prs));
    } catch {
      /* noop */
    }
    return nuevos;
  }

  /** Lluvia de confeti (sin librerias): piezas CSS que caen y se autodestruyen. */
  private celebrar(): void {
    const cont = document.createElement('div');
    cont.className = 'confetti';
    const colores = ['#aaff00', '#7d51fe', '#5920ff', '#ffffff', '#7ab800']; // paleta violeta + lima
    for (let i = 0; i < 28; i++) {
      const p = document.createElement('span');
      p.className = 'confetti-piece';
      p.style.left = Math.random() * 100 + 'vw';
      p.style.background = colores[i % colores.length];
      p.style.animationDelay = Math.random() * 0.6 + 's';
      p.style.animationDuration = 1.8 + Math.random() * 1.2 + 's';
      cont.appendChild(p);
    }
    document.body.appendChild(cont);
    setTimeout(() => cont.remove(), 3600);
    if (navigator.vibrate) navigator.vibrate([120, 60, 120]);
  }

  cerrarTecnica(): void {
    this.tecnicaActiva.set(null);
  }

  // ----- Alternativas -----
  /** Entrenas en casa si el plan de hoy lleva ligas: cambia que se ofrece y como se llama el boton. */
  readonly enCasa = computed(() => this.ejercicios().some((e) => esLiga(e.ejercicio)));

  toggleAlternativas(ej: EjercicioVM): void {
    ej.mostrarAlt = !ej.mostrarAlt;
    if (ej.mostrarAlt) {
      // excluye solo los OTROS ejercicios de la rutina, no el actual
      const otros = new Set(
        this.ejercicios().filter((e) => e !== ej).map((e) => norm(e.ejercicio))
      );
      ej.alternativas = alternativasDe(ej.ejercicio, this.enCasa(), ej.tecnicas.some(esSuave)).filter((a) => !otros.has(norm(a.nombre)));
    }
  }

  // ----- "Usar siempre" -----
  private cargarPreferencias(): void {
    try {
      this.preferencias.set(JSON.parse(localStorage.getItem('preferencias') ?? '{}'));
    } catch {
      /* noop */
    }
    this.api.getPreferencias().subscribe({
      next: (res) => {
        const m: Record<string, string> = {};
        for (const p of res.preferencias ?? []) m[norm(p.reemplazo)] = p.original;
        this.guardarPreferenciasLocal(m);
      },
      error: () => undefined // sin conexion: vale la copia local
    });
  }

  private guardarPreferenciasLocal(m: Record<string, string>): void {
    this.preferencias.set(m);
    try {
      localStorage.setItem('preferencias', JSON.stringify(m));
    } catch {
      /* noop */
    }
  }

  /** Ejercicio ORIGINAL del plan para esta tarjeta (si ya es un reemplazo tuyo). */
  originalDe(ej: EjercicioVM): string | null {
    return this.preferencias()[norm(ej.ejercicio)] ?? null;
  }

  /** Cambia el ejercicio hoy Y en los planes siguientes (el motor lo respeta). */
  usarSiempre(ej: EjercicioVM, alt: Alternativa): void {
    const original = this.originalDe(ej) ?? ej.ejercicio;
    this.elegirAlternativa(ej, alt);
    this.guardarEnCurso();
    this.api.guardarPreferencia({ original, reemplazo: alt.nombre }).subscribe({
      next: () => {
        const m = { ...this.preferencias() };
        for (const k of Object.keys(m)) if (m[k] === original) delete m[k];
        m[norm(alt.nombre)] = original;
        this.guardarPreferenciasLocal(m);
        this.mensaje.set(`✓ Desde el próximo plan usarás ${alt.nombre} en lugar de ${original}.`);
      },
      error: () => this.mensaje.set('Hoy se cambió, pero no se pudo guardar para siempre (sin conexión). Inténtalo de nuevo.')
    });
  }

  /** Quita la preferencia: vuelve el ejercicio original del plan (hoy y despues). */
  volverAlOriginal(ej: EjercicioVM): void {
    const original = this.originalDe(ej);
    if (!original) return;
    this.api.guardarPreferencia({ original, baja: true }).subscribe({
      next: () => {
        const m = { ...this.preferencias() };
        delete m[norm(ej.ejercicio)];
        this.guardarPreferenciasLocal(m);
        this.elegirAlternativa(ej, { nombre: original, musculos: musculosDe(original) });
        this.guardarEnCurso();
        this.mensaje.set(`✓ Vuelve ${original} a tu plan.`);
      },
      error: () => this.mensaje.set('No se pudo quitar la preferencia (sin conexión). Inténtalo de nuevo.')
    });
  }

  elegirAlternativa(ej: EjercicioVM, alt: Alternativa): void {
    const otra = this.ejercicios().find((x) => x.pareja?.nombre === ej.ejercicio);
    if (otra?.pareja) otra.pareja = { ...otra.pareja, nombre: alt.nombre };
    ej.ejercicio = alt.nombre;            // cambia TODA la tarjeta (todas sus series)
    ej.musculos = alt.musculos;
    ej.barra = barraDe(alt.nombre);
    // el peso del original no sirve de lastre: un ejercicio con tu cuerpo empieza sin peso extra
    if (this.esLastre(ej)) ej.series.filter((s) => !s.hecho).forEach((s) => ((s.peso = 0), (s.manual = false)));
    ej.miNota = this.notasUsuario[norm(alt.nombre)] ?? '';
    // las notas del motor hablaban del ejercicio original (su peso anterior...)
    ej.notasMotor = [];
    ej.mostrarAlt = false;
  }

  // ----- Series -----
  ajustar(serie: SerieVM, campo: 'peso' | 'reps', delta: number, ej?: EjercicioVM): void {
    // con barra el salto minimo real es 2.5 kg (el disco mas chico, 1.25, por lado);
    // con ligas, un tubo de 10 lb (4.5 kg)
    const paso = campo === 'peso' ? (ej?.barra ? 2.5 : ej && esLiga(ej.ejercicio) ? 4.5 : 1.25) : 1;
    serie[campo] = Math.max(0, Number((serie[campo] + delta * paso).toFixed(2)));
    if (campo === 'peso') serie.manual = true;
    this.guardarEnCurso();
  }

  // ----- Autorregulacion dentro de la sesion -----
  /** Al completar una serie: corrige el peso de las SIGUIENTES si el RPE real se
   *  alejo claramente del objetivo, y recalcula el back-off desde el Top Set REAL.
   *  No toca series que el usuario ya edito a mano. */
  private autorregular(ej: EjercicioVM, s: SerieVM): void {
    const i = ej.series.indexOf(s);
    const libres = (x: SerieVM) => !x.hecho && !x.manual && x.peso > 0;
    const paso = pasoCarga(ej.ejercicio, s.peso);

    // en dominadas o fondos con lastre el peso es solo el disco: el back-off del plan ya cuenta tu cuerpo
    if (/top set/i.test(s.tecnica ?? '') && s.peso > 0 && !this.esAsistida(ej) && !esPesoCorporal(ej.ejercicio)) {
      const backs = ej.series.filter((x) => /back/i.test(x.tecnica ?? '') && libres(x));
      const reps = backs[0]?.repsMax ?? backs[0]?.repsMin ?? 10;
      const nuevo = cargaBackoffRts({ pesoTop: s.peso, repsTop: s.reps, rpeTop: s.rpe, repsBackoff: reps, paso,
        barra: ej.barra, rpeBackoff: this.diaSuave() ? 7 : 8 });
      if (backs.length && backs.some((b) => b.peso !== nuevo)) {
        const sube = nuevo >= backs[0].peso;
        backs.forEach((b) => (b.peso = nuevo));
        ej.aviso = { texto: `${sube ? '↑' : '↓'} Back-off a ${nuevo} kg, según tu Top Set (${s.peso} kg × ${s.reps}, RPE ${s.rpe})`, sube };
      }
    }

    const siguientes = ej.series.slice(i + 1).filter((x) => libres(x) && x.tecnica === s.tecnica);
    if (!siguientes.length) return;
    const aj = ajusteIntraSesion({
      peso: s.peso, reps: s.reps, rpe: s.rpe, repsMin: s.repsMin, repsMax: s.repsMax,
      rpeObjetivoMax: rpeMaxDe(this.rpeObjetivo(s, i === ej.series.length - 1)),
      tecnica: s.tecnica, alFallo: s.alFallo, barra: ej.barra, paso, liga: esLiga(ej.ejercicio)
    });
    if (!aj) return;
    if (aj.masReps) {
      ej.aviso = { texto: `↑ Mismo tubo y mas reps en las siguientes (hasta 30) · ${aj.motivo}`, sube: true };
      return;
    }
    if (this.esAsistida(ej)) {
      // asistida: "subir la carga" es QUITAR ayuda (y al reves), de 5 en 5
      const ayuda = Math.max(0, s.peso + (aj.sube ? -5 : 5));
      siguientes.forEach((x) => (x.peso = ayuda));
      ej.aviso = { texto: `${aj.sube ? '↑' : '↓'} Siguientes series con ayuda ${ayuda} kg · ${aj.motivo}`, sube: aj.sube };
      return;
    }
    siguientes.forEach((x) => (x.peso = aj.peso));
    ej.aviso = { texto: `${aj.sube ? '↑' : '↓'} Siguientes series a ${aj.peso} kg · ${aj.motivo}`, sube: aj.sube };
  }

  // ----- Reloj de la sesion -----
  readonly minutosSesion = signal<number | null>(null);
  private relojSesion: ReturnType<typeof setInterval> | null = null;

  private marcarInicioSesion(): void {
    if (!localStorage.getItem('inicio-' + this.fecha)) {
      try {
        localStorage.setItem('inicio-' + this.fecha, String(Date.now()));
      } catch {
        /* noop */
      }
    }
    this.arrancarReloj();
  }

  private arrancarReloj(): void {
    this.tickReloj();
    if (!this.relojSesion && !this.yaGuardadoHoy()) this.relojSesion = setInterval(() => this.tickReloj(), 30000);
  }

  private tickReloj(): void {
    const ini = Number(localStorage.getItem('inicio-' + this.fecha) || 0);
    if (!ini) return this.minutosSesion.set(null);
    const fin = Number(localStorage.getItem('fin-' + this.fecha) || 0) || Date.now();
    this.minutosSesion.set(Math.max(0, Math.round((fin - ini) / 60000)));
  }

  private pararReloj(): void {
    try {
      if (!localStorage.getItem('fin-' + this.fecha)) localStorage.setItem('fin-' + this.fecha, String(Date.now()));
    } catch {
      /* noop */
    }
    this.tickReloj();
    if (this.relojSesion) clearInterval(this.relojSesion);
    this.relojSesion = null;
  }

  // ----- Calculadora de discos -----
  /** Discos por lado para el peso de la serie; null si no es de barra o no hace falta. */
  cargaDe(ej: EjercicioVM, peso: number): Carga | null {
    return ej.barra ? discosPorLado(peso, ej.barra) : null;
  }

  discosRampa(peso: number, barra: number): Carga | null {
    return discosPorLado(peso, barra);
  }

  textoCarga(c: Carga): string {
    return textoDiscos(c);
  }

  /** Ligas: que tubos enganchar para ese peso ("30 + 20 lb"). */
  esLigaVM(ej: EjercicioVM): boolean {
    return esLiga(ej.ejercicio);
  }

  tubos(ej: EjercicioVM, peso: number): Tubos | null {
    return peso > 0 && esLiga(ej.ejercicio) ? tubosDe(peso) : null;
  }

  textoDeTubos(t: Tubos): string {
    return textoTubos(t);
  }

  /** Mancuernas (peso TOTAL de las dos): "2 × 12.5 kg" para saber que agarrar. */
  porMancuerna(ej: EjercicioVM, peso: number): string | null {
    if (!peso || !ej.ejercicio.toLowerCase().includes('mancuerna')) return null;
    const m = Math.round((peso / 2) * 100) / 100;
    return `2 × ${m} kg`;
  }

  // ----- Pantalla siempre encendida -----
  /** Hay un entreno empezado y sin guardar: es cuando la pantalla no debe apagarse. */
  private entrenoEnCurso(): boolean {
    return !this.yaGuardadoHoy() && this.progreso().hechas > 0;
  }

  private async fijarPantalla(): Promise<void> {
    if (this.wakeLock || document.hidden || !('wakeLock' in navigator)) return;
    try {
      const wl = await navigator.wakeLock.request('screen');
      this.wakeLock = wl;
      this.pantallaFija.set(true);
      wl.addEventListener('release', () => {
        if (this.wakeLock === wl) this.wakeLock = null;
        this.pantallaFija.set(false);
      });
    } catch {
      /* bateria baja o el sistema lo niega: se sigue sin el */
    }
  }

  private soltarPantalla(): void {
    const wl = this.wakeLock;
    this.wakeLock = null;
    this.pantallaFija.set(false);
    wl?.release().catch(() => undefined);
  }

  setRpe(serie: SerieVM, rpe: number): void {
    serie.rpe = rpe;
  }

  /** Repite el peso y las reps de esta serie en todas las siguientes del ejercicio. */
  repetir(ej: EjercicioVM, index: number): void {
    const base = ej.series[index];
    for (let j = index + 1; j < ej.series.length; j++) {
      ej.series[j].peso = base.peso;
      ej.series[j].reps = base.reps;
      ej.series[j].rpe = base.rpe;
    }
  }

  hayPosteriores(ej: EjercicioVM, index: number): boolean {
    return index < ej.series.length - 1;
  }

  toggleSerie(ej: EjercicioVM, serie: SerieVM): void {
    serie.hecho = !serie.hecho;
    if (serie.hecho) serie.abierta = false; // al completarla se pliega y pasa la siguiente
    this.recalcularProgreso();
    if (serie.hecho) {
      if (this.progreso().pct === 100) this.cancelarTimer();           // ya no hay serie que esperar
      else if (!ej.medida.cardio) this.descansar(ej, serie);   // tras correr no hay "siguiente serie"
      this.fijarPantalla();
      this.marcarInicioSesion();
      this.autorregular(ej, serie);
      almacen.pedirPersistencia();
      this.alSiguiente(ej);
    }
    this.guardarEnCurso();
  }

  // ----- Estructura "Atleta": una serie a la vez -----
  /** Primera serie pendiente del ejercicio: la que se muestra en grande. */
  serieActiva(ej: EjercicioVM): SerieVM | null {
    return ej.series.find((s) => !s.hecho) ?? null;
  }

  /** La activa siempre esta desplegada; las demas, solo si se abrieron a mano. */
  serieAbierta(ej: EjercicioVM, s: SerieVM): boolean {
    return s.abierta || s === this.serieActiva(ej);
  }

  alternarSerie(s: SerieVM): void {
    s.abierta = !s.abierta;
  }

  /** "A - Fuerza maxima" -> "Fuerza": la pastilla del bloque, corta. */
  bloqueCorto(b: string | null): string {
    const t = (b || '').replace(/^[ABC]\s*-\s*/, '');
    return /fuerza/i.test(t) ? 'Fuerza' : /volumen/i.test(t) ? 'Volumen' : /aislam/i.test(t) ? 'Aislamiento' : t || 'Bloque';
  }

  /** Convencion del usuario: las mancuernas se registran como PESO TOTAL de las dos. */
  unidadPeso(ej: EjercicioVM): string {
    if (this.esAsistida(ej)) return 'kg ayuda';
    if (esLiga(ej.ejercicio)) return 'kg · tubos';
    return ej.ejercicio.toLowerCase().includes('mancuerna') ? 'kg total' : 'kg';
  }

  /** Dominadas, fondos en banco...: lo que se anota es solo el peso EXTRA (el motor
   *  suma tu cuerpo). En una maquina sentado va en "Peso": ahi tu cuerpo no cuenta. */
  esLastre(ej: EjercicioVM): boolean {
    return esPesoCorporal(ej.ejercicio) && !this.esAsistida(ej);
  }

  /** Maquina asistida (el motor la marca "(Asistida)"): el peso es la AYUDA,
   *  asi que menos kg = mas dificil y todo ajuste va al reves. */
  esAsistida(ej: EjercicioVM): boolean {
    return /\(asistida\)/i.test(ej.ejercicio);
  }

  /** Anillo de progreso de la cabecera (r = 20 -> circunferencia 2*pi*20). */

  ejercicioHecho(ej: EjercicioVM): boolean {
    return ej.series.every((s) => s.hecho);
  }

  // ----- Cronometro (basado en timestamp: sobrevive el segundo plano) -----
  iniciarDescanso(serie: SerieVM, nombre: string): void {
    const seg = serie.descanso > 0 ? serie.descanso : 90;
    this.arrancarTimer(seg, nombre);
  }

  /** En superserie (modo 30/45 min) la primera pasa directo a la segunda y se descansa al cerrar la ronda. */
  private descansar(ej: EjercicioVM, serie: SerieVM): void {
    if (!ej.pareja) return this.iniciarDescanso(serie, ej.ejercicio);
    const otra = this.ejercicios().find((x) => x.ejercicio === ej.pareja?.nombre);
    if (ej.pareja.primero && otra && this.serieActiva(otra)) {
      this.cancelarTimer();
      this.mensaje.set(`Superserie: pasa directo a ${otra.ejercicio}.`);
      return;
    }
    this.arrancarTimer(DESCANSO_PAR_SEG, ej.ejercicio);
  }

  private arrancarTimer(seg: number, nombre: string): void {
    this.finAt = Date.now() + seg * 1000;
    this.alarmaSonada = false;
    this.tmrTotal.set(seg);
    this.tmrSeg.set(seg);
    this.tmrNombre.set(nombre);
    this.tmrActivo.set(true);
    this.persistirTimer();
    if (this.intervalo) clearInterval(this.intervalo);
    this.intervalo = setInterval(() => this.tick(), 500);
  }

  private tick(): void {
    const restante = Math.max(0, Math.round((this.finAt - Date.now()) / 1000));
    this.tmrSeg.set(restante);
    if (restante <= 0) {
      if (this.intervalo) clearInterval(this.intervalo);
      this.intervalo = null;
      this.tmrActivo.set(false);
      if (!this.alarmaSonada) {
        this.alarmaSonada = true;
        this.alarma();
      }
      localStorage.removeItem('timer');
    }
  }

  sumarTiempo(s: number): void {
    this.finAt += s * 1000;
    this.tmrSeg.set(Math.max(0, Math.round((this.finAt - Date.now()) / 1000)));
    this.tmrTotal.update((v) => Math.max(v, this.tmrSeg()));
    if (!this.tmrActivo()) {
      this.tmrActivo.set(true);
      this.alarmaSonada = false;
      if (!this.intervalo) this.intervalo = setInterval(() => this.tick(), 500);
    }
    this.persistirTimer();
  }

  cancelarTimer(): void {
    if (this.intervalo) clearInterval(this.intervalo);
    this.intervalo = null;
    this.finAt = 0;
    this.tmrActivo.set(false);
    this.tmrSeg.set(0);
    localStorage.removeItem('timer');
  }

  private persistirTimer(): void {
    localStorage.setItem(
      'timer',
      JSON.stringify({ finAt: this.finAt, total: this.tmrTotal(), nombre: this.tmrNombre() })
    );
  }

  /** Reanuda el cronometro si quedo uno corriendo (ej. recarga o segundo plano). */
  private restaurarTimer(): void {
    try {
      const raw = localStorage.getItem('timer');
      if (!raw) return;
      const o = JSON.parse(raw) as { finAt: number; total: number; nombre: string };
      if (!o.finAt) return;
      if (o.finAt - Date.now() > 1000) {
        this.finAt = o.finAt;
        this.tmrTotal.set(o.total || 0);
        this.tmrNombre.set(o.nombre || '');
        this.alarmaSonada = false;
        this.tmrActivo.set(true);
        this.tmrSeg.set(Math.round((o.finAt - Date.now()) / 1000));
        this.intervalo = setInterval(() => this.tick(), 500);
      } else {
        localStorage.removeItem('timer');
      }
    } catch {
      /* noop */
    }
  }

  private alarma(): void {
    try {
      const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      const ctx = new Ctx();
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.connect(g);
      g.connect(ctx.destination);
      o.type = 'sine';
      o.frequency.value = 880;
      g.gain.setValueAtTime(0.0001, ctx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.3, ctx.currentTime + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.5);
      o.start();
      o.stop(ctx.currentTime + 0.55);
    } catch {
      /* noop */
    }
    if (navigator.vibrate) navigator.vibrate([200, 90, 200]);
  }

  // ----- Guardar (blindado: sin duplicados y sin perder entrenos) -----
  /** El boton de abajo: primero pregunta (cuantas series llevas y cuantas faltan). */
  pedirGuardar(): void {
    if (this.guardando() || this.esDiaDescanso() || this.esDiaDeporte()) return;
    this.confirmarGuardado.set(true);
  }

  guardar(): void {
    this.confirmarGuardado.set(false);
    if (this.guardando()) return; // anti doble-tap
    // Un dia de descanso o de deporte no tiene series que registrar. Antes el
    // boton seguia activo y guardaba el pseudo-ejercicio como sesion: en el
    // historial real aparecian "Descanso Activo" x4 y "Basquetbol" x1, que
    // contaban como dias entrenados para la deteccion de pausas.
    if (this.esDiaDescanso() || this.esDiaDeporte()) return;
    // Solo las series MARCADAS. Antes se mandaban todas: guardar a la mitad subia
    // las que faltaban con los valores del plan como si se hubieran hecho.
    const items: SeriePayload[] = [];
    for (const ej of this.ejercicios()) {
      const nota = ej.miNota.trim().slice(0, 200) || null;
      ej.series.filter((s) => s.hecho).forEach((s, i) => {
        items.push({
          plan_id: s.planId,
          ejercicio: ej.ejercicio,
          tecnica: s.tecnica,
          numero_serie: s.numeroSerie,
          peso_kg: s.peso,
          repeticiones: s.reps,
          rpe: s.rpe,
          // la nota va una vez por ejercicio; los tramos extra, en la de su serie
          notas: [i === 0 ? nota : null, textoTramos(s.reps, s.tramos)].filter(Boolean).join(' · ') || null
        });
      });
      if (nota) this.notasUsuario[norm(ej.ejercicio)] = nota;
    }
    try {
      localStorage.setItem('notasEjercicio', JSON.stringify(this.notasUsuario));
    } catch {
      /* noop */
    }

    if (!items.length) return;
    const completo = this.progreso().hechas >= this.progreso().total;
    const actualizar = this.yaGuardadoHoy();

    this.guardando.set(true);
    this.mensaje.set('');
    // reemplazar: siempre se mandan TODAS las hechas del dia, asi volver a guardar
    // (o el reenvio de la cola) actualiza en vez de duplicar
    this.api.guardarEntreno(this.fecha, items, true).subscribe({
      next: (res) => {
        this.registrarRacha();
        this.marcarGuardadoHoy(items.length);
        const prs = this.detectarPrs(items);
        if (!completo) {
          // guardado a la mitad: sigue el entreno (reloj, pantalla y foto en curso)
          this.guardando.set(false);
          this.guardarEnCurso(true);
          this.mensaje.set(`✓ Guardadas ${res.inserted} series. Sigue marcando: al terminar toca "Actualizar" abajo.`);
          this.reenviarPendientes();
          return;
        }
        this.soltarPantalla();
        this.pararReloj();
        almacen.borrar('enCurso');
        if (actualizar && !prs.length) {
          this.mensaje.set(`✓ Entreno actualizado: ${res.inserted} series.`);
        } else if (prs.length) {
          this.celebrar();
          this.mensaje.set(`🎉 ¡PR en ${prs.join(', ')}! Entreno guardado: ${res.inserted} series. Racha: ${this.racha()} ${this.racha() === 1 ? 'día' : 'días'}.`);
        } else {
          this.mensaje.set(`✓ Entreno guardado: ${res.inserted} series. Racha: ${this.racha()} ${this.racha() === 1 ? 'día' : 'días'}.`);
        }
        this.guardando.set(false);
        this.reenviarPendientes();
        this.abrirResumen(prs, false);
      },
      error: () => {
        // No se pierde nada: queda en el telefono y se reenvia solo
        this.encolar(this.fecha, items);
        almacen.borrar('enCurso');
        this.mensaje.set(`📥 Sin conexion: tu entreno (${items.length} series) quedo guardado en el telefono. Se reenviara solo al volver internet, o toca "Reintentar".`);
        this.guardando.set(false);
        this.abrirResumen(this.detectarPrs(items), true);
      }
    });
  }

  private marcarGuardadoHoy(series: number): void {
    this.yaGuardadoHoy.set(true);
    this.seriesGuardadas.set(series);
    try {
      localStorage.setItem('ultimoGuardado', this.fecha);
      localStorage.setItem('guardadoSeries', `${this.fecha}|${series}`);
    } catch {
      /* noop */
    }
  }

  // ----- Colas offline (IndexedDB, ver almacen.ts) -----
  /** Carga las colas del almacen durable. Migra (una vez) lo que hubiera en
   *  localStorage de versiones anteriores de la app, sin perder nada. */
  private async cargarColas(): Promise<void> {
    const migrar = async <T>(clave: string): Promise<T[]> => {
      let datos = (await almacen.leer<T[]>(clave)) ?? [];
      try {
        const viejo = JSON.parse(localStorage.getItem(clave) ?? '[]');
        if (Array.isArray(viejo) && viejo.length) {
          datos = [...datos, ...viejo];
          await almacen.guardar(clave, datos);
        }
        localStorage.removeItem(clave);
      } catch {
        /* noop */
      }
      return Array.isArray(datos) ? datos : [];
    };
    this.cola = await migrar<EntrenoPendiente>('colaEntrenos');
    this.colaFb = await migrar<FeedbackPendiente>('colaFeedback');
    this.pendientes.set(this.cola.length);
  }

  private leerCola(): EntrenoPendiente[] {
    return [...this.cola];
  }

  private escribirCola(cola: EntrenoPendiente[]): void {
    this.cola = cola;
    almacen.guardar('colaEntrenos', cola);
    this.pendientes.set(cola.length);
  }

  /** Guarda la foto del entreno en curso (series, pesos, marcas, alternativas,
   *  nota). Sin esto, si el sistema cerraba la app a mitad del entreno (iPhone
   *  al cambiar de app), se perdia todo lo marcado hasta pulsar Guardar.
   *  ya=true: sin esperar (al salir de la app); si no, se agrupan los cambios. */
  guardarEnCurso(ya = false): void {
    if (this.guardadoEnCursoProgramado) clearTimeout(this.guardadoEnCursoProgramado);
    const hacer = () => {
      this.guardadoEnCursoProgramado = null;
      const cards = this.ejercicios();
      // tras guardar a la mitad se sigue guardando la foto mientras haya series sin subir
      if (!cards.length || (this.yaGuardadoHoy() && this.porActualizar() === 0)
          || !cards.some((e) => e.series.some((s) => s.hecho))) return;
      const foto: EnCurso = {
        fecha: this.fecha,
        sesion: this.sesionMostrada,
        cards: cards.map((e) => ({
          plan: e.series[0]?.planId ?? 0,
          ejercicio: e.ejercicio,
          miNota: e.miNota,
          series: e.series.map((s) => ({ planId: s.planId, numeroSerie: s.numeroSerie, peso: s.peso,
            reps: s.reps, rpe: s.rpe, hecho: s.hecho, manual: s.manual, tramos: s.tramos, antes: s.antesDeSuave }))
        }))
      };
      almacen.guardar('enCurso', foto);
    };
    if (ya) hacer();
    else this.guardadoEnCursoProgramado = setTimeout(hacer, 400);
  }

  /** Si la app se cerro a mitad del entreno de HOY, lo deja como estaba. */
  private async restaurarEnCurso(): Promise<void> {
    const foto = await almacen.leer<EnCurso>('enCurso');
    if (!foto) return;
    if (foto.fecha !== this.fecha) {
      almacen.borrar('enCurso');          // de otro dia: ya no sirve
      return;
    }
    if (foto.sesion !== this.sesionMostrada) return;
    const hechasFoto = foto.cards.reduce((a, c) => a + c.series.filter((s) => s.hecho).length, 0);
    if (this.yaGuardadoHoy() && hechasFoto <= this.seriesGuardadas()) return;
    let restauradas = 0;
    for (const ej of this.ejercicios()) {
      const c = foto.cards.find((x) => x.plan === (ej.series[0]?.planId ?? -1));
      if (!c) continue;
      if (c.ejercicio !== ej.ejercicio) {
        // alternativa elegida en el gym: misma logica que elegirAlternativa
        ej.ejercicio = c.ejercicio;
        ej.musculos = musculosDe(c.ejercicio);
        ej.barra = barraDe(c.ejercicio);
        ej.notasMotor = [];
      }
      ej.miNota = c.miNota ?? ej.miNota;
      for (const s of ej.series) {
        const g = c.series.find((x) => x.planId === s.planId && x.numeroSerie === s.numeroSerie);
        if (!g) continue;
        Object.assign(s, { peso: g.peso, reps: g.reps, rpe: g.rpe, hecho: g.hecho, manual: g.manual, tramos: g.tramos ?? [] });
        if (g.antes) {
          // ya estaba en dia suave: el peso de la foto ya viene rebajado
          const tec = tecnicaSuave(g.antes.tecnica);
          const cambia = tec !== g.antes.tecnica;
          Object.assign(s, { antesDeSuave: g.antes, tecnica: tec, alFallo: cambia ? false : s.alFallo,
            etiqueta: cambia ? `Serie ${ej.series.indexOf(s) + 1}` : s.etiqueta,
            repsObjetivo: cambia && s.repsMin ? `${s.repsMin}${s.repsMax ? '-' + s.repsMax : ''} reps` : s.repsObjetivo });
        }
        if (g.hecho) restauradas++;
      }
    }
    if (restauradas) {
      this.ejercicios.set([...this.ejercicios()]);
      this.recalcularProgreso();
      this.mensaje.set(`↩ Recuperé tu entreno en curso: ${restauradas} series ya marcadas.`);
    }
  }

  private encolar(fecha: string, items: SeriePayload[]): void {
    // un solo pendiente por fecha: reenviar el mismo dia reemplaza, no duplica
    const cola = this.leerCola().filter((e) => e.fecha !== fecha);
    cola.push({ fecha, items });
    this.escribirCola(cola);
  }

  /** Reenvia los entrenos pendientes, uno por uno y en orden. */
  reenviarPendientes(): void {
    const cola = this.leerCola();
    this.pendientes.set(cola.length);
    if (!cola.length || this.reintentando()) return;
    this.reintentando.set(true);
    const e = cola[0];
    this.api.guardarEntreno(e.fecha, e.items, true).subscribe({
      next: (res) => {
        this.escribirCola(this.leerCola().filter((x) => x.fecha !== e.fecha));
        if (e.fecha === this.fecha) this.marcarGuardadoHoy(e.items.length);
        this.mensaje.set(`✓ Entreno pendiente del ${e.fecha} sincronizado (${res.inserted} series).`);
        this.reintentando.set(false);
        if (this.leerCola().length) this.reenviarPendientes();
      },
      error: () => {
        this.reintentando.set(false); // se reintenta al volver online o manualmente
      }
    });
  }
}
