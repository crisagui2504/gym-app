import { Injectable, signal } from '@angular/core';
import { Observable, forkJoin, from, of } from 'rxjs';
import { delay, map } from 'rxjs/operators';
import { environment } from '../environments/environment';
import { fechaLocal } from './entreno-data';
import type { CambioFila } from './accesorios';
import type { DiaReloj, EntrenoReloj } from './salud';
import type { AjustesTelefono, CheckinResponse, EjercicioPlan, FeedbackItem, HistorialResponse, HorarioResponse, MenuSemana, NutricionResponse, Pesaje, RutinaHoyResponse, SemanaResponse, SeriePayload } from './rutina-api.service';

/**
 * MODO DEMO (oculto): para ensenar la app sin tocar NADA real.
 * - Se entra con 5 toques al logo (o abriendo la app con ?demo=1).
 * - Los planes los genera el motor (VM, /demo/api) para el tipo de entreno que
 *   elijas, con las 5 semanas del mesociclo; si no hay servidor, usa el
 *   escenario de respaldo que viene dentro (python-engine/exportar_demo.py).
 * - Solo LEE de la API publica de la demo: lo que se "guarda" se olvida.
 * - localStorage e IndexedDB se sustituyen por memoria (ver activarAlmacenDemo):
 *   tus colas, records, racha y entreno en curso no se leen ni se escriben.
 */
export const ES_DEMO = typeof location !== 'undefined' && new URLSearchParams(location.search).has('demo');

/** localStorage de mentira (memoria): la demo no ve ni pisa el almacen real. */
export function activarAlmacenDemo(): void {
  const datos = new Map<string, string>();
  const falso: Storage = {
    get length() {
      return datos.size;
    },
    clear: () => datos.clear(),
    getItem: (k: string) => (datos.has(k) ? datos.get(k)! : null),
    key: (i: number) => Array.from(datos.keys())[i] ?? null,
    removeItem: (k: string) => void datos.delete(k),
    setItem: (k: string, v: string) => void datos.set(k, String(v))
  };
  Object.defineProperty(window, 'localStorage', { value: falso, configurable: true });
  (globalThis as unknown as { __GYM_DEMO__: boolean }).__GYM_DEMO__ = true;
}

export function entrarDemo(): void {
  location.href = location.pathname + '?demo=1';
}

export function salirDemo(): void {
  location.href = location.pathname;
}

/** Tipo de entreno de la demo (lo que el motor puede generar). */
export interface DemoConfig {
  enfoque: string;
  split: string;
  duracion: number;
}
export interface DemoOpciones {
  enfoques: Array<{ id: string; nombre: string }>;
  splits: Array<{ id: string; nombre: string }>;
  duraciones: number[];
  semanas: Array<{ n: number; nombre: string }>;
}
interface DemoEscenario {
  semanas: Record<string, Record<string, EjercicioPlan[]>>;
  historial: Array<{ dias_atras: number; ejercicio: string; tecnica: string; numero_serie: number;
    peso_kg: number; repeticiones: number; rpe: number }>;
}
interface DemoRespaldo {
  DEMO_OPCIONES: DemoOpciones;
  DEMO_ESCENARIO: DemoEscenario;
  DEMO_MENU: MenuSemana;
}

const POR_DEFECTO: DemoConfig = { enfoque: 'recomposicion', split: 'upper_lower', duracion: 75 };

/** Misma forma que RutinaApiService, pero sin tocar nada real. */
@Injectable()
export class DemoApiService {
  private readonly espera = 250; // como si hubiera red: se ven los "Cargando..."

  readonly opciones = signal<DemoOpciones | null>(null);
  readonly config = signal<DemoConfig>(this.leerUrl());
  readonly semana = signal(Math.min(5, Math.max(1, Number(new URLSearchParams(location.search).get('sem')) || 1)));
  readonly generando = signal(false);
  readonly aviso = signal('');
  private escenario: Promise<DemoEscenario> | null = null;
  private respaldo: Promise<DemoRespaldo> | null = null;

  constructor() {
    this.cargarRespaldo().then((r) => this.opciones() ?? this.opciones.set(r.DEMO_OPCIONES));
    this.pedir<DemoOpciones>('/opciones').then((o) => this.opciones.set(o)).catch(() => undefined);
  }

  /** Cambia el tipo de entreno y/o la semana del mesociclo (S1..S5). */
  cambiar(cambio: Partial<DemoConfig> & { semana?: number }): void {
    const { semana, ...cfg } = cambio;
    this.cambiosDemo = [];                       // eran de otro plan
    if (semana) this.semana.set(semana);
    if (Object.keys(cfg).length) {
      this.config.set({ ...this.config(), ...cfg });
      this.escenario = null;
    }
    const c = this.config();
    const q = new URLSearchParams({ demo: '1', enfoque: c.enfoque, split: c.split, duracion: String(c.duracion),
      sem: String(this.semana()) });
    history.replaceState(null, '', location.pathname + '?' + q.toString()); // recargar conserva lo elegido
  }

  private leerUrl(): DemoConfig {
    const q = new URLSearchParams(location.search);
    return { enfoque: q.get('enfoque') || POR_DEFECTO.enfoque, split: q.get('split') || POR_DEFECTO.split,
      duracion: Number(q.get('duracion')) || POR_DEFECTO.duracion };
  }

  /** Import dinamico: el respaldo no engorda la app normal (va en su propio archivo). */
  private cargarRespaldo(): Promise<DemoRespaldo> {
    return (this.respaldo ??= import('./demo.generado') as Promise<DemoRespaldo>);
  }

  private async pedir<T>(ruta: string, ms = 30000): Promise<T> {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), ms);
    try {
      const r = await fetch(environment.demoApi + ruta, { signal: ctl.signal });
      if (!r.ok) throw new Error(String(r.status));
      return (await r.json()) as T;
    } finally {
      clearTimeout(t);
    }
  }

  /** El escenario del tipo de entreno elegido: lo genera el motor (unos segundos la 1a vez). */
  private datos(): Promise<DemoEscenario> {
    if (this.escenario) return this.escenario;
    const c = this.config();
    const q = new URLSearchParams({ enfoque: c.enfoque, split: c.split, duracion: String(c.duracion) });
    this.generando.set(true);
    this.aviso.set('');
    this.escenario = this.pedir<DemoEscenario>('/escenario?' + q.toString())
      .catch(async () => {
        const r = await this.cargarRespaldo();
        const igual = c.enfoque === POR_DEFECTO.enfoque && c.split === POR_DEFECTO.split && c.duracion === POR_DEFECTO.duracion;
        this.aviso.set(igual ? '' : 'El motor (servidor) no respondió: se muestra el ejemplo guardado en la app.');
        return r.DEMO_ESCENARIO;
      })
      .finally(() => this.generando.set(false));
    return this.escenario;
  }

  private lunes(): Date {
    const d = new Date();
    d.setHours(12, 0, 0, 0);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
    return d;
  }

  getRutinaHoy(fecha = new Date()): Observable<RutinaHoyResponse> {
    const dia = ((fecha.getDay() + 6) % 7) + 1;
    const lunes = fechaLocal(this.lunes());
    return from(this.datos()).pipe(
      map((e): RutinaHoyResponse => {
        const rutina = this.filasDemo(e).filter((f) => f.dia_semana === dia).sort((a, b) => a.orden - b.orden)
          .map((f) => ({ ...f, semana_inicio: lunes }));
        return { ok: true, fecha: fechaLocal(fecha), semana_inicio: lunes, dia_semana: dia, rutina };
      }),
      delay(this.espera)
    );
  }

  /** La semana con los accesorios que se movieron (igual que los guarda el servidor). */
  private filasDemo(e: DemoEscenario, movidas = true) {
    const dias = e.semanas[this.semana()] ?? {};
    const nombre = (d: number) => dias[d]?.[0]?.nombre_dia ?? '';
    return Object.entries(dias).flatMap(([d, filas]) => filas.map((f) => {
      const c = movidas ? this.cambiosDemo.find((x) => x.id === f.id) : undefined;
      return c ? { ...f, dia_semana: c.dia, orden: c.orden, nombre_dia: nombre(c.dia), notas: c.nota ?? f.notas } : { ...f, dia_semana: Number(d) };
    }));
  }

  getHistorial(dias = 30): Observable<HistorialResponse> {
    const lunes = this.lunes();
    return from(this.datos()).pipe(
      map((e): HistorialResponse => {
        const series = e.historial.filter((s) => s.dias_atras <= dias + 7).map((s) => {
          const f = new Date(lunes);
          f.setDate(f.getDate() - s.dias_atras);
          return { fecha_entreno: fechaLocal(f), ejercicio: s.ejercicio, tecnica: s.tecnica, numero_serie: s.numero_serie,
            peso_kg: s.peso_kg, repeticiones: s.repeticiones, rpe: s.rpe };
        }).sort((a, b) => (a.fecha_entreno < b.fecha_entreno ? 1 : -1));
        return { ok: true, dias, series };
      }),
      delay(this.espera)
    );
  }

  guardarEntreno(_fecha: string, items: SeriePayload[], _reemplazar = false): Observable<{ ok: boolean; inserted: number }> {
    return of({ ok: true, inserted: items.length }).pipe(delay(this.espera));
  }

  getNotas(): Observable<{ ok: boolean; notas: Array<{ ejercicio: string; notas: string; fecha_entreno: string }> }> {
    return of({ ok: true, notas: [] });
  }

  guardarFeedback(_fecha: string, items: FeedbackItem[]): Observable<{ ok: boolean; guardadas: number }> {
    return of({ ok: true, guardadas: items.length });
  }

  guardarPreferencia(_body: unknown): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  getPreferencias(): Observable<{ ok: boolean; preferencias: Array<{ original: string; reemplazo: string }> }> {
    return of({ ok: true, preferencias: [] });
  }

  guardarSuscripcion(_sub: unknown): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  /** Nutricion del atleta virtual (75 kg, recomposicion: 1.8-2.2 g/kg). Nada se guarda. */
  getNutricion(dias = 14): Observable<NutricionResponse> {
    const lunes = this.lunes();
    const historial = Array.from({ length: Math.min(dias, 6) }, (_, i) => {
      const f = new Date(lunes);
      f.setDate(f.getDate() - (i + 1));
      return { fecha: fechaLocal(f), proteina_g: [128, 141, 150, 119, 137, 146][i], porciones: {} };
    }).reverse();
    return of({ ok: true, meta: { proteina_min: 135, proteina_max: 165, kcal: 2480, peso: 75, enfoque: 'recomposicion' },
                dias: historial }).pipe(delay(this.espera));
  }

  /** Menu del atleta virtual (generado con precios de referencia, viene dentro de la app). */
  getMenu(_fecha = new Date()): Observable<{ ok: boolean; menu: MenuSemana | null }> {
    // las fechas del menu de muestra se mueven a ESTA semana (si no, "Lo comí" nunca aparece)
    const lunes = this.lunes();
    return from(this.cargarRespaldo()).pipe(
      map((r) => {
        const dias = r.DEMO_MENU.dias.map((d) => {
          const f = new Date(lunes);
          f.setDate(f.getDate() + d.dia - 1);
          return { ...d, fecha: fechaLocal(f) };
        });
        return { ok: true, menu: { ...r.DEMO_MENU, semana_inicio: fechaLocal(lunes), dias } };
      }),
      delay(this.espera)
    );
  }

  guardarProteina(_fecha: string, _g: number, _porciones: Record<string, number>): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  /** En la demo el "no me gusta" y los ❤️ viven solo en este telefono. */
  guardarNoMeGusta(_tipo: 'receta' | 'alimento', _id: string, _baja = false): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  getFavoritos(): Observable<{ ok: boolean; recetas: string[] }> {
    return of({ ok: false, recetas: [] });
  }

  guardarFavorito(_id: string, _baja = false): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  /** Check-in del atleta virtual: baja un poco rapido en recomposicion -> +150 kcal. Solo memoria. */
  private pendienteDemo: number | null = null;

  getCheckin(): Observable<CheckinResponse> {
    return of<CheckinResponse>({
      ok: true, actualizado_en: null,
      pendiente: this.pendienteDemo ? { delta: this.pendienteDemo, pedido: new Date().toISOString() } : null,
      evaluacion: {
        fecha: fechaLocal(new Date()), estado: 'subir', kcal_delta: 150, tendencia: -0.62, objetivo: [-0.5, 0],
        dias_restantes: 0, enfoque: 'recomposicion', kcal: 2480, kcal_base: 2480, kcal_ajuste: 0, peso: 75, cintura_sem: -0.3,
        proteina: { promedio: 137, dias: 6, en_meta: 4, meta: 135 }, creatina_dias: 5,
        consejo: 'sugerencia: +150 kcal/día (aplícalo en el check-in de Nutri)',
        tendencia_ewma: -0.58, peso_ewma: 74.8,
        tdee: { tdee: 2930, ingesta_media: 2450, meta_kcal: 2480, desvio_meta: -30, dias_completos: 11, ventana_dias: 14,
                diagnostico: 'metabolismo' }
      }
    }).pipe(delay(this.espera));
  }

  aplicarAjuste(body: { kcal_delta: number } | { cancelar: true }): Observable<{ ok: boolean }> {
    this.pendienteDemo = 'cancelar' in body ? null : body.kcal_delta;
    return of({ ok: true }).pipe(delay(this.espera));
  }

  /** Pesajes del atleta virtual (bajando ~0.25 kg/sem) + lo que anotes en la demo, solo en memoria. */
  private readonly pesosDemo = new Map<string, Pesaje>();

  getPeso(dias = 60): Observable<{ ok: boolean; pesos: Pesaje[] }> {
    const hoy = new Date();
    hoy.setHours(12, 0, 0, 0);
    const base = new Map<string, Pesaje>();
    for (let i = 20; i >= 1; i--) {
      if (i % 6 === 0) continue;                       // algun dia sin pesarse, como en la vida real
      const f = new Date(hoy);
      f.setDate(f.getDate() - i);
      const ruido = [0.3, -0.2, 0.1, -0.3, 0.2][i % 5];
      base.set(fechaLocal(f), { fecha: fechaLocal(f), peso: Math.round((75 + i * 0.036 + ruido) * 10) / 10,
                                cintura: i % 7 === 0 ? Math.round((84 + i * 0.03) * 10) / 10 : null });
    }
    for (const [k, v] of this.pesosDemo) base.set(k, v);
    const pesos = [...base.values()].filter((p) => (hoy.getTime() - new Date(p.fecha + 'T12:00').getTime()) / 864e5 <= dias)
      .sort((a, b) => (a.fecha < b.fecha ? -1 : 1));
    return of({ ok: true, pesos }).pipe(delay(this.espera));
  }

  guardarPeso(fecha: string, peso: number, cintura: number | null): Observable<{ ok: boolean }> {
    this.pesosDemo.set(fecha, { fecha, peso, cintura: cintura ?? this.pesosDemo.get(fecha)?.cintura ?? null });
    return of({ ok: true }).pipe(delay(this.espera));
  }

  /** En la demo el reloj se lee igual (en el telefono) pero no se sube nada. */
  guardarReloj(body: { dias: DiaReloj[]; entrenos: EntrenoReloj[] }): Observable<{ ok: boolean; dias: number; entrenos: number }> {
    return of({ ok: true, dias: body.dias.length, entrenos: body.entrenos.length }).pipe(delay(this.espera));
  }

  private horarioDemo: number[] | null = null;
  private cambiosDemo: CambioFila[] = [];

  getHorario(semanaInicio: string): Observable<HorarioResponse> {
    return from(this.datos()).pipe(map((e) => ({
      ok: true, semana_inicio: semanaInicio, orden: this.horarioDemo,
      originales: this.filasDemo(e, false).filter((f) => this.cambiosDemo.some((c) => c.id === f.id))
    })));
  }

  getSemana(semanaInicio: string): Observable<SemanaResponse> {
    const [a, m, d] = semanaInicio.split('-').map(Number);
    return forkJoin({
      dias: forkJoin([0, 1, 2, 3, 4, 5, 6].map((i) => this.getRutinaHoy(new Date(a, m - 1, d + i)).pipe(map((r) => r.rutina)))),
      horario: this.getHorario(semanaInicio)
    }).pipe(map((x) => ({ ok: true, semana_inicio: semanaInicio, ...x })));
  }

  getAjustes(): Observable<AjustesTelefono> {
    return of({ menu_presupuesto: 700, menu_adultos: 1, duracion_min: 75 });
  }

  guardarAjustes(): Observable<{ ok: boolean }> {
    return of({ ok: true });
  }

  guardarHorario(semanaInicio: string, orden: number[] | null, cambios?: CambioFila[]): Observable<HorarioResponse> {
    this.horarioDemo = orden ? [...orden] : null;
    if (cambios) this.cambiosDemo = cambios;
    return of({ ok: true, semana_inicio: semanaInicio, orden: this.horarioDemo, aplicados: cambios?.length });
  }
}
