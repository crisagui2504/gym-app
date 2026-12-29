import { CommonModule } from '@angular/common';
import { Component, EventEmitter, OnInit, Output, computed, inject, signal } from '@angular/core';
import { NutricionService } from '../src/app/nutricion';
import { Filtro, Libro, Orden, RecetaLibro, abrirLibro, buscar, cantidad } from './libro';

const POR_PAGINA = 30;

/** Todo el recetario: buscar, ver como se hace y marcar ❤️ lo que quieres que se repita. */
@Component({
  selector: 'app-recetario',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="rc">
      <div class="rc-top">
        <button type="button" class="rc-volver" (click)="cerrar.emit()">‹ Menú</button>
        <span *ngIf="libro() as l">{{ l.recetas.length | number }} platillos</span>
      </div>
      <p class="prot-hint">Marca ❤️ los que se te antojen: el menú los repite y pone cosas parecidas desde la semana que sigue.</p>

      <p class="prot-hint" *ngIf="!libro() && !error()">Abriendo el recetario…</p>
      <p class="prot-hint aviso" *ngIf="error()">No se pudo abrir. <button type="button" class="rc-otra" (click)="reintentar()">Reintentar</button></p>

      <ng-container *ngIf="libro() as l">
        <input class="ag-buscar" type="search" placeholder="Buscar: nopales, pollo en mole, avena…" aria-label="Buscar platillo"
               enterkeyhint="search" [value]="texto()" (input)="cambia(texto, $any($event.target).value)">
        <div class="rc-chips" role="group" aria-label="Qué comida">
          <button type="button" [class.on]="soloFav()" [attr.aria-pressed]="soloFav()" (click)="cambia(soloFav, !soloFav())">
            ❤️ Favoritas{{ nut.favoritos().length ? ' (' + nut.favoritos().length + ')' : '' }}
          </button>
          <button type="button" *ngFor="let t of l.tiempos; let i = index" [class.on]="tiempo() === i" [attr.aria-pressed]="tiempo() === i"
                  (click)="cambia(tiempo, tiempo() === i ? null : i)">{{ nombreTiempo[t] || t }}</button>
        </div>
        <div class="rc-filtros">
          <label>Tipo
            <select (change)="cambia(grupo, $any($event.target).value === '' ? null : +$any($event.target).value)">
              <option value="" [selected]="grupo() === null">Todos</option>
              <option *ngFor="let g of l.grupos; let i = index" [value]="i" [selected]="grupo() === i">{{ g }}</option>
            </select>
          </label>
          <label>Ordenar
            <select (change)="cambia(orden, $any($event.target).value)">
              <option *ngFor="let o of ordenes" [value]="o.id" [selected]="orden() === o.id">{{ o.nombre }}</option>
            </select>
          </label>
        </div>
        <p class="rc-cuantas" aria-live="polite">{{ salen().length | number }} {{ salen().length === 1 ? 'platillo' : 'platillos' }}</p>

        <article class="rc-item" *ngFor="let r of salen().slice(0, cuantas()); trackBy: porId" [class.no]="nut.noGusta(r.id)">
          <div class="rc-fila">
            <button type="button" class="rc-cab" (click)="abierta.set(abierta() === r.id ? null : r.id)" [attr.aria-expanded]="abierta() === r.id">
              <b>{{ r.nombre }}</b>
              <small>{{ nombreTiempo[l.tiempos[r.tiempo]] }} · {{ r.kcal }} kcal · {{ r.prot }} g de proteína · ≈ \${{ r.costo }}</small>
            </button>
            <button type="button" class="rc-cora" [class.on]="nut.esFavorita(r.id)" [attr.aria-pressed]="nut.esFavorita(r.id)"
                    [attr.aria-label]="(nut.esFavorita(r.id) ? 'Quitar de favoritas: ' : 'Marcar como favorita: ') + r.nombre"
                    (click)="nut.alternarFavorita(r.id)">{{ nut.esFavorita(r.id) ? '❤️' : '🤍' }}</button>
          </div>
          <div class="rc-detalle" *ngIf="abierta() === r.id">
            <p class="menu-ing">{{ ingredientes(r) }}</p>
            <ol *ngIf="r.pasos.length"><li *ngFor="let p of r.pasos">{{ p }}</li></ol>
            <p class="rc-consejo" *ngIf="r.consejo">💡 {{ r.consejo }}</p>
            <button type="button" class="menu-nogusta" [class.on]="nut.noGusta(r.id)" [attr.aria-pressed]="nut.noGusta(r.id)"
                    (click)="nut.alternarNoGusta(r.id)">👎 {{ nut.noGusta(r.id) ? 'No la pone en tu menú' : 'No la quiero en mi menú' }}</button>
          </div>
        </article>

        <p class="ag-vacio" *ngIf="!salen().length">{{ soloFav() && !nut.favoritos().length
          ? 'Todavía no marcas ninguna. Busca algo que te guste y toca el corazón.'
          : 'Nada con esa búsqueda. Prueba con un ingrediente (nopales, pollo) o quita un filtro.' }}</p>
        <button type="button" class="ag-listo" *ngIf="salen().length > cuantas()" (click)="cuantas.set(cuantas() + ${POR_PAGINA})">Ver más</button>
        <p class="prot-nota">Cantidades de una porción chica: tu menú las ajusta a tus calorías. Costos aproximados con precios de la CDMX (dic 2026).</p>
      </ng-container>
    </section>
  `
})
export class RecetarioComponent implements OnInit {
  readonly nut = inject(NutricionService);
  @Output() readonly cerrar = new EventEmitter<void>();
  readonly libro = signal<Libro | null>(null);
  readonly error = signal(false);
  readonly texto = signal('');
  readonly tiempo = signal<number | null>(null);
  readonly grupo = signal<number | null>(null);
  readonly soloFav = signal(false);
  readonly orden = signal<Orden>('surtido');
  readonly cuantas = signal(POR_PAGINA);
  readonly abierta = signal<string | null>(null);
  readonly nombreTiempo: Record<string, string> = { desayuno: 'Desayuno', comida: 'Comida', cena: 'Cena', colacion: 'Colación' };
  readonly ordenes: Array<{ id: Orden; nombre: string }> = [
    { id: 'surtido', nombre: 'Surtido' }, { id: 'barato', nombre: 'Más barato' },
    { id: 'proteina', nombre: 'Más proteína' }, { id: 'ligero', nombre: 'Más ligero' }
  ];
  private readonly semilla = Math.floor(Date.now() / 864e5);
  readonly salen = computed(() => {
    const l = this.libro();
    if (!l) return [];
    const f: Filtro = { texto: this.texto(), tiempo: this.tiempo(), grupo: this.grupo(), orden: this.orden(), semilla: this.semilla,
                        solo: this.soloFav() ? new Set(this.nut.favoritos()) : null };
    return buscar(l, f);
  });

  ngOnInit(): void {
    this.nut.cargarFavoritos();
    void this.cargar();
  }

  async cargar(): Promise<void> {
    this.error.set(false);
    try {
      const r = await fetch('recetario.json', { credentials: 'include' });
      this.libro.set(abrirLibro(await r.json()));        // la pagina antibot de InfinityFree no es JSON: cae en el catch
    } catch {
      this.error.set(true);
    }
  }

  /** Si con internet vuelve a fallar, el hosting pide su verificacion (al cambiar de red): recargar la pasa. */
  async reintentar(): Promise<void> {
    await this.cargar();
    if (this.error() && navigator.onLine) location.reload();
  }

  /** Cambia un filtro y vuelve a ensenar desde el principio. */
  cambia<T>(s: { set(v: T): void }, v: T): void {
    s.set(v);
    this.cuantas.set(POR_PAGINA);
    this.abierta.set(null);
  }

  ingredientes(r: RecetaLibro): string {
    return r.ing.map((x) => cantidad(this.libro()!, x)).join(', ');
  }

  porId(_: number, r: RecetaLibro): string {
    return r.id;
  }
}
