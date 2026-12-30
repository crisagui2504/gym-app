import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnDestroy, OnInit, Output, computed, signal } from '@angular/core';
import { FASES, momento } from './ritmo';

/** Un circulo que marca el ritmo y cuando soltar el aire, y va contando las repeticiones. */
@Component({
  selector: 'app-ritmo',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="rt" role="dialog" aria-modal="true" aria-label="Guía de ritmo">
      <header><p>{{ titulo }}</p><button type="button" (click)="cerrar.emit()" aria-label="Cerrar">✕</button></header>
      <div class="rt-centro">
        <div class="rt-circulo" [class.grande]="faseId() === 'fuerza' || faseId() === 'pausa'" [class.quieto]="pausado()"
             [style.transition-duration.s]="dura()">
        </div>
        <div class="rt-texto" *ngIf="prepara() as p; else fase">
          <b>{{ p }}</b><span>Acomódate</span>
        </div>
        <ng-template #fase>
          <div class="rt-texto"><strong>{{ F[ahora().fase].texto }}</strong><span>{{ F[ahora().fase].aire }}</span><b>{{ ahora().queda }}</b></div>
        </ng-template>
      </div>
      <p class="rt-reps" aria-live="polite"><b>{{ ahora().reps }}</b> {{ ahora().reps === 1 ? 'repetición' : 'repeticiones' }}<small *ngIf="meta"> · hoy van {{ meta }}</small></p>
      <div class="rt-botones">
        <button type="button" (click)="alternar()">{{ pausado() ? 'Seguir' : 'Pausa' }}</button>
        <button type="button" class="rt-listo" (click)="terminar()">Terminé</button>
      </div>
      <p class="rt-nota">Para si algo te duele o te mareas.</p>
    </div>
  `,
  styles: [`
    .rt { position: fixed; inset: 0; z-index: 80; display: flex; flex-direction: column; align-items: center; justify-content: space-between; gap: 12px;
          padding: calc(16px + env(safe-area-inset-top)) 20px calc(20px + env(safe-area-inset-bottom)); background: var(--bg); color: var(--text); text-align: center; }
    header { display: flex; align-items: center; justify-content: space-between; width: 100%; max-width: 480px; gap: 12px; }
    header p { margin: 0; font-size: 17px; font-weight: 800; text-align: left; }
    header button { width: 44px; height: 44px; border-radius: 50%; background: var(--card); font-size: 16px; }
    .rt-centro { position: relative; width: min(300px, 78vw); aspect-ratio: 1; display: grid; place-items: center; }
    .rt-circulo { position: absolute; inset: 0; border-radius: 50%; background: var(--accent-tint); border: 6px solid var(--accent); transform: scale(.62); transition: transform 3s ease-in-out; }
    .rt-circulo.grande { transform: scale(1); }
    .rt-circulo.quieto { transition: none; }
    .rt-texto { position: relative; display: grid; gap: 2px; }
    .rt-texto strong { font-size: 24px; font-weight: 800; }
    .rt-texto span { font-size: 17px; color: var(--accent-ink); font-weight: 700; }
    .rt-texto b { font-size: 40px; line-height: 1.1; font-variant-numeric: tabular-nums; }
    .rt-reps { margin: 0; font-size: 18px; }
    .rt-reps b { font-size: 34px; }
    .rt-reps small { color: var(--muted); font-size: 15px; }
    .rt-botones { display: grid; grid-template-columns: 1fr 1.4fr; gap: 10px; width: 100%; max-width: 480px; }
    .rt-botones button { min-height: 58px; border-radius: 999px; background: var(--card); font-size: 17px; font-weight: 800; }
    .rt-botones .rt-listo { background: var(--accent); color: var(--on-accent); }
    .rt-nota { margin: 0; font-size: 13px; color: var(--muted); }
  `]
})
export class RitmoComponent implements OnInit, OnDestroy {
  @Input() titulo = '';
  @Input() meta = '';
  @Output() cerrar = new EventEmitter<void>();
  /** Las repeticiones que conto. */
  @Output() listo = new EventEmitter<number>();
  readonly F = FASES;
  readonly t = signal(0);
  readonly pausado = signal(false);
  private readonly m = computed(() => momento(this.t()));
  readonly prepara = computed(() => { const m = this.m(); return 'prepara' in m ? m.prepara : 0; });
  readonly ahora = computed(() => { const m = this.m(); return 'fase' in m ? m : { fase: 0, queda: 0, reps: 0 }; });
  readonly faseId = computed(() => (this.prepara() ? '' : FASES[this.ahora().fase].id));
  readonly dura = computed(() => (this.faseId() ? FASES[this.ahora().fase].seg : 1));
  private reloj: ReturnType<typeof setInterval> | null = null;
  private base = 0;
  private desde = 0;

  ngOnInit(): void {
    this.desde = Date.now();
    this.reloj = setInterval(() => {
      if (this.pausado()) return;
      const antes = this.faseId();
      this.t.set(this.base + (Date.now() - this.desde) / 1000);
      if (this.faseId() !== antes && this.faseId() !== 'pausa') navigator.vibrate?.(this.faseId() === 'fuerza' ? 90 : 35);
    }, 100);
  }

  ngOnDestroy(): void {
    if (this.reloj) clearInterval(this.reloj);
  }

  alternar(): void {
    if (this.pausado()) this.desde = Date.now();
    else this.base = this.t();
    this.pausado.update((p) => !p);
  }

  /** La ultima cuenta si ya hizo la fuerza. */
  terminar(): void {
    const a = this.ahora();
    this.listo.emit(this.prepara() ? 0 : a.reps + (a.fase > 0 ? 1 : 0));
  }
}
