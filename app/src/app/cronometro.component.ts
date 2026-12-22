import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnDestroy, OnInit, Output, computed, signal } from '@angular/core';
import { PlanCardio, inicioFase, minutosHechos, mmss, posicion } from './intervalos';

const CLAVE = 'cronometro';

interface Guardado { titulo: string; acumulado: number; desde: number | null; cuando: number; }

/** Cronometro de cardio a pantalla completa: se lee de lejos y avisa con sonido cada
 *  cambio. Cuenta con la hora real, no con "ticks": si el telefono se duerme o cambias
 *  de app, al volver sigue en el segundo correcto. */
@Component({
  selector: 'app-cronometro',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="crono" [attr.data-fase]="pos().terminado ? 'fin' : pos().fase.tipo" role="dialog" aria-modal="true" [attr.aria-label]="'Cronómetro: ' + titulo">
      <header class="crono-top">
        <span>{{ titulo }}</span>
        <button type="button" (click)="salir()" aria-label="Cerrar el cronómetro">✕</button>
      </header>

      <div class="crono-centro">
        <p class="crono-ronda" *ngIf="plan.rondas && !pos().terminado">
          {{ pos().fase.ronda ? 'Ronda ' + pos().fase.ronda + ' de ' + plan.rondas : plan.rondas + ' rondas' }}
        </p>
        <p class="crono-fase" aria-live="assertive">{{ pos().terminado ? '¡Listo!' : pos().fase.nombre }}</p>
        <p class="crono-num">{{ pos().terminado ? texto(transcurrido()) : texto(pos().resta) }}</p>
        <p class="crono-sig" *ngIf="!pos().terminado">
          <ng-container *ngIf="pos().siguiente as s; else ultima">Sigue: {{ s.nombre }} · {{ texto(s.seg) }}</ng-container>
          <ng-template #ultima>Última parte</ng-template>
        </p>
        <div class="crono-barra" aria-hidden="true">
          <span *ngFor="let f of plan.fases; let i = index" [style.flex-grow]="f.seg" [attr.data-tipo]="f.tipo"
                [class.ya]="i < pos().i || pos().terminado" [class.va]="i === pos().i && !pos().terminado"></span>
        </div>
        <p class="crono-total">{{ pos().terminado ? '' : 'Faltan ' + texto(pos().restaTotal) + ' en total' }}</p>
      </div>

      <footer class="crono-botones" *ngIf="!pos().terminado; else fin">
        <button type="button" class="crono-sec" (click)="saltar(-1)" aria-label="Repetir o regresar una parte">⏮</button>
        <button type="button" class="crono-pri" (click)="alternar()">{{ corriendo() ? 'Pausa' : transcurrido() > 0 ? 'Seguir' : 'Empezar' }}</button>
        <button type="button" class="crono-sec" (click)="saltar(1)" aria-label="Pasar a la siguiente parte">⏭</button>
      </footer>
      <ng-template #fin>
        <footer class="crono-botones"><button type="button" class="crono-pri" (click)="terminar()">Anotar {{ minutos() }} min</button></footer>
      </ng-template>
      <button type="button" class="crono-corte" *ngIf="!pos().terminado && transcurrido() >= 60" (click)="terminar()">
        Terminar aquí y anotar {{ minutos() }} min
      </button>
    </section>
  `
})
export class CronometroComponent implements OnInit, OnDestroy {
  @Input({ required: true }) plan!: PlanCardio;
  @Input() titulo = '';
  /** Minutos que se anotan en la serie. */
  @Output() listo = new EventEmitter<number>();
  @Output() cerrar = new EventEmitter<void>();

  private acumulado = 0;                 // segundos ya corridos antes de la ultima pausa
  private desde: number | null = null;   // Date.now() de cuando se reanudo
  private reloj: ReturnType<typeof setInterval> | null = null;
  private audio: AudioContext | null = null;
  private faseSonada = -1;
  private pitido = 0;

  readonly transcurrido = signal(0);
  readonly corriendo = signal(false);
  readonly pos = computed(() => posicion(this.plan, this.transcurrido()));
  readonly minutos = computed(() => minutosHechos(Math.min(this.transcurrido(), this.plan.total)));
  readonly texto = mmss;

  ngOnInit(): void {
    this.restaurar();
    this.leer();
    this.faseSonada = this.pos().i;
    this.reloj = setInterval(() => this.tick(), 200);
  }

  ngOnDestroy(): void {
    if (this.reloj) clearInterval(this.reloj);
    void this.audio?.close().catch(() => undefined);
  }

  alternar(): void {
    // iOS solo deja sonar si el audio nace de un toque: se abre aqui y se reutiliza
    this.abrirAudio();
    if (this.desde === null) {
      this.desde = Date.now();
      this.faseSonada = this.pos().i;
      this.sonar(880, 0.18);
    } else {
      this.acumulado = this.transcurrido();
      this.desde = null;
    }
    this.corriendo.set(this.desde !== null);
    this.guardar();
  }

  saltar(d: 1 | -1): void {
    const p = this.pos();
    const inicio = inicioFase(this.plan, p.i);
    // "atras" repite la parte actual si ya llevas mas de 3 s en ella
    const i = d > 0 ? p.i + 1 : this.transcurrido() - inicio > 3 ? p.i : p.i - 1;
    this.acumulado = i >= this.plan.fases.length ? this.plan.total : inicioFase(this.plan, i);
    if (this.desde !== null) this.desde = Date.now();
    this.leer();
    this.faseSonada = this.pos().i;
    this.guardar();
  }

  terminar(): void {
    const m = this.minutos();
    this.olvidar();
    this.listo.emit(m);
  }

  salir(): void {
    // cerrar no borra el avance: al volver a abrir sigue donde iba (en pausa)
    if (this.desde !== null) this.alternar();
    if (this.transcurrido() === 0) this.olvidar();
    this.cerrar.emit();
  }

  private leer(): void {
    const t = this.acumulado + (this.desde === null ? 0 : (Date.now() - this.desde) / 1000);
    this.transcurrido.set(Math.min(t, this.plan.total));
  }

  private tick(): void {
    if (this.desde === null) return;
    this.leer();
    const p = this.pos();
    if (p.terminado) {
      this.acumulado = this.plan.total;
      this.desde = null;
      this.corriendo.set(false);
      this.guardar();
      [0, 0.25, 0.5].forEach((d) => this.sonar(1046, 0.2, d));
      navigator.vibrate?.([200, 100, 200, 100, 400]);
      return;
    }
    if (p.i !== this.faseSonada) {
      this.faseSonada = p.i;
      this.pitido = 0;
      this.sonar(p.fase.tipo === 'rapido' ? 1175 : 587, 0.45);
      navigator.vibrate?.(p.fase.tipo === 'rapido' ? [250, 80, 250] : 250);
    } else if (p.resta <= 3 && p.resta !== this.pitido) {
      this.pitido = p.resta;                       // 3, 2, 1
      this.sonar(784, 0.1);
    }
  }

  private abrirAudio(): void {
    try {
      const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      this.audio ??= new Ctx();
      void this.audio.resume();
    } catch {
      /* sin sonido: quedan la pantalla y la vibracion */
    }
  }

  private sonar(hz: number, dura: number, espera = 0): void {
    const ctx = this.audio;
    if (!ctx) return;
    try {
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      const t = ctx.currentTime + espera;
      o.connect(g).connect(ctx.destination);
      o.frequency.value = hz;
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(0.35, t + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dura);
      o.start(t);
      o.stop(t + dura + 0.05);
    } catch {
      /* noop */
    }
  }

  private guardar(): void {
    try {
      const g: Guardado = { titulo: this.titulo, acumulado: this.acumulado, desde: this.desde, cuando: Date.now() };
      localStorage.setItem(CLAVE, JSON.stringify(g));
    } catch {
      /* noop */
    }
  }

  private restaurar(): void {
    try {
      const g = JSON.parse(localStorage.getItem(CLAVE) ?? 'null') as Guardado | null;
      // de otro ejercicio o de hace mas de 3 h: no sirve
      if (!g || g.titulo !== this.titulo || Date.now() - g.cuando > 3 * 3600_000) return;
      this.acumulado = g.acumulado;
      this.desde = g.desde;
      this.corriendo.set(g.desde !== null);
    } catch {
      /* noop */
    }
  }

  private olvidar(): void {
    this.desde = null;
    this.acumulado = 0;
    localStorage.removeItem(CLAVE);
  }
}
