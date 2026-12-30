import { bootstrapApplication } from '@angular/platform-browser';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { AppComponent } from './app/app.component';
import { RutinaApiService } from './app/rutina-api.service';
import { claveVencida, pideClave } from './app/acceso';
import { DemoApiService, ES_DEMO, activarAlmacenDemo } from './app/demo';

// Modo demo (oculto): almacen en memoria y API local, ANTES de arrancar la app,
// para que nada real se lea ni se escriba. Ver app/demo.ts.
if (ES_DEMO) activarAlmacenDemo();

// En la copia de otra persona falta su clave la primera vez: se pide antes de nada (acceso.ts).
if (!ES_DEMO && pideClave()) {
  import('./app/acceso.component').then((m) => bootstrapApplication(m.AccesoComponent)).catch((err) => console.error(err));
} else {
  bootstrapApplication(AppComponent, {
    providers: [
      provideHttpClient(withInterceptors([claveVencida])),
      ...(ES_DEMO ? [DemoApiService, { provide: RutinaApiService, useExisting: DemoApiService }] : [])
    ]
  }).catch((err) => console.error(err));
}
