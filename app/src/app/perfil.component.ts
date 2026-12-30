import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnInit, Output, inject, signal } from '@angular/core';
import { AjustesTelefono, RutinaApiService } from './rutina-api.service';

/** Perfil: apariencia, avisos y lo que se puede cambiar sin la laptop. Lo guarda el servidor (guardar_ajustes.php). */
@Component({
  selector: 'app-perfil',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="panel pf">
      <h2>Cómo se ve</h2>
      <button type="button" class="pf-fila" role="switch" [attr.aria-checked]="tema === 'dark'" (click)="cambiarTema.emit()">
        <span>🌙 Fondo oscuro<small>Descansa la vista de noche</small></span><i [class.on]="tema === 'dark'"></i>
      </button>
      <button type="button" class="pf-fila" role="switch" [attr.aria-checked]="paso" (click)="cambiarPaso.emit()">
        <span>👣 Un ejercicio a la vez<small>Te lleva paso por paso</small></span><i [class.on]="paso"></i>
      </button>
      <button type="button" class="pf-fila" role="switch" [attr.aria-checked]="avisos === 'on'" (click)="cambiarAvisos.emit()">
        <span>🔔 Avisos<small>Te recuerda tus días de entreno</small></span><i [class.on]="avisos === 'on'"></i>
      </button>
    </section>

    <section class="panel pf">
      <h2>Tu menú</h2>
      <p class="pf-nota" *ngIf="estado() === 'cargando'">Cargando…</p>
      <p class="pf-nota" *ngIf="estado() === 'sin'">No pude leer tus ajustes. <button type="button" class="pf-liga" (click)="cargar()">Reintentar</button></p>
      <ng-container *ngIf="valores() as v">
        <div class="pf-num">
          <span>💵 Presupuesto por semana</span>
          <div><button type="button" (click)="mover('menu_presupuesto', -50)" aria-label="Menos presupuesto">−</button><b>\${{ v.menu_presupuesto }}</b>
            <button type="button" (click)="mover('menu_presupuesto', 50)" aria-label="Más presupuesto">+</button></div>
        </div>
        <div class="pf-num">
          <span>🧑‍🍳 Adultos que comen</span>
          <div><button type="button" (click)="mover('menu_adultos', -1)" aria-label="Menos adultos">−</button><b>{{ v.menu_adultos }}</b>
            <button type="button" (click)="mover('menu_adultos', 1)" aria-label="Más adultos">+</button></div>
        </div>
        <ng-container *ngIf="!suave">
          <h2 class="pf-otro">Tu entreno</h2>
          <p class="pf-nota">Minutos por sesión. Cambia desde tu próxima semana.</p>
          <div class="pf-opciones"><button type="button" *ngFor="let m of [60, 75, 90, 120]" [class.on]="v.duracion_min === m" [attr.aria-pressed]="v.duracion_min === m"
            (click)="poner({ duracion_min: m })">{{ m }}</button></div>
        </ng-container>
        <button type="button" class="pf-guardar" (click)="guardar(false)" [disabled]="!cambio() || estado() === 'guardando'">{{ estado() === 'guardando' ? 'Guardando…' : 'Guardar cambios' }}</button>
        <button type="button" class="pf-otro-menu" (click)="guardar(true)" [disabled]="estado() === 'guardando'">🔄 Quiero otro menú</button>
        <p class="pf-nota">El menú nuevo llega en la próxima hora y cambia de mañana en adelante. El presupuesto nuevo cuenta desde el lunes.</p>
        <p class="pf-ok" aria-live="polite">{{ aviso() }}</p>
      </ng-container>
    </section>
  `,
  styles: [`
    :host { display: grid; gap: 14px; }
    h2 { margin: 0 0 8px; font-size: 19px; font-weight: 800; }
    .pf-otro { margin-top: 20px; }
    .pf-fila { display: flex; align-items: center; justify-content: space-between; gap: 12px; width: 100%; min-height: 60px; text-align: left; font-size: 16px; font-weight: 700; }
    .pf-fila + .pf-fila { border-top: 1px solid var(--line); }
    .pf-fila small { display: block; font-size: 13px; font-weight: 500; color: var(--muted); }
    .pf-fila i { flex: none; width: 52px; height: 32px; border-radius: 999px; background: var(--card-2); position: relative; transition: background .2s; border: 1px solid var(--line); }
    .pf-fila i::after { content: ''; position: absolute; top: 3px; left: 3px; width: 24px; height: 24px; border-radius: 50%; background: var(--muted); transition: transform .2s, background .2s; }
    .pf-fila i.on { background: var(--accent); }
    .pf-fila i.on::after { transform: translateX(20px); background: var(--on-accent); }
    .pf-num { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 60px; font-size: 16px; font-weight: 700; }
    .pf-num div { display: flex; align-items: center; gap: 8px; }
    .pf-num b { min-width: 58px; text-align: center; font-size: 19px; font-variant-numeric: tabular-nums; }
    .pf-num button { width: 46px; height: 46px; border-radius: 50%; background: var(--card-2); font-size: 21px; font-weight: 700; }
    .pf-opciones { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
    .pf-opciones button { min-height: 48px; border-radius: 16px; background: var(--card-2); font-size: 16px; font-weight: 800; }
    .pf-opciones button.on { background: var(--accent); color: var(--on-accent); }
    .pf-guardar, .pf-otro-menu { width: 100%; min-height: 54px; margin-top: 14px; border-radius: 999px; font-size: 16px; font-weight: 800; background: var(--accent); color: var(--on-accent); }
    .pf-otro-menu { margin-top: 10px; background: var(--card-2); color: var(--text); }
    .pf-nota { margin: 8px 0; font-size: 14px; color: var(--muted); }
    .pf-ok { margin: 6px 0 0; min-height: 22px; font-size: 15px; font-weight: 700; color: var(--accent-ink); }
    .pf-liga { text-decoration: underline; font-weight: 700; }
  `]
})
export class PerfilComponent implements OnInit {
  @Input() tema = '';
  @Input() paso = false;
  @Input() avisos = '';
  @Input() suave = false;
  @Output() cambiarTema = new EventEmitter<void>();
  @Output() cambiarPaso = new EventEmitter<void>();
  @Output() cambiarAvisos = new EventEmitter<void>();
  private readonly api = inject(RutinaApiService);
  readonly estado = signal<'cargando' | 'listo' | 'guardando' | 'sin'>('cargando');
  readonly valores = signal<AjustesTelefono | null>(null);
  readonly cambio = signal(false);
  readonly aviso = signal('');
  private original: AjustesTelefono | null = null;

  ngOnInit(): void {
    this.cargar();
  }

  cargar(): void {
    this.estado.set('cargando');
    this.api.getAjustes().subscribe({
      next: (a) => {
        this.original = a;
        this.valores.set({ ...a });
        this.estado.set('listo');
      },
      error: () => this.estado.set('sin')
    });
  }

  mover(k: 'menu_presupuesto' | 'menu_adultos', d: number): void {
    const [lo, hi] = k === 'menu_adultos' ? [1, 8] : [300, 5000];
    this.poner({ [k]: Math.max(lo, Math.min(hi, (this.valores()?.[k] ?? lo) + d)) });
  }

  poner(x: Partial<AjustesTelefono>): void {
    this.valores.update((v) => (v ? { ...v, ...x } : v));
    this.cambio.set(JSON.stringify(this.valores()) !== JSON.stringify(this.original));
    this.aviso.set('');
  }

  guardar(otroMenu: boolean): void {
    const v = this.valores();
    if (!v || !this.original) return;
    const o = this.original;
    const ajustes = Object.fromEntries(Object.entries(v).filter(([k, x]) => x !== o[k as keyof AjustesTelefono]));
    this.estado.set('guardando');
    this.api.guardarAjustes(ajustes, otroMenu).subscribe({
      next: () => {
        this.original = { ...v };
        this.cambio.set(false);
        this.estado.set('listo');
        this.aviso.set(otroMenu ? '✓ Listo. Tu menú nuevo llega en la próxima hora.' : '✓ Guardado.');
      },
      error: () => {
        this.estado.set('listo');
        this.aviso.set('No se pudo guardar. Revisa tu internet e intenta otra vez.');
      }
    });
  }
}
