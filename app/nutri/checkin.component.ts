import { CommonModule } from '@angular/common';
import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { NutricionService, PESAJES_TENDENCIA } from '../src/app/nutricion';

/** Check-in semanal (como MacroFactor): tendencia del peso contra tu objetivo, tu
 *  adherencia de 7 dias y la sugerencia de kcal con "Aplicar". La evaluacion la
 *  hace el motor (python-engine/nutricion.py checkin) y la aplica en la nube. */
@Component({
  selector: 'app-checkin',
  standalone: true,
  imports: [CommonModule],
  template: `
    <p class="nu-vacio" *ngIf="!ev() && !nut.cargandoCheckin()">
      El motor aún no hace tu primer check-in: se calcula en el servidor cada hora. Mientras, anota tu peso y tu comida.
    </p>
    <p class="nu-vacio" *ngIf="!ev() && nut.cargandoCheckin()">Cargando tu check-in…</p>

    <ng-container *ngIf="ev() as e">
      <section class="ci-hero" [class]="'ci-hero e-' + e.estado">
        <small>Check-in del {{ fechaLarga(e.fecha) }}</small>
        <h2>{{ titulo[e.estado] }}</h2>
        <p>{{ e.consejo.charAt(0).toUpperCase() + e.consejo.slice(1) }}.</p>
      </section>

      <section class="nu-card">
        <div class="nu-card-top"><h2>⚖️ Tu peso</h2><span *ngIf="e.tendencia !== null">{{ conSigno(e.tendencia) }} %/sem</span></div>
        <div class="ci-rango" *ngIf="e.tendencia !== null; else faltanPeso" role="img"
             [attr.aria-label]="'Tendencia ' + conSigno(e.tendencia) + ' por semana; objetivo de ' + conSigno(e.objetivo[0]) + ' a ' + conSigno(e.objetivo[1])">
          <span class="ci-rango-meta" [style.left.%]="pos(e.objetivo[0])" [style.width.%]="pos(e.objetivo[1]) - pos(e.objetivo[0])"></span>
          <span class="ci-rango-tu" [style.left.%]="pos(e.tendencia)"></span>
        </div>
        <ng-template #faltanPeso>
          <p class="nu-dato">Faltan {{ faltan() }} pesaje{{ faltan() !== 1 ? 's' : '' }} (en 2-3 semanas) para ver tu tendencia.</p>
        </ng-template>
        <p class="nu-dato">
          Objetivo de tu enfoque ({{ e.enfoque }}): <b>{{ conSigno(e.objetivo[0]) }} a {{ conSigno(e.objetivo[1]) }} %</b> de tu peso por semana.
          <ng-container *ngIf="e.cintura_sem !== null"> Cintura: {{ conSigno(e.cintura_sem) }} cm/semana.</ng-container>
          <ng-container *ngIf="e.peso_ewma as p"> Sin el ruido del agua pesas <b>{{ p | number: '1.1-1' }} kg</b>.</ng-container>
        </p>
      </section>

      <section class="nu-card">
        <div class="nu-card-top"><h2>🔥 Tu gasto real</h2><span *ngIf="e.tdee as t">{{ t.dias_completos }} de {{ t.ventana_dias }} días</span></div>
        <ng-container *ngIf="e.tdee as t; else sinGasto">
          <div class="ci-adh">
            <div class="m-kcal"><b>{{ t.tdee | number: '1.0-0' }}</b><span>kcal gastas al día</span></div>
            <div class="m-carb"><b>{{ t.ingesta_media | number: '1.0-0' }}</b><span>kcal comes al día (meta {{ t.meta_kcal | number: '1.0-0' }})</span></div>
          </div>
          <p class="nu-dato">{{ diagnostico[t.diagnostico] }} Sale de cruzar lo que anotas con cómo cambia tu peso.</p>
        </ng-container>
        <ng-template #sinGasto>
          <p class="nu-dato">Anota tus comidas completas (3 o más) al menos 5 días de cada 14 y aquí verás cuánto gastas de verdad,
            no lo que dice una fórmula.</p>
        </ng-template>
      </section>

      <section class="nu-card">
        <div class="nu-card-top"><h2>📋 Tu semana</h2><span>{{ e.proteina.dias }}/7 días</span></div>
        <div class="ci-adh">
          <div class="m-prot"><b>{{ e.proteina.promedio !== null ? (e.proteina.promedio | number: '1.0-0') : '—' }}</b><span>g de proteína / día (meta {{ e.proteina.meta }})</span></div>
          <div class="m-kcal"><b>{{ nut.semana7().kcal !== null ? (nut.semana7().kcal! | number: '1.0-0') : '—' }}</b><span>kcal / día anotadas (meta {{ e.kcal | number: '1.0-0' }})</span></div>
          <div class="m-carb"><b>{{ e.proteina.en_meta }}</b><span>días con la proteína cumplida</span></div>
          <div class="m-grasa" *ngIf="!nut.conCuidado()"><b>{{ e.creatina_dias }}</b><span>días con creatina</span></div>
        </div>
      </section>

      <section class="nu-card" *ngIf="e.pasos as p">
        <div class="nu-card-top"><h2>👟 Tus pasos</h2><span>reloj</span></div>
        <p class="nu-dato">
          <b>{{ p.semana | number: '1.0-0' }}</b> al día esta semana, contra {{ p.antes | number: '1.0-0' }} las 3 anteriores
          ({{ p.cambio > 0 ? '+' : p.cambio < 0 ? '−' : '±' }}{{ abs(p.cambio) * 100 | number: '1.0-0' }} %).
          <ng-container *ngIf="e.estado === 'pasos'">Tu báscula se frenó porque te moviste menos: recupera tus pasos
            antes de comer menos. 3-4 mil pasos valen lo mismo que el ajuste mínimo (100-150 kcal).</ng-container>
        </p>
      </section>

      <section class="nu-card ci-accion" *ngIf="e.estado === 'subir' || e.estado === 'bajar'">
        <div class="nu-card-top"><h2>🎯 Ajuste sugerido</h2></div>
        <b class="ci-delta">{{ e.kcal_delta > 0 ? '+' : '−' }}{{ abs(e.kcal_delta) }} kcal/día</b>
        <p class="nu-dato">≈ {{ abs(e.kcal_delta) / 4 | number: '1.0-0' }} g de carbohidratos {{ e.kcal_delta > 0 ? 'más' : 'menos' }} al día
          (100 kcal ≈ 1½ tortillas o ½ taza de arroz). Tu meta pasaría de {{ e.kcal | number: '1.0-0' }} a {{ e.kcal + e.kcal_delta | number: '1.0-0' }} kcal.</p>
        <ng-container *ngIf="pendiente() as p; else botonAplicar">
          <p class="ci-pendiente">✓ Pedido. El motor lo aplica en la próxima hora y tu menú y tus metas se ajustan solos.</p>
          <button type="button" class="ci-cancelar" (click)="ajustar(null)" [disabled]="enviando()">Cancelar</button>
        </ng-container>
        <ng-template #botonAplicar>
          <button type="button" class="ci-aplicar" (click)="ajustar(e.kcal_delta)" [disabled]="enviando()">
            Aplicar {{ e.kcal_delta > 0 ? '+' : '−' }}{{ abs(e.kcal_delta) }} kcal
          </button>
        </ng-template>
        <p class="ci-error" *ngIf="error()">{{ error() }}</p>
      </section>

      <p class="nu-nota" *ngIf="e.aplicado as a">✓ Ajuste de {{ a.delta > 0 ? '+' : '−' }}{{ abs(a.delta) }} kcal aplicado el {{ fechaLarga(a.fecha) }}.</p>
      <p class="nu-nota">
        Cómo funciona: la báscula diaria cambia 1-2 kg por agua y comida; lo que cuenta es la tendencia de 3 semanas.
        Los ajustes son chicos (100-300 kcal) y se reevalúan a las 2 semanas, que es lo que tarda en verse un cambio.
        Tu meta actual: {{ e.kcal | number: '1.0-0' }} kcal ({{ e.kcal_base | number: '1.0-0' }} de partida
        {{ e.kcal_ajuste >= 0 ? '+' : '−' }} {{ abs(e.kcal_ajuste) }} de ajustes).
      </p>
    </ng-container>
  `
})
export class CheckinComponent implements OnInit {
  readonly nut = inject(NutricionService);
  readonly ev = computed(() => this.nut.checkin()?.evaluacion ?? null);
  readonly pendiente = computed(() => this.nut.checkin()?.pendiente ?? null);
  readonly faltan = computed(() => Math.max(0, PESAJES_TENDENCIA - this.nut.pesajes21()));
  readonly enviando = signal(false);
  readonly error = signal('');
  readonly titulo: Record<string, string> = {
    subir: 'Te conviene comer un poco más', bajar: 'Te conviene comer un poco menos', en_rango: 'Vas justo donde quieres',
    recomposicion: 'Recomposición en marcha', esperando: 'Dale tiempo a tu último ajuste', pocos_datos: 'Faltan pesajes',
    pasos: 'Muévete más antes de comer menos', adherencia: 'Primero cumple tu meta actual'
  };
  readonly diagnostico: Record<string, string> = {
    adherencia_alta: 'Comes más que tu meta: por eso la báscula no baja, no porque la meta esté mal.',
    adherencia_baja: 'Comes menos que tu meta: llega primero a ella antes de subirla.',
    metabolismo: 'Comes más o menos lo que marca tu meta, así que el ajuste sí tiene sentido.'
  };

  ngOnInit(): void {
    void this.nut.cargar();
    this.nut.cargarCheckin();
  }

  async ajustar(delta: number | null): Promise<void> {
    this.enviando.set(true);
    this.error.set(await this.nut.ajustarKcal(delta));
    this.enviando.set(false);
  }

  /** Posicion en la barra de -1.5 a +1.5 %/semana. */
  pos(v: number): number {
    return Math.max(0, Math.min(100, ((v + 1.5) / 3) * 100));
  }

  abs(v: number): number {
    return Math.abs(v);
  }

  conSigno(v: number): string {
    const r = Math.round(v * 100) / 100 + 0;
    return (r > 0 ? '+' : r < 0 ? '−' : '±') + Math.abs(r).toFixed(2);
  }

  fechaLarga(f: string): string {
    return new Date(f.slice(0, 10) + 'T12:00:00').toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'long' });
  }
}
