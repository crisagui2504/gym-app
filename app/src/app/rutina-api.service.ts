import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, map } from 'rxjs';
import { environment } from '../environments/environment';
import { claveApi } from './acceso';
import { fechaLocal } from './entreno-data';
import type { CambioFila, FilaPlan } from './accesorios';
import type { DiaReloj, EntrenoReloj } from './salud';

export interface EjercicioPlan {
  id: number;
  nombre_dia: string;
  bloque: string | null;
  orden: number;
  ejercicio: string;
  tecnica: string | null;
  series_objetivo: string;
  reps_min: number | null;
  reps_max: number | null;
  descanso_seg: number | null;
  peso_sugerido: string | null;
  notas: string | null;
}

export interface RutinaHoyResponse {
  ok: boolean;
  fecha: string;
  semana_inicio: string;
  dia_semana: number;
  rutina: EjercicioPlan[];
}

/** La semana en una sola visita (cloudflare/worker.mjs, get_semana). */
export interface SemanaResponse {
  ok: boolean;
  semana_inicio: string;
  dias: EjercicioPlan[][];
  horario: HorarioResponse;
}

/** Lo que se cambia desde el telefono, en Perfil. */
export interface AjustesTelefono {
  menu_presupuesto: number;
  menu_adultos: number;
  duracion_min: number;
}

export interface SerieHistorial {
  fecha_entreno: string;
  ejercicio: string;
  tecnica: string | null;
  numero_serie: number | string;
  peso_kg: number | string;
  repeticiones: number | string;
  rpe: number | string;
}

export interface HistorialResponse {
  ok: boolean;
  dias: number;
  series: SerieHistorial[];
}

export interface SeriePayload {
  plan_id: number;
  ejercicio: string;
  tecnica: string | null;
  numero_serie: number;
  peso_kg: number;
  repeticiones: number;
  rpe: number;
  notas?: string | null;
}

/** Respuesta de la encuesta de la sesion (ver infinityfree/api/feedback_tabla.php). */
export interface FeedbackItem {
  tipo: 'musculo' | 'ejercicio' | 'dia';
  clave: string;               // id del musculo o nombre del ejercicio
  bombeo?: number | null;      // 1 poco | 2 bueno | 3 brutal
  carga?: number | null;       // 1 facil | 2 justa | 3 demasiado (tipo 'dia': energia / sueno, 1 bien .. 3 mal)
  agujetas?: number | null;    // 1 nada | 2 sanaron justo | 3 aun duelen
  dolor?: number | null;       // 1 = molestia articular
}

/** Nutricion (ver infinityfree/api/nutricion_tabla.php y python-engine/nutricion.py). */
export interface NutricionResponse {
  ok: boolean;
  meta: { proteina_min: number | string; proteina_max: number | string; kcal: number | string | null;
          peso: number | string | null; enfoque: string | null } | null;
  dias: Array<{ fecha: string; proteina_g: number; porciones: Record<string, number> }>;
}

/** Check-in semanal que sube el motor (python-engine/nutricion.py checkin). */
export interface Checkin {
  fecha: string;
  estado: 'pocos_datos' | 'esperando' | 'en_rango' | 'recomposicion' | 'subir' | 'bajar' | 'pasos' | 'adherencia';
  kcal_delta: number;
  /** Pasos del reloj: promedio de 7 dias contra las 3 semanas previas (null sin reloj). */
  pasos?: { semana: number; antes: number; cambio: number } | null;
  tendencia: number | null;          // % del peso por semana
  tendencia_ewma?: number | null;    // % por semana sobre peso suavizado (EWMA)
  peso_ewma?: number | null;         // peso suavizado actual (kg)
  tdee?: {
    tdee: number;
    ingesta_media: number;
    meta_kcal: number;
    desvio_meta: number;
    dias_completos: number;
    ventana_dias: number;
    diagnostico: 'adherencia_alta' | 'adherencia_baja' | 'metabolismo';
  } | null;
  objetivo: [number, number];        // % por semana que busca tu enfoque
  dias_restantes: number;
  enfoque: string;
  kcal: number;
  kcal_base: number;
  kcal_ajuste: number;
  peso: number;
  cintura_sem: number | null;
  proteina: { promedio: number | null; dias: number; en_meta: number; meta: number };
  creatina_dias: number;
  consejo: string;
  aplicado?: { delta: number; fecha: string };
  descartado?: number;
}
export interface CheckinResponse {
  ok: boolean;
  evaluacion: Checkin | null;
  pendiente: { delta: number; pedido: string } | null;
  actualizado_en: string | null;
}

/** Un pesaje por dia (infinityfree/api/peso_tabla.php); cintura opcional. */
export interface Pesaje {
  fecha: string;
  peso: number;
  cintura: number | null;
}

/** Menu semanal barato (python-engine/menu.py), tal cual lo genera el motor. */
export interface MenuComida {
  tiempo: string;
  receta: string;
  nombre: string;
  como: string;
  ingredientes: Array<{ id: string; nombre: string; g: number; texto: string }>;
  kcal: number;
  prot: number;
  carb?: number;
  grasa?: number;
  costo: number;
  alternativas?: MenuComida[];     // para "Cambiar" (parecidas en kcal y proteina)
  /** Paso a paso de la receta (python-engine/pasos_mx.py). */
  pasos?: string[];
  /** Dia de cocina: se cocina para hoy y manana (porciones). */
  rinde?: number;
  /** Sobras: es la comida que se cocino ese dia (la app la cambia junto con ese dia). */
  sobras?: { de: string; dia: string };
  /** Comida libre planificada: sin ingredientes en la lista del super. */
  libre?: boolean;
  /** Es una de tus ❤️, o se parece a esta (nombre de la favorita). */
  favorita?: boolean;
  parecida_a?: string;
}
/** Un producto real (python-engine/productos_mx.py): tienda, nombre, contenido, precio. */
export interface ProductoMenu {
  t: string;            // tienda: mercado | tortilleria | 3b | walmart | chedraui | sams
  n: string;
  g: number;            // contenido como se compra (a granel: 1000, precio por kg)
  p: number | null;     // sin precio en linea: null (3B)
  gr: boolean;          // a granel, en pasos de "paso" g
  paso: number;
  r: number;            // parte que se come
}
/** Fila de la lista del super (paquetes enteros de la tienda mas conveniente). */
export interface FilaListaMenu {
  id: string;
  nombre: string;
  compra: string;
  costo: number;
  fuente: string;
  g?: number;
  tienda?: string;
  producto?: string;
  sobra?: string;
  queda?: number;
  otras?: Array<{ tienda: string; producto: string; costo: number }>;
  sin_precio?: string[];
}
export interface MenuDia {
  dia: number;
  nombre: string;
  fecha: string;
  comidas: MenuComida[];
  tipo?: string;        // pesas | deporte | cardio | descanso (las kcal se reparten segun el gasto)
  kcal_meta?: number;
  carb?: number;        // g planeados del dia
  grasa?: number;
  kcal: number;
  prot: number;
  costo: number;
  /** Solo DASH: gramos de sal que caben ese dia para cocinar (el limite es de todo el dia). */
  sal_g?: number | null;
}
export interface MenuSemana {
  semana_inicio: string;
  meta: { kcal: number; proteina_min: number; proteina_max: number };
  dias: MenuDia[];
  lista: FilaListaMenu[];
  /** Lo que pagas en la tienda (paquetes enteros) y, de eso, lo que rinde para otras semanas. */
  costo_caja?: number;
  despensa?: number;
  tiendas?: Array<{ id: string; nombre: string }>;
  tiendas_usadas?: string[];
  /** La comida se cocina para 2 dias. */
  sobras?: boolean;
  costo_semana: number;
  costo_dia: number;
  kcal_prom: number;
  prot_prom: number;
  avisos: string[];
  nota: string;
  cocina?: Array<{ cuando: string; para: string; tareas: Array<{ id: string; texto: string }> }>;
  alimentos?: Record<string, { nombre: string; precio_kg: number; compra: string; g_compra: number;
                               piezas: string[]; seco_por_taza: number; grupo: string;
                               unidad?: string; g_unidad?: number; propio?: boolean; dura?: number;
                               /** true: lo que sobra solo aguanta congelado (carne, pan, una lata abierta); false: no se congela. */
                               congela?: boolean; productos?: ProductoMenu[] }>;
  hogar?: { adultos: number; ninos: number; factor: number };
  presupuesto?: { tope: number; costo: number; cabe: boolean; menos_variedad: boolean };
  nutrientes?: { fibra: number; hierro: number; calcio: number; fibra_min: number; fibra_rec: number;
                 hierro_h: number; hierro_m: number; calcio_ref: number; consejos: string[];
                 sodio?: number; sat_pct?: number; verdfruta?: number };
  carb_prom?: number;
  /** Lo que marcaste "no me gusta" cuando se genero este menu. */
  no_me_gusta?: { recetas: string[]; alimentos: string[] };
  /** Tus ❤️ cuando se genero este menu. */
  favoritos?: string[];
  /** Lo que te quedo de la semana pasada y alcanza para esta (g por alimento): empieza palomeado en la lista. */
  en_casa?: Record<string, number>;
  /** Cuantos platillos trae y cuantos no salian en las ultimas semanas. */
  variedad?: { recetario: number; platillos: number; nuevos: number; semanas: number; favoritos: number; parecidos: number };
  /** Perfil con cuidados: lo que le diria un nutriologo, en una linea. */
  cuidado?: string;
  /** Frutas y verduras en su punto este mes. */
  temporada?: string[];
  /** Tipo de dieta (mexicana | dash | mediterranea), enfasis y cada regla contra lo que trae el menu. */
  dieta?: { id: string; nombre: string; enfasis: string; enfasis_nombre: string;
            estrategia?: string; estrategia_nombre?: string;
            cumple: { regla: string; valor: string; ok: boolean | null; nota?: string }[] };
  /** Ingredientes abiertos en el refri que priorizo este menu. */
  refrigerador?: string[];
  refrigerador_usados?: string[];
  /** Comidas libres planificadas en la semana. */
  comidas_libres?: Array<{ dia: number; tiempo: string; kcal?: number | null; prot?: number | null }>;
}

export interface HorarioResponse {
  ok: boolean;
  semana_inicio: string;
  orden: number[] | null;
  actualizado_en?: string | null;
  /** Accesorios que cambiaron de sesion, como los puso el motor. */
  originales?: FilaPlan[] | null;
  /** Al guardar: cuantos cambios de accesorios quedaron hechos. */
  aplicados?: number;
}

@Injectable({ providedIn: 'root' })
export class RutinaApiService {
  private readonly http = inject(HttpClient);
  private readonly headers = new HttpHeaders({ 'X-API-Token': claveApi() });

  getRutinaHoy(fecha = new Date()): Observable<RutinaHoyResponse> {
    const iso = fechaLocal(fecha);
    return this.http.get<RutinaHoyResponse>(
      `${environment.apiBaseUrl}/get_rutina_hoy.php?fecha=${iso}`,
      { headers: this.headers }
    );
  }

  getHistorial(dias = 30): Observable<HistorialResponse> {
    return this.http.get<HistorialResponse>(
      `${environment.apiBaseUrl}/get_historial.php?dias=${dias}`,
      { headers: this.headers }
    );
  }

  /** Ultima nota del usuario por ejercicio (get_notas.php). */
  getNotas(): Observable<{ ok: boolean; notas: Array<{ ejercicio: string; notas: string; fecha_entreno: string }> }> {
    return this.http.get<{ ok: boolean; notas: Array<{ ejercicio: string; notas: string; fecha_entreno: string }> }>(
      `${environment.apiBaseUrl}/get_notas.php`,
      { headers: this.headers }
    );
  }

  /** "Usar siempre": {original, reemplazo} guarda; {original, baja: true} la quita. */
  guardarPreferencia(body: { original: string; reemplazo?: string; baja?: boolean }): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(`${environment.apiBaseUrl}/guardar_preferencia.php`, body, { headers: this.headers });
  }

  getPreferencias(): Observable<{ ok: boolean; preferencias: Array<{ original: string; reemplazo: string }> }> {
    return this.http.get<{ ok: boolean; preferencias: Array<{ original: string; reemplazo: string }> }>(
      `${environment.apiBaseUrl}/get_preferencias.php`,
      { headers: this.headers }
    );
  }

  /** Alta o baja ({endpoint, baja: true}) de la suscripcion a avisos push. */
  guardarSuscripcion(sub: unknown): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(
      `${environment.apiBaseUrl}/guardar_suscripcion.php`,
      sub,
      { headers: this.headers }
    );
  }

  guardarFeedback(fecha: string, items: FeedbackItem[]): Observable<{ ok: boolean; guardadas: number }> {
    return this.http.post<{ ok: boolean; guardadas: number }>(
      `${environment.apiBaseUrl}/guardar_feedback.php`,
      { fecha, items },
      { headers: this.headers }
    );
  }

  /** Meta de proteina/kcal (la sube el motor) y la proteina registrada de los ultimos dias. */
  getNutricion(dias = 14): Observable<NutricionResponse> {
    return this.http.get<NutricionResponse>(`${environment.apiBaseUrl}/get_nutricion.php?dias=${dias}`, { headers: this.headers });
  }

  /** Menu de la semana de `fecha` (el que genero el motor); null si aun no hay. */
  getMenu(fecha = new Date()): Observable<{ ok: boolean; menu: MenuSemana | null }> {
    return this.http.get<{ ok: boolean; menu: MenuSemana | null }>(
      `${environment.apiBaseUrl}/get_menu.php?fecha=${fechaLocal(fecha)}`,
      { headers: this.headers }
    );
  }

  /** Total de proteina del dia y sus porciones; reenviarlo no duplica (upsert por fecha). */
  guardarProteina(fecha: string, proteina_g: number, porciones: Record<string, number>): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(
      `${environment.apiBaseUrl}/guardar_proteina.php`,
      { fecha, proteina_g, porciones },
      { headers: this.headers }
    );
  }

  /** Marca (o quita, con baja) una receta o alimento como "no me gusta": el motor ya no lo pone. */
  guardarNoMeGusta(tipo: 'receta' | 'alimento', id: string, baja = false): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(
      `${environment.apiBaseUrl}/guardar_no_me_gusta.php`,
      baja ? { tipo, id, baja: true } : { tipo, id },
      { headers: this.headers }
    );
  }

  /** Tus recetas ❤️ (get_favoritos.php). */
  getFavoritos(): Observable<{ ok: boolean; recetas: string[] }> {
    return this.http.get<{ ok: boolean; recetas: string[] }>(`${environment.apiBaseUrl}/get_favoritos.php`, { headers: this.headers });
  }

  guardarFavorito(id: string, baja = false): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(
      `${environment.apiBaseUrl}/guardar_favorito.php`,
      baja ? { id, baja: true } : { id },
      { headers: this.headers }
    );
  }

  /** Check-in de la semana (lo evalua el motor) y el ajuste pedido desde la app. */
  getCheckin(): Observable<CheckinResponse> {
    return this.http.get<CheckinResponse>(`${environment.apiBaseUrl}/get_checkin.php`, { headers: this.headers });
  }

  /** "Aplicar" la sugerencia de kcal (o {cancelar: true}); el motor la pasa a tu config. */
  aplicarAjuste(body: { kcal_delta: number } | { cancelar: true }): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(`${environment.apiBaseUrl}/aplicar_ajuste.php`, body, { headers: this.headers });
  }

  getPeso(dias = 60): Observable<{ ok: boolean; pesos: Pesaje[] }> {
    return this.http.get<{ ok: boolean; pesos: Pesaje[] }>(`${environment.apiBaseUrl}/get_peso.php?dias=${dias}`, { headers: this.headers });
  }

  /** Datos del reloj ya resumidos por dia en el telefono (salud.ts). Reimportar es seguro. */
  guardarReloj(body: { dias: DiaReloj[]; entrenos: EntrenoReloj[] }): Observable<{ ok: boolean; dias: number; entrenos: number }> {
    return this.http.post<{ ok: boolean; dias: number; entrenos: number }>(
      `${environment.apiBaseUrl}/guardar_reloj.php`, body, { headers: this.headers });
  }

  /** Pesaje del dia (upsert por fecha; sin cintura, el servidor conserva la que tenga). */
  guardarPeso(fecha: string, peso: number, cintura: number | null): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(
      `${environment.apiBaseUrl}/guardar_peso.php`,
      cintura == null ? { fecha, peso } : { fecha, peso, cintura },
      { headers: this.headers }
    );
  }

  /** Reacomodo semanal ("Mi semana"): lee o guarda la permutacion [s1..s7] de la semana. */
  getSemana(semanaInicio: string): Observable<SemanaResponse> {
    return this.http.get<SemanaResponse>(`${environment.apiBaseUrl}/get_semana.php?fecha=${encodeURIComponent(semanaInicio)}`, { headers: this.headers });
  }

  getAjustes(): Observable<AjustesTelefono> {
    return this.http.get<{ config: Partial<AjustesTelefono> | null }>(`${environment.apiBaseUrl}/get_config_motor.php`, { headers: this.headers }).pipe(
      map(({ config: c }) => {
        if (!c) throw new Error('sin config');
        return { menu_presupuesto: c.menu_presupuesto || 700, menu_adultos: c.menu_adultos || 1, duracion_min: c.duracion_min || 90 };
      })
    );
  }

  guardarAjustes(ajustes: Partial<AjustesTelefono>, rehacerMenu: boolean): Observable<{ ok: boolean }> {
    return this.http.post<{ ok: boolean }>(`${environment.apiBaseUrl}/guardar_ajustes.php`, { ajustes, rehacer_menu: rehacerMenu }, { headers: this.headers });
  }

  getHorario(semanaInicio: string): Observable<HorarioResponse> {
    return this.http.get<HorarioResponse>(
      `${environment.apiBaseUrl}/get_horario.php?semana_inicio=${encodeURIComponent(semanaInicio)}`,
      { headers: this.headers }
    );
  }

  /** `cambios`: todos los accesorios que cambian de sesion ([] = deshacer; sin el campo no se toca el plan). */
  guardarHorario(semanaInicio: string, orden: number[] | null, cambios?: CambioFila[]): Observable<HorarioResponse> {
    const body = { semana_inicio: semanaInicio, ...(orden ? { orden } : { restaurar: true }), ...(cambios ? { cambios } : {}) };
    return this.http.post<HorarioResponse>(
      `${environment.apiBaseUrl}/guardar_horario.php`,
      body,
      { headers: this.headers }
    );
  }

  /** Series hechas del dia. reemplazar=true: el envio trae TODAS las hechas de ese dia y
   *  sustituye lo guardado (volver a guardar actualiza en vez de duplicar). */
  guardarEntreno(fecha: string, items: SeriePayload[], reemplazar = false): Observable<{ ok: boolean; inserted: number }> {
    return this.http.post<{ ok: boolean; inserted: number }>(
      `${environment.apiBaseUrl}/guardar_entreno.php`,
      reemplazar ? { fecha_entreno: fecha, items, reemplazar: true } : { fecha_entreno: fecha, items },
      { headers: this.headers }
    );
  }
}
