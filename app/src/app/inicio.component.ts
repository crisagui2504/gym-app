import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnInit, Output, computed, inject } from '@angular/core';
import { AcentosPipe } from './acentos';
import { NutricionService } from './nutricion';

export interface DiaInicio { letra: string; hoy: boolean; pasado: boolean; tipo: 'pesas' | 'cardio' | 'descanso' | 'deporte'; }

const HORAS: Array<[string, number]> = [['desayuno', 11], ['comida', 16], ['colacion', 19], ['cena', 24]];
const NOMBRE: Record<string, string> = { desayuno: 'Desayuno', comida: 'Comida', colacion: 'Colación', cena: 'Cena' };
const EMOJI: Record<string, string> = { desayuno: '🍳', comida: '🍲', colacion: '🍎', cena: '🌮' };

/** Hoy: que toca, que sigue de comer y como va la semana. Un solo boton importante. */
@Component({
  selector: 'app-inicio',
  standalone: true,
  imports: [CommonModule, AcentosPipe],
  template: `
    <section class="in-entreno" [class.libre]="libre">
      <p class="in-antes">{{ libre ? 'Hoy toca' : hecho ? '¡Muy bien!' : 'Tu entreno de hoy' }}</p>
      <h2>{{ (hecho ? 'Ya entrenaste hoy' : titulo) | acentos }}</h2>
      <p class="in-datos" *ngIf="!libre">{{ hecho ? series + ' series guardadas' : ejercicios + (ejercicios === 1 ? ' actividad' : ' ejercicios') + ' · unos ' + minutos + ' min' }}</p>
      <p class="in-datos" *ngIf="libre">{{ consejo }}</p>
      <div class="in-avance" *ngIf="pct > 0 && !hecho"><i [style.width.%]="pct"></i></div>
      <button type="button" (click)="empezar.emit()" *ngIf="ejercicios > 0 || libre">{{ libre ? 'Ver consejos' : hecho ? 'Ver lo que hiciste' : pct > 0 ? 'Continuar' : 'Empezar' }}</button>
    </section>

    <section class="in-semana" aria-label="Tu semana" *ngIf="dias.length">
      <button type="button" (click)="verSemana.emit()" aria-label="Ver mi semana">
        <span *ngFor="let d of dias" [class.hoy]="d.hoy" [class.pasado]="d.pasado" [attr.data-tipo]="d.tipo"><small>{{ d.letra }}</small><i>{{ ICONO[d.tipo] }}</i></span>
      </button>
    </section>

    <a class="in-comida" *ngIf="siguiente() as c" [href]="otraApp || null">
      <span class="in-emoji" aria-hidden="true">{{ EMOJI[c.tiempo] }}</span>
      <span class="in-txt"><small>{{ NOMBRE[c.tiempo] }}</small><b>{{ c.nombre }}</b><small>{{ c.kcal | number: '1.0-0' }} kcal · {{ c.prot | number: '1.0-0' }} g de proteína</small></span>
      <span aria-hidden="true">›</span>
    </a>

    <a class="in-prot" [href]="otraApp || null">
      <span><b>💪 Proteína</b><small>{{ nut.total() | number: '1.0-0' }} de {{ nut.metaEfectiva().proteina_min }} g</small></span>
      <div class="in-barra"><i [style.width.%]="nut.pct()"></i></div>
    </a>
  `,
  styles: [`
    :host { display: grid; gap: 14px; }
    a { color: inherit; text-decoration: none; }
    .in-entreno { padding: 22px 20px 20px; border-radius: 28px; background: var(--accent); color: var(--on-accent); }
    .in-entreno.libre { background: var(--violet-tint); color: var(--text); }
    .in-antes { margin: 0; font-size: 15px; font-weight: 700; opacity: .8; }
    .in-entreno h2 { margin: 2px 0 4px; font-size: 27px; line-height: 1.15; font-weight: 800; letter-spacing: -.02em; }
    .in-datos { margin: 0; font-size: 15px; font-weight: 600; }
    .in-avance { height: 10px; margin-top: 14px; border-radius: 999px; background: rgba(17, 20, 24, .15); overflow: hidden; }
    .in-avance i { display: block; height: 100%; border-radius: inherit; background: #111418; }
    .in-entreno button { width: 100%; min-height: 58px; margin-top: 18px; border-radius: 999px; background: #111418; color: #fff; font-size: 18px; font-weight: 800; }
    .in-semana button { display: grid; grid-template-columns: repeat(7, 1fr); gap: 4px; width: 100%; padding: 12px 10px; border-radius: 24px; background: var(--card); box-shadow: var(--shadow); }
    .in-semana span { display: grid; justify-items: center; gap: 4px; padding: 8px 0; border-radius: 16px; }
    .in-semana span.hoy { background: var(--accent-tint); outline: 2px solid var(--accent); }
    .in-semana span.pasado { opacity: .45; }
    .in-semana small { font-size: 12px; font-weight: 700; color: var(--muted); }
    .in-semana i { font-style: normal; font-size: 19px; line-height: 1.2; }
    .in-comida { display: flex; align-items: center; gap: 14px; padding: 14px 16px; border-radius: 24px; background: var(--card); box-shadow: var(--shadow); font-size: 20px; color: var(--muted); }
    .in-emoji { flex: none; display: grid; place-items: center; width: 54px; height: 54px; border-radius: 18px; background: var(--pastel-naranja); font-size: 26px; }
    .in-txt { flex: 1; min-width: 0; display: grid; gap: 1px; }
    .in-txt small { font-size: 13px; color: var(--muted); }
    .in-txt b { font-size: 16px; line-height: 1.3; color: var(--text); }
    .in-prot { display: grid; gap: 10px; padding: 16px; border-radius: 24px; background: var(--card); box-shadow: var(--shadow); }
    .in-prot span { display: flex; justify-content: space-between; align-items: baseline; font-size: 16px; }
    .in-prot small { font-size: 14px; color: var(--muted); }
    .in-barra { height: 12px; border-radius: 999px; background: var(--card-2); overflow: hidden; }
    .in-barra i { display: block; height: 100%; border-radius: inherit; background: var(--accent); transition: width .4s; }
  `]
})
export class InicioComponent implements OnInit {
  @Input() titulo = '';
  @Input() ejercicios = 0;
  @Input() series = 0;
  @Input() minutos = 0;
  @Input() pct = 0;
  @Input() hecho = false;
  /** Descanso o deporte: no hay pesas que empezar. */
  @Input() libre = false;
  @Input() consejo = '';
  @Input() dias: DiaInicio[] = [];
  @Input() otraApp = '';
  @Output() empezar = new EventEmitter<void>();
  @Output() verSemana = new EventEmitter<void>();
  readonly nut = inject(NutricionService);
  readonly NOMBRE = NOMBRE;
  readonly EMOJI = EMOJI;
  readonly ICONO = { pesas: '🏋️', cardio: '🚴', descanso: '🌿', deporte: '🏀' };
  /** La comida que sigue segun la hora; si ya la marco, la de despues. */
  readonly siguiente = computed(() => {
    const d = this.nut.menuHoy();
    if (!d) return null;
    const h = new Date().getHours();
    const quedan = HORAS.filter(([t, fin]) => h < fin && !this.nut.comioMenu(t)).map(([t]) => t);
    const cs = this.nut.comidasDe(d);
    for (const t of quedan) {
      const c = cs.find((x) => x.tiempo === t);
      if (c) return c;
    }
    return null;
  });

  ngOnInit(): void {
    void this.nut.cargar();
    this.nut.cargarMenu();
  }
}
