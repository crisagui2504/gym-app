import { CommonModule } from '@angular/common';
import { Component, EventEmitter, Input, OnInit, Output, computed, inject, signal } from '@angular/core';
import { NutricionService, PESAJES_TENDENCIA, PORCIONES, esDelMenu } from './nutricion';
import { fechaLocal } from './entreno-data';
import type { MenuComida, MenuDia } from './rutina-api.service';
import { FilaLista, ORDEN_TIENDAS, TIENDAS, cucharadita } from './menu-semana';

/** Crudos que en el refri aguantan 1 o 2 días (FoodSafety.gov). */
const CRUDO = new Set(['pollo', 'pechuga', 'res', 'res_magra', 'cerdo', 'higado', 'tilapia', 'camaron']);

/** Panel "Comida": proteína del día por porciones y el menú de la semana. */
@Component({
  selector: 'app-proteina',
  standalone: true,
  imports: [CommonModule],
  template: `
    <section class="panel prot">
      <div class="comida-tabs" *ngIf="!vistaFija">
        <button type="button" [class.on]="vista() === 'prot'" (click)="vista.set('prot')">🍗 Proteína</button>
        <button type="button" [class.on]="vista() === 'menu'" (click)="verMenu()">🍽️ Menú</button>
      </div>

      <ng-container *ngIf="vista() === 'prot'">
      <div class="prot-head">
        <strong>🍗 Proteína de hoy</strong>
        <span class="prot-total"><b>{{ nut.total() | number: '1.0-0' }}</b> / {{ meta().proteina_min }} g</span>
      </div>
      <div class="prot-barra" [class.ok]="nut.pct() >= 100"><div [style.width.%]="nut.pct()"></div></div>
      <p class="prot-hint">
        <ng-container *ngIf="faltan() > 0; else listo">Te faltan <b>{{ faltan() | number: '1.0-0' }} g</b>.</ng-container>
        <ng-template #listo><b>Meta cumplida.</b></ng-template>
        Meta {{ meta().proteina_min }}–{{ meta().proteina_max }} g/día<ng-container *ngIf="meta().peso"> para {{ meta().peso }} kg</ng-container>.
        <ng-container *ngIf="nut.promedio7() !== null"> Promedio de tus últimos días: {{ nut.promedio7() | number: '1.0-0' }} g.</ng-container>
      </p>
      <p class="prot-hint aviso" *ngIf="!nut.meta()">Meta provisional: anota tu peso aquí abajo y el motor calcula la tuya en unas horas.</p>

      <button type="button" class="creatina-fila" [class.on]="nut.creatinaHoy()" (click)="nut.alternarCreatina()">
        <span>💊 Creatina de hoy (3-5 g)</span>
        <b>{{ nut.creatinaHoy() ? '✓ Tomada' : 'Marcar' }}</b>
        <small *ngIf="nut.rachaCreatina() > 1">{{ nut.rachaCreatina() }} días seguidos</small>
      </button>

      <div class="peso-dia">
        <div class="peso-dia-top">
          <strong>⚖️ Peso de hoy</strong>
          <span *ngIf="nut.pesoHoy() as p">✓ {{ p.peso | number: '1.1-1' }} kg<ng-container *ngIf="p.cintura"> · {{ p.cintura | number: '1.0-1' }} cm</ng-container></span>
        </div>
        <div class="peso-dia-campos">
          <input #kg type="number" inputmode="decimal" step="0.1" min="30" max="250" placeholder="kg"
                 aria-label="Peso en kg" [value]="nut.pesoHoy()?.peso ?? ''" (keyup.enter)="anotarPeso(kg.value, cin.value)">
          <input #cin type="number" inputmode="decimal" step="0.5" min="40" max="200" placeholder="cintura (opc.)"
                 aria-label="Cintura en cm (opcional)" [value]="nut.pesoHoy()?.cintura ?? ''" (keyup.enter)="anotarPeso(kg.value, cin.value)">
          <button type="button" (click)="anotarPeso(kg.value, cin.value)">{{ nut.pesoHoy() ? 'Corregir' : 'Anotar' }}</button>
        </div>
        <p class="peso-dia-msg" *ngIf="pesoMsg()">{{ pesoMsg() }}</p>
        <p class="peso-dia-tend" *ngIf="nut.tendencia() as t; else sinTendencia">
          Tendencia: <b>{{ conSigno(t.pct, 2) }} %/sem</b> ({{ conSigno(t.kg, 2) }} kg/sem, últimos 21 días).
          El motor ajusta tus calorías con esto.
        </p>
        <ng-template #sinTendencia>
          <p class="peso-dia-tend">
            Pésate en ayunas, idealmente a diario.
            <ng-container *ngIf="faltanPesajes() > 0; else casi">Con {{ faltanPesajes() }} pesaje{{ faltanPesajes() !== 1 ? 's' : '' }}
              más se ve tu tendencia y el motor ajusta tus calorías.</ng-container>
            <ng-template #casi>La tendencia necesita pesajes de al menos 10 días.</ng-template>
          </p>
        </ng-template>
        <p class="peso-dia-tend" *ngIf="nut.pesoPendiente()">Sin conexión: el peso queda en el teléfono y se sube solo.</p>
      </div>

      <div class="prot-hoy" *ngIf="anotadas().length">
        <button type="button" *ngFor="let a of anotadas()" (click)="quitar(a)" [attr.aria-label]="'Quitar ' + a.nombre">
          {{ a.nombre }} {{ a.menu ? a.n + ' g' : '×' + a.n }} <span>−</span>
        </button>
      </div>

      <div class="prot-grid">
        <button type="button" class="prot-item" *ngFor="let p of enCasa" (click)="nut.sumar(p.id, 1)"
                [class.on]="nut.cantidad(p.id) > 0">
          <span class="prot-nom">{{ p.nombre }}<i *ngIf="p.barato" title="Barato por gramo de proteína">$</i></span>
          <span class="prot-por">{{ p.porcion }}</span>
          <span class="prot-g">+{{ p.g }} g</span>
        </button>
      </div>
      <details class="prot-fuera">
        <summary>🌮 Comí fuera</summary>
        <div class="prot-grid">
          <button type="button" class="prot-item" *ngFor="let p of fuera" (click)="nut.sumar(p.id, 1)"
                  [class.on]="nut.cantidad(p.id) > 0">
            <span class="prot-nom">{{ p.nombre }}</span>
            <span class="prot-por">{{ p.porcion }} · ~{{ p.kcal }} kcal</span>
            <span class="prot-g">+{{ p.g }} g</span>
          </button>
        </div>
      </details>
      <p class="prot-nota">
        Valores aproximados por porción. <b>$</b> = de lo más barato por gramo de proteína: frijol + tortilla
        se complementan, y huevo, atún y soya rinden mucho. Cuenta el total del día, no la hora.
        <ng-container *ngIf="nut.sinConexion()"> Sin conexión: se guarda en el teléfono y se sube después.</ng-container>
      </p>
      </ng-container>

      <ng-container *ngIf="vista() === 'menu'">
        <p class="prot-hint" *ngIf="!nut.menu() && nut.cargandoMenu()">Cargando el menú…</p>
        <p class="prot-hint" *ngIf="!nut.menu() && !nut.cargandoMenu()">
          Todavía no hay menú. Se genera con tu rutina el domingo, o en el dashboard, pestaña Menú.
        </p>
        <ng-container *ngIf="nut.menu() as m">
          <p class="menu-res">
            <b>\${{ m.costo_semana | number: '1.0-0' }}</b> de comida a la semana · ~\${{ m.costo_dia | number: '1.0-0' }} al día<br>
            {{ m.kcal_prom | number: '1.0-0' }} kcal, {{ m.prot_prom }} g de proteína<ng-container
              *ngIf="m.carb_prom"> y {{ m.carb_prom }} g de carbohidratos</ng-container> al día en promedio
            <ng-container *ngIf="caja() > 0"><br>🛒 En la tienda pagas ≈ \${{ caja() | number: '1.0-0' }} (paquetes enteros)<ng-container
              *ngIf="despensa() >= 20">; de eso, ≈ \${{ despensa() | number: '1.0-0' }} es despensa que te dura otras semanas</ng-container></ng-container>
          </p>
          <div class="menu-extra">
            <p class="menu-cuidado" *ngIf="m.cuidado">💛 {{ m.cuidado }}</p>
            <ng-container *ngIf="m.dieta as dt">
              <p><b>🥗 {{ dt.nombre }}</b> · {{ dt.enfasis_nombre }}<ng-container
                *ngIf="dt.estrategia_nombre"> · 💪 {{ dt.estrategia_nombre }}</ng-container></p>
              <p *ngFor="let r of dt.cumple" [class.mal]="r.ok === false">
                {{ r.ok === null ? '–' : (r.ok ? '✓' : '✗') }} {{ r.regla }}: {{ r.valor }}
                <small *ngIf="r.nota">{{ r.nota }}</small>
              </p>
              <p *ngIf="dt.id !== 'mexicana' && m.nutrientes?.sodio">
                <small>Sodio ~{{ m.nutrientes?.sodio | number: '1.0-0' }} mg/día sin la sal de mesa: cocina con poca
                  sal y sazona con limón, ajo, chile y hierbas.</small>
              </p>
            </ng-container>
            <p *ngIf="m.variedad as v">
              🍽️ {{ v.platillos }} platillos distintos esta semana<ng-container *ngIf="v.semanas">; {{ v.nuevos === v.platillos
                ? 'ninguno había salido' : (v.platillos - v.nuevos) + ' ya habían salido' }} en {{ v.semanas === 1 ? 'la pasada' : 'las ' + v.semanas + ' anteriores' }}</ng-container>
              <small *ngIf="m.temporada?.length">De temporada: {{ m.temporada!.join(', ').toLowerCase() }}.</small>
            </p>
            <p *ngIf="m.hogar && m.hogar.factor !== 1">
              🏠 Lista y cocina para {{ m.hogar.adultos }} adulto{{ m.hogar.adultos !== 1 ? 's' : '' }}<ng-container
                *ngIf="m.hogar.ninos"> y {{ m.hogar.ninos }} niño{{ m.hogar.ninos !== 1 ? 's' : '' }}</ng-container>
            </p>
            <p *ngIf="m.presupuesto as pr" [class.mal]="!pr.cabe">
              {{ pr.cabe ? '✓ Cabe en tu presupuesto' : '✗ No cabe en tu presupuesto' }}
              (\${{ pr.costo | number: '1.0-0' }} de \${{ pr.tope | number: '1.0-0' }})
            </p>
            <p *ngIf="m.nutrientes as n">
              Fibra {{ n.fibra | number: '1.0-0' }} g · Hierro {{ n.hierro | number: '1.0-0' }} mg ·
              Calcio {{ n.calcio | number: '1.0-0' }} mg al día
              <small *ngFor="let c of n.consejos">{{ c }}</small>
            </p>
          </div>
          <button type="button" class="menu-libro" *ngIf="vistaFija === 'menu'" (click)="abrirRecetario.emit()">
            <span>📖</span>
            <span><b>Recetario</b><small>{{ (m.variedad?.recetario ?? 1400) | number }} platillos · {{ nut.favoritos().length
              ? '❤️ ' + nut.favoritos().length + (nut.favoritos().length === 1 ? ' favorita' : ' favoritas') : 'marca ❤️ tus favoritos y se repiten' }}</small></span>
            <span aria-hidden="true">›</span>
          </button>
          <div class="menu-sel">
            <button type="button" *ngFor="let d of m.dias" [class.on]="diaSel() === d.dia" (click)="diaSel.set(d.dia)">
              {{ d.nombre.slice(0, 3) }}
            </button>
          </div>
          <ng-container *ngIf="dia() as d">
            <p class="menu-dia-tot">
              {{ d.nombre }}<ng-container *ngIf="nut.diaReal(d).tipo as tipo"> · día de {{ tipo }}</ng-container>
              <ng-container *ngIf="nut.totalesDe(d) as t">
                · {{ t.kcal | number: '1.0-0' }} kcal · {{ t.prot | number: '1.0-0' }} g · \${{ t.costo | number: '1.0-0' }}
              </ng-container>
            </p>
            <p class="menu-sal" *ngIf="nut.diaReal(d).extra as x">
              🔁 Moviste tu semana: este día toca {{ nut.diaReal(d).tipo }}, así que tu meta
              {{ x > 0 ? 'sube' : 'baja' }} {{ abs(x) | number: '1.0-0' }} kcal (≈ {{ abs(x) / 4 | number: '1.0-0' }} g de carbohidratos:
              {{ x > 0 ? 'agrega' : 'quita' }} arroz, tortilla o fruta).
            </p>
            <p class="menu-sal" *ngIf="d.sal_g != null">
              🧂 Sal para cocinar hoy: hasta {{ d.sal_g | number: '1.1-1' }} g ({{ cucharadita(d.sal_g) }}), en la olla y en la mesa
            </p>
            <ng-container *ngFor="let c0 of d.comidas">
            <div class="menu-comida" *ngIf="nut.comidaDe(d, c0) as c">
              <span class="menu-t">{{ etiqueta[c.tiempo] || c.tiempo }}</span>
              <div class="menu-nom"><strong>{{ c.nombre }}</strong><small>{{ c.kcal }} kcal · {{ c.prot | number: '1.0-0' }} g</small></div>
              <p class="menu-fav" *ngIf="nut.esFavorita(c.receta); else parecida">❤️ De tus favoritas</p>
              <ng-template #parecida><p class="menu-fav" *ngIf="c.parecida_a as p">Se parece a {{ p }}, de tus ❤️</p></ng-template>
              <p class="menu-sobras" *ngIf="c0.sobras as s">🍲 Sobras del {{ s.dia.toLowerCase() }}: ya está hecha, solo caliéntala.</p>
              <p class="menu-rinde" *ngIf="(c0.rinde ?? 1) > 1">🍳 Cocina el doble: rinde para hoy y mañana.</p>
              <p class="menu-rinde" *ngIf="delRefri(c) as r">🧊 De tu refri: {{ r }}.</p>
              <p class="menu-ing" *ngIf="c.ingredientes.length">{{ ingredientes(c) }}</p>
              <p class="menu-como" *ngIf="c.como">{{ c.como }}</p>
              <details class="menu-pasos" *ngIf="c.pasos?.length">
                <summary>👩‍🍳 Paso a paso</summary>
                <ol><li *ngFor="let p of c.pasos">{{ p }}</li></ol>
              </details>
              <div class="menu-acciones">
                <button type="button" class="menu-comi" *ngIf="esHoy(d)" [class.on]="nut.comioMenu(c.tiempo)"
                        (click)="nut.alternarMenu(c.tiempo, c.prot, c)">
                  {{ nut.comioMenu(c.tiempo) ? '✓ Comido · +' + (c.prot | number: '1.0-0') + ' g' : 'Lo comí (+' + (c.prot | number: '1.0-0') + ' g)' }}
                </button>
                <button type="button" class="menu-nogusta menu-cora" *ngIf="!c.libre" [class.on]="nut.esFavorita(c.receta)"
                        (click)="nut.alternarFavorita(c.receta)" [attr.aria-pressed]="nut.esFavorita(c.receta)"
                        [attr.aria-label]="nut.esFavorita(c.receta) ? 'Quitar de favoritas' : 'Favorita: que se repita y pongan cosas parecidas'">
                  {{ nut.esFavorita(c.receta) ? '❤️' : '🤍' }}
                </button>
                <button type="button" class="menu-nogusta" *ngIf="!c.libre" [class.on]="nut.noGusta(c.receta)"
                        (click)="nut.marcarNoMeGusta(d, c0)"
                        [attr.aria-label]="nut.noGusta(c.receta) ? 'Quitar no me gusta' : 'No me gusta: no volver a ponerla'">
                  👎{{ nut.noGusta(c.receta) ? ' No me gusta' : '' }}
                </button>
                <button type="button" class="menu-cambiar" *ngIf="c0.alternativas?.length"
                        (click)="verIdeas(d, c0)" [attr.aria-expanded]="ideasDe() === claveIdeas(d, c0)">
                  ⟳ {{ ideasDe() === claveIdeas(d, c0) ? 'Cerrar' : 'Cambiar (' + ((c0.alternativas?.length ?? 0) + 1) + ' opciones)' }}
                </button>
              </div>
              <div class="menu-ideas" *ngIf="ideasDe() === claveIdeas(d, c0)">
                <p class="menu-ideas-nota" *ngIf="c0.sobras || (c0.rinde ?? 1) > 1">Cambia también {{ c0.sobras ? 'el día en que se cocina' : 'las sobras de mañana' }}.</p>
                <button type="button" *ngFor="let o of opcionesDe(c0); let i = index" [class.on]="nut.opcionDe(d, c0) === i"
                        [disabled]="nut.noGusta(o.receta)" (click)="nut.elegirOpcion(d, c0, i)">
                  <b>{{ nut.esFavorita(o.receta) ? '❤️ ' : '' }}{{ o.nombre }}</b>
                  <small>{{ o.kcal }} kcal · {{ o.prot | number: '1.0-0' }} g · \${{ o.costo | number: '1.0-0' }}{{ o.parecida_a ? ' · se parece a tus ❤️' : '' }}</small>
                </button>
              </div>
            </div>
            </ng-container>
          </ng-container>
          <p class="prot-hint aviso" *ngFor="let a of m.avisos">{{ a }}</p>
          <details class="menu-lista" *ngIf="nut.cocina().length">
            <summary>🍳 Qué cocinar y cuándo</summary>
            <p class="prot-nota">La comida se cocina para 2 días: lo que sobra del lunes es la comida del martes.
              Lo cocido dura 3-4 días en el refri.</p>
            <div class="menu-cocina" *ngFor="let t of nut.cocina()">
              <b>{{ t.cuando }}</b> <small>{{ t.para }}</small>
              <ul><li *ngFor="let x of t.tareas">{{ x.texto }}</li></ul>
            </div>
          </details>
          <details class="menu-lista">
            <summary>🛒 Lista del súper (≈ \${{ nut.costoPendiente() | number: '1.0-0' }} por comprar)</summary>
            <p class="prot-nota">Productos reales de cada tienda, en paquetes enteros. Toca lo que ya tienes en casa: se
              quita de la cuenta.<ng-container *ngIf="nut.despensaPendiente() >= 20"> De lo que pagas, ≈
              \${{ nut.despensaPendiente() | number: '1.0-0' }} es despensa que te sobra para otras semanas.</ng-container></p>
            <div class="lista-tiendas" role="group" aria-label="Tiendas donde compras">
              <button type="button" *ngFor="let t of tiendas" [class.on]="nut.usaTienda(t)" [attr.aria-pressed]="nut.usaTienda(t)"
                      (click)="nut.alternarTienda(t)">{{ nombreTienda[t] }}</button>
            </div>
            <p class="prot-nota" *ngIf="hayCrudo()">❄️ Carne, pollo y pescado: lo que no vayas a usar en 2 días, al congelador en
              porciones. Pásalo al refri la noche antes de cocinarlo.</p>
            <ng-container *ngFor="let g of gruposLista()">
              <h4 class="lista-tienda">{{ g.nombre }}<small>≈ \${{ g.costo | number: '1.0-0' }}</small></h4>
              <button type="button" class="menu-li" *ngFor="let f of g.filas" [class.tengo]="nut.tengo().includes(f.id)"
                      (click)="nut.alternarTengo(f.id)">
                <span class="li-que">
                  <b>{{ nut.tengo().includes(f.id) ? '✓ ' : '' }}{{ f.nombre }}</b>
                  <small>{{ f.compra }}</small>
                  <small *ngIf="f.producto && !f.compra.includes(f.producto)">{{ f.producto }}</small>
                  <small class="li-sobra" *ngIf="m.en_casa?.[f.id] as g; else sobra">te quedan ≈ {{ g >= 1000 ? (g / 1000 | number: '1.0-1') + ' kg' : g + ' g' }} de la semana pasada{{ m.alimentos?.[f.id]?.congela ? ', en el congelador' : '' }}</small>
                  <ng-template #sobra><small class="li-sobra" *ngIf="f.sobra">{{ f.sobra }}</small></ng-template>
                  <small class="li-otras" *ngIf="f.otras.length">También: {{ otras(f) }}</small>
                </span>
                <span class="li-costo">\${{ f.costo | number: '1.0-0' }}</span>
              </button>
            </ng-container>
            <p class="prot-nota" *ngIf="sinPrecio3b()">Tiendas 3B no publica sus precios en línea; ahí busca {{ sinPrecio3b() }}.</p>
            <div class="lista-acciones">
              <button type="button" class="menu-cambiar" (click)="compartir()">📤 Compartir lista</button>
              <small *ngIf="aviso()">{{ aviso() }}</small>
            </div>
          </details>
          <p class="prot-nota">{{ m.nota }} Para quitar alimentos, vaciar tu refri, planear comidas libres o poner tus precios: dashboard, pestaña Menú.</p>
        </ng-container>
      </ng-container>
    </section>
  `
})
export class ProteinaComponent implements OnInit {
  readonly nut = inject(NutricionService);
  readonly porciones = PORCIONES;
  readonly enCasa = PORCIONES.filter((p) => !p.fuera);
  readonly fuera = PORCIONES.filter((p) => p.fuera);
  readonly aviso = signal('');
  readonly meta = this.nut.metaEfectiva;
  readonly faltan = computed(() => Math.max(0, this.meta().proteina_min - this.nut.total()));
  readonly anotadas = computed(() => {
    const p = this.nut.porciones();
    const delMenu = Object.keys(p).filter(esDelMenu).map((id) => ({
      id, nombre: 'Menú: ' + (this.etiqueta[id.slice(5)] ?? id.slice(5)), n: p[id], menu: true, tiempo: id.slice(5)
    }));
    const sueltas = PORCIONES.filter((x) => (p[x.id] ?? 0) > 0)
      .map((x) => ({ id: x.id, nombre: x.nombre, n: p[x.id], menu: false, tiempo: '' }));
    return [...delMenu, ...sueltas];
  });

  readonly pesoMsg = signal('');
  readonly faltanPesajes = computed(() => Math.max(0, PESAJES_TENDENCIA - this.nut.pesajes21()));

  readonly vista = signal<'prot' | 'menu'>('prot');
  vistaFija: 'prot' | 'menu' | null = null;

  /** La app de nutricion (app/nutri) pone cada vista en su propia pestana: sin las de aqui. */
  @Input() set fija(v: 'prot' | 'menu' | null) {
    this.vistaFija = v;
    if (v === 'menu') this.verMenu();
    else if (v) this.vista.set(v);
  }
  readonly diaSel = signal(((new Date().getDay() + 6) % 7) + 1);     // hoy (1 = lunes)
  readonly dia = computed(() => this.nut.menu()?.dias.find((d) => d.dia === this.diaSel()) ?? null);
  readonly cucharadita = cucharadita;
  readonly tiendas = ORDEN_TIENDAS;
  readonly nombreTienda = TIENDAS;
  /** Comida ("fecha|tiempo") con su lista de opciones abierta. */
  readonly ideasDe = signal<string | null>(null);
  /** Nutri abre el recetario (GymTracker no lo trae). */
  @Output() readonly abrirRecetario = new EventEmitter<void>();
  /** La lista por tienda, con lo que te falta comprar en cada una. */
  readonly gruposLista = computed(() => {
    const grupos: Array<{ tienda: string; nombre: string; costo: number; filas: FilaLista[] }> = [];
    for (const f of this.nut.lista()) {
      let g = grupos[grupos.length - 1];
      if (!g || g.tienda !== f.tienda) {
        g = { tienda: f.tienda, nombre: TIENDAS[f.tienda] ?? 'Otros', costo: 0, filas: [] };
        grupos.push(g);
      }
      g.filas.push(f);
      if (!this.nut.tengo().includes(f.id)) g.costo += f.costo;
    }
    return grupos;
  });
  /** Lo que hay que comprar: la lista sin lo que quedo de la semana pasada. */
  private readonly porComprar = computed(() => this.nut.lista().filter((f) => !(f.id in (this.nut.menu()?.en_casa ?? {}))));
  readonly hayCrudo = computed(() => this.nut.lista().some((f) => CRUDO.has(f.id)));
  readonly caja = computed(() => this.porComprar().reduce((s, f) => s + f.costo, 0));
  readonly despensa = computed(() => this.porComprar().reduce((s, f) => s + f.queda, 0));
  /** Marcas de 3B sin precio en linea que salen en tu lista (para que sepas que buscar). */
  readonly sinPrecio3b = computed(() =>
    this.nut.usaTienda('3b') ? [...new Set(this.nut.lista().flatMap((f) => f.sinPrecio))].slice(0, 5).join(', ') : ''
  );
  readonly etiqueta: Record<string, string> = { desayuno: 'Desayuno', comida: 'Comida', colacion: 'Colación', cena: 'Cena' };

  ngOnInit(): void {
    void this.nut.cargar();
  }

  verMenu(): void {
    this.vista.set('menu');
    this.nut.cargarMenu();
  }

  esHoy(d: MenuDia): boolean {
    return d.fecha === fechaLocal(new Date());
  }

  quitar(a: { id: string; menu: boolean; tiempo: string; n: number }): void {
    if (a.menu) this.nut.alternarMenu(a.tiempo, a.n);
    else this.nut.sumar(a.id, -1);
  }

  async anotarPeso(kg: string, cintura: string): Promise<void> {
    const n = (v: string) => Number(String(v).replace(',', '.'));
    const error = await this.nut.anotarPeso(n(kg), cintura.trim() ? n(cintura) : null);
    this.pesoMsg.set(error || '✓ Anotado.');
    if (!error) setTimeout(() => this.pesoMsg() === '✓ Anotado.' && this.pesoMsg.set(''), 2500);
  }

  /** +0.25 / −0.10 / ±0.00 (nunca "-0.00"). */
  conSigno(v: number, dec: number): string {
    const r = Math.round(v * 10 ** dec) / 10 ** dec + 0;
    return (r > 0 ? '+' : r < 0 ? '−' : '±') + Math.abs(r).toFixed(dec);
  }

  async compartir(): Promise<void> {
    this.aviso.set(await this.nut.compartirLista());
  }

  otras(f: FilaLista): string {
    return f.otras.map((o) => `${TIENDAS[o.tienda] ?? o.tienda} ${Math.round(o.costo)}`).join(' · ');
  }

  opcionesDe(c: MenuComida): MenuComida[] {
    return [c, ...(c.alternativas ?? [])];
  }

  claveIdeas(d: MenuDia, c: MenuComida): string {
    return `${d.fecha}|${c.tiempo}`;
  }

  verIdeas(d: MenuDia, c: MenuComida): void {
    const k = this.claveIdeas(d, c);
    this.ideasDe.set(this.ideasDe() === k ? null : k);
  }

  abs(v: number): number {
    return Math.abs(v);
  }

  /** Lo que esta receta gasta de "Vaciar mi refri". */
  delRefri(c: MenuComida): string {
    const refri = this.nut.menu()?.refrigerador ?? [];
    return c.ingredientes.filter((i) => refri.includes(i.id)).map((i) => i.nombre.toLowerCase()).join(', ');
  }

  ingredientes(c: MenuComida): string {
    return c.ingredientes.map((i) => i.texto).join(', ');
  }
}
