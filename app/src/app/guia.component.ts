import { CommonModule } from '@angular/common';
import { Component, Input, signal } from '@angular/core';
import { Guia, guiaDe, imagenDe } from './guia-ejercicio';

const LLAVE = 'guias-cerradas';

/** El movimiento animado, tres pasos y el error a evitar. Abierta hasta que la persona la cierra; lo recuerda por ejercicio. */
@Component({
  selector: 'app-guia',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="guia" *ngIf="guia as x">
      <button type="button" class="guia-head" (click)="alternar()" [attr.aria-expanded]="abierta()">
        <span>👀 ¿Cómo se hace?</span><small>{{ abierta() ? 'Ocultar' : 'Ver' }}</small>
      </button>
      <ng-container *ngIf="abierta()">
        <button type="button" class="guia-img" (click)="quieta.set(!quieta())" [disabled]="!seMueve"
                [attr.aria-label]="seMueve ? (quieta() ? 'Reproducir el movimiento' : 'Pausar el movimiento') : null">
          <img [src]="imagen(x)" width="400" height="225" [alt]="'Cómo se hace: ' + nombre">
          <span class="guia-pausa" *ngIf="seMueve" [class.ver]="quieta()" aria-hidden="true">{{ quieta() ? '▶ Ver el movimiento' : '❚❚' }}</span>
        </button>
        <ol>
          <li><b>Ajusta</b>{{ x.ajusta }}</li>
          <li><b>Hazlo</b>{{ x.haz }}</li>
          <li><b>Debes sentir</b>{{ x.siente }}</li>
        </ol>
        <p class="guia-no"><b>🚫 Evita</b>{{ x.no }}</p>
        <p class="guia-credito" *ngIf="x.tipo === 'video'">Video recortado de Goulart en
          <a href="https://wger.de" target="_blank" rel="noopener">wger.de</a>,
          <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">CC BY-SA 4.0</a></p>
      </ng-container>
    </section>
  `,
  styles: [`
    .guia { margin: 10px 0 12px; border: 1px solid var(--line); border-radius: 16px; overflow: hidden; background: var(--card); }
    .guia-head { display: flex; justify-content: space-between; align-items: center; width: 100%; min-height: 48px; padding: 0 14px;
                 font-size: 15px; font-weight: 800; color: var(--text); text-align: left; }
    .guia-head small { font-size: 13px; font-weight: 700; color: var(--accent-ink); }
    .guia-img { position: relative; display: block; width: 100%; padding: 0; line-height: 0; }
    .guia-img:disabled { opacity: 1; cursor: default; }
    .guia-img img { width: 100%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; }
    .guia-pausa { position: absolute; right: 10px; bottom: 10px; width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center;
                  background: rgba(0, 0, 0, .6); color: #fff; font-size: 12px; line-height: 1; }
    .guia-pausa.ver { width: auto; padding: 0 14px; border-radius: 17px; font-size: 14px; font-weight: 800; }
    ol { list-style: none; counter-reset: paso; margin: 0; padding: 12px 14px 0; display: grid; gap: 10px; }
    li { counter-increment: paso; position: relative; padding-left: 36px; font-size: 15px; line-height: 1.45; color: var(--text); }
    li::before { content: counter(paso); position: absolute; left: 0; top: 1px; width: 25px; height: 25px; border-radius: 50%; display: grid; place-items: center;
                 background: var(--accent); color: var(--on-accent); font-size: 13px; font-weight: 800; }
    b { display: block; font-size: 13px; color: var(--muted); }
    .guia-no { margin: 12px 14px 14px; padding: 10px 12px; border-radius: 12px; border: 1px solid #e5484d; font-size: 15px; line-height: 1.45; color: var(--text); }
    .guia-credito { margin: -4px 14px 12px; font-size: 11px; color: var(--muted); }
    .guia-credito a { color: inherit; }
  `]
})
export class GuiaComponent {
  @Input({ required: true }) nombre = '';
  @Input({ required: true }) set ejercicio(e: string) {
    if (e === this.clave) return;
    this.clave = e;
    this.guia = guiaDe(e);
    this.seMueve = !!this.guia && (this.guia.tipo === 'video' || this.guia.archivo === 'pecho');
    this.abierta.set(!this.cerradas().includes(e));
  }
  guia: Guia | null = null;
  seMueve = false;
  readonly abierta = signal(true);
  readonly quieta = signal(matchMedia('(prefers-reduced-motion: reduce)').matches);
  private clave = '';

  imagen(x: Guia): string {
    return imagenDe(x, this.quieta());
  }

  alternar(): void {
    this.abierta.set(!this.abierta());
    const otras = this.cerradas().filter((x) => x !== this.clave);
    localStorage.setItem(LLAVE, JSON.stringify(this.abierta() ? otras : [...otras, this.clave]));
  }

  private cerradas(): string[] {
    try {
      const l = JSON.parse(localStorage.getItem(LLAVE) ?? '[]');
      return Array.isArray(l) ? l : [];
    } catch {
      return [];
    }
  }
}
