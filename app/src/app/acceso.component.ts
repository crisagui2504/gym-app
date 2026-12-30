import { Component, signal } from '@angular/core';
import { environment } from '../environments/environment';
import { guardarClave, limpiarClave } from './acceso';

/** Pantalla de entrada de las copias de otras personas (ver acceso.ts). Sale una sola vez por telefono. */
@Component({
  selector: 'app-root, app-nutri',
  standalone: true,
  template: `
    <main class="ac">
      <form class="ac-caja" (submit)="entrar(campo.value); $event.preventDefault()">
        <p class="ac-emoji" aria-hidden="true">🔑</p>
        <h1>¡Hola!</h1>
        <p>Escribe tu clave para entrar. Solo se pide una vez en este teléfono.</p>
        <label for="clave">Tu clave</label>
        <input #campo id="clave" type="text" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false"
               placeholder="palabras-con-guiones-00" [disabled]="espera()">
        <p class="ac-error" role="alert">{{ error() }}</p>
        <button type="submit" [disabled]="espera()">{{ espera() ? 'Revisando…' : 'Entrar' }}</button>
      </form>
    </main>
  `,
  styles: [`
    .ac { min-height: 100dvh; display: grid; place-items: center; padding: 20px; background: #f2f3f5; color: #1b1d21;
          font-family: system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif; }
    .ac-caja { width: 100%; max-width: 340px; background: #fff; border-radius: 24px; padding: 28px 22px; box-sizing: border-box; }
    .ac-emoji { font-size: 34px; margin: 0; }
    h1 { font-size: 26px; margin: 6px 0; }
    p { font-size: 16px; line-height: 1.45; margin: 0 0 18px; color: #50545c; }
    label { display: block; font-size: 14px; font-weight: 700; margin-bottom: 6px; }
    input { width: 100%; box-sizing: border-box; font-size: 17px; padding: 14px; border: 1.5px solid #c9ccd2; border-radius: 14px; color: inherit; background: #fff; }
    input:focus-visible, button:focus-visible { outline: 3px solid #7fb23f; outline-offset: 2px; }
    .ac-error { color: #b3261e; min-height: 24px; margin: 8px 0; font-size: 15px; }
    button { width: 100%; min-height: 52px; font-size: 17px; font-weight: 800; border: 0; border-radius: 14px; background: #1b1d21; color: #fff; }
    button:disabled { opacity: .6; }
  `]
})
export class AccesoComponent {
  readonly espera = signal(false);
  readonly error = signal('');

  async entrar(texto: string): Promise<void> {
    const clave = limpiarClave(texto);
    if (!clave) return;
    this.espera.set(true);
    this.error.set('');
    try {
      const r = await fetch(`${environment.apiBaseUrl}/get_rutina_hoy.php`, { headers: { 'X-API-Token': clave } });
      const datos = await r.json().catch(() => null);
      if (r.ok && datos?.ok) {
        guardarClave(clave);
        location.reload();
        return;
      }
      this.error.set(r.status === 401 ? 'Esa clave no es. Revísala letra por letra.' : 'No se pudo entrar. Intenta en un momento.');
    } catch {
      this.error.set('Sin conexión. Revisa tu internet e intenta otra vez.');
    }
    this.espera.set(false);
  }
}
