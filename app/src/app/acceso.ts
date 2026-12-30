import type { HttpInterceptorFn } from '@angular/common/http';
import { tap } from 'rxjs';
import { environment } from '../environments/environment';

/**
 * La clave con la que la app habla con su API. En la app de siempre viene compilada. En la
 * copia de otra persona NO va en el codigo (quien abriera la pagina podria leerla, y con
 * ella su peso y sus entrenos): se escribe una vez y se queda en su telefono.
 */
const LLAVE = 'clave-acceso';

export function claveApi(): string {
  if (environment.apiToken) return environment.apiToken;
  try {
    return localStorage.getItem(LLAVE) ?? '';
  } catch {
    return '';
  }
}

export function pideClave(): boolean {
  return !claveApi();
}

export function guardarClave(clave: string): void {
  localStorage.setItem(LLAVE, clave);
}

/**
 * Si le cambiaron la clave, se le pide otra vez. Sin esto la app se quedaba "sin conexion" para
 * siempre. Los entrenos que esperaban en el telefono no se tocan: suben al entrar de nuevo.
 */
export const claveVencida: HttpInterceptorFn = (peticion, seguir) =>
  environment.apiToken ? seguir(peticion) : seguir(peticion).pipe(tap({
    error: (e: { status?: number }) => {
      if (e?.status !== 401 || pideClave()) return;
      localStorage.removeItem(LLAVE);
      location.reload();
    }
  }));

/** Lo que escribio, sin los descuidos de siempre: espacios, mayusculas, acentos y guiones largos del teclado. */
export function limpiarClave(texto: string): string {
  return texto.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/\s*-\s*|\s+/g, '-');
}
