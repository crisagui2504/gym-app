import { bootstrapApplication } from '@angular/platform-browser';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { NutriComponent } from './nutri.component';
import { RutinaApiService } from '../src/app/rutina-api.service';
import { claveVencida, pideClave } from '../src/app/acceso';
import { DemoApiService, ES_DEMO, activarAlmacenDemo } from '../src/app/demo';

// La app de nutricion reutiliza la logica de GymTracker (src/app/nutricion.ts,
// menu-semana.ts, almacen.ts) con su propio diseno. ?demo=1: datos simulados.
if (ES_DEMO) activarAlmacenDemo();

// En la copia de otra persona falta su clave la primera vez: se pide antes de nada (acceso.ts).
if (!ES_DEMO && pideClave()) {
  import('../src/app/acceso.component').then((m) => bootstrapApplication(m.AccesoComponent)).catch((err) => console.error(err));
} else {
  bootstrapApplication(NutriComponent, {
    providers: [
      provideHttpClient(withInterceptors([claveVencida])),
      ...(ES_DEMO ? [DemoApiService, { provide: RutinaApiService, useExisting: DemoApiService }] : [])
    ]
  }).catch((err) => console.error(err));
}
