// Pruebas del recetario y los favoritos de la app Nutri (app/nutri/libro.ts, app/src/app/gustos.ts).
//   cd app && npx esbuild tests/recetario.test.ts --bundle --platform=node --outfile=tests/.rec.js && node tests/.rec.js
// Lee el recetario.json de verdad (lo genera python-engine/exportar_recetario.py).
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import crudo from '../nutri/public/recetario.json';
import { Filtro, abrirLibro, buscar, cantidad, sinAcentos } from '../nutri/libro';
import { DEMO_MENU } from '../src/app/demo.generado';
import { conPendientes } from '../src/app/gustos';
import { listaSuper } from '../src/app/menu-semana';

const fallas: string[] = [];
function check(nombre: string, ok: boolean, detalle = ''): void {
  console.log(`[${ok ? 'OK ' : 'X  '}] ${nombre}${!ok && detalle ? '  -> ' + detalle : ''}`);
  if (!ok) fallas.push(nombre);
}
const libro = abrirLibro(crudo as unknown as Parameters<typeof abrirLibro>[0]);
const filtro = (f: Partial<Filtro> = {}): Filtro => ({ texto: '', tiempo: null, grupo: null, solo: null, orden: 'surtido', semilla: 1, ...f });
const nombres = (f: Partial<Filtro>, n = 5) => buscar(libro, filtro(f)).slice(0, n).map((r) => r.nombre);

console.log('== El recetario que baja la app ==');
const porTiempo = libro.tiempos.map((_, i) => libro.recetas.filter((r) => r.tiempo === i).length);
check('1,000+ desayunos, comidas y cenas', porTiempo.slice(0, 3).reduce((a, b) => a + b, 0) >= 1000, porTiempo.join(', '));
check('ids unicos', new Set(libro.recetas.map((r) => r.id)).size === libro.recetas.length);
check('todas traen ingredientes, y sus pasos y consejos existen', libro.recetas.every((r) => r.ing.length > 0
      && r.ing.every((x) => libro.ingredientes[x.i] && x.g > 0) && r.pasos.every((p) => !!p) && r.consejo !== undefined));
check('desayunos, comidas y cenas traen paso a paso', libro.recetas.every((r) => r.tiempo === 3 || r.pasos.length >= 2));
check('cada grupo tiene recetas (ningun filtro vacio)', libro.grupos.every((_, g) => libro.recetas.some((r) => r.grupo === g)));

console.log('\n== Buscar ==');
check('sin acentos ni mayusculas', sinAcentos('Atún Ñoño PLÁTANO') === 'atun nono platano');
check('"nopales" encuentra nopales en el nombre primero', nombres({ texto: 'nopales' }).every((n) => /nopal/i.test(n)), nombres({ texto: 'nopales' }).join(' | '));
check('varias palabras: tienen que estar todas', buscar(libro, filtro({ texto: 'pollo mole' })).length > 0
      && buscar(libro, filtro({ texto: 'pollo mole' })).every((r) => r.busca.includes('pollo') && r.busca.includes('mole')));
check('tambien por ingrediente aunque no este en el nombre', buscar(libro, filtro({ texto: 'aguacate' })).some((r) => !/aguacate/i.test(r.nombre)));
check('lo que no existe no truena', buscar(libro, filtro({ texto: 'zzzqqq' })).length === 0);
check('por comida y por tipo a la vez', buscar(libro, filtro({ tiempo: 2, grupo: libro.grupos.indexOf('Caldos y sopas') }))
      .every((r) => r.tiempo === 2 && libro.grupos[r.grupo] === 'Caldos y sopas'));
check('solo favoritas', buscar(libro, filtro({ solo: new Set(['pollo_mole', 'no_existe']) })).map((r) => r.id).join() === 'pollo_mole');
const dia1 = nombres({ tiempo: 0 }, 20).join();
check('surtido: igual mientras lo ves y distinto otro dia', dia1 === nombres({ tiempo: 0 }, 20).join() && dia1 !== nombres({ tiempo: 0, semilla: 2 }, 20).join());
const prot = buscar(libro, filtro({ orden: 'proteina' }));
check('ordenar por proteina', prot[0].prot / prot[0].kcal >= prot[50].prot / prot[50].kcal);
const barato = buscar(libro, filtro({ orden: 'barato', tiempo: 1 }));
check('ordenar por precio: las baratas cuestan menos que las ultimas', barato[0].costo < barato[barato.length - 1].costo);

console.log('\n== Cantidades que se entienden ==');
const ing = (nombre: string) => libro.ingredientes.findIndex((x) => x.nombre === nombre);
check('huevo por pieza, pollo por gramos', cantidad(libro, { i: ing('Huevo'), g: 100 }) === '2 huevos'
      && cantidad(libro, { i: ing('Huevo'), g: 50 }) === '1 huevo' && cantidad(libro, { i: ing('Pechuga de pollo'), g: 145 }) === '145 g de pechuga de pollo',
      cantidad(libro, { i: ing('Huevo'), g: 100 }));
check('medios: ½ jitomate y 1½ jitomates', cantidad(libro, { i: ing('Jitomate'), g: 60 }) === '½ jitomate'
      && cantidad(libro, { i: ing('Jitomate'), g: 180 }) === '1½ jitomates', cantidad(libro, { i: ing('Jitomate'), g: 180 }));
check('muy poquito de algo por pieza: en gramos', cantidad(libro, { i: ing('Cebolla'), g: 15 }) === '15 g de cebolla');

console.log('\n== La lista del super: el telefono hace las mismas cuentas que el motor ==');
const lista = listaSuper(DEMO_MENU, {});
const motor: Array<{ id: string; compra: string; sobra: string; tienda: string; costo: number }> = DEMO_MENU.lista;
const distintas = motor.filter((f) => {
  const t = lista.find((x) => x.id === f.id);
  return !t || t.compra !== f.compra || t.sobra !== f.sobra || t.tienda !== f.tienda || Math.abs(t.costo - f.costo) > 0.02;
});
check('mismos productos, tienda, precio y lo que sobra', lista.length === motor.length && !distintas.length,
      distintas.slice(0, 3).map((f) => JSON.stringify([f, lista.find((x) => x.id === f.id)])).join(' | '));
check('lo que solo aguanta congelado lo dice', lista.some((f) => f.sobra.includes('al congelador en porciones')));

console.log('\n== Favoritos sin red ==');
check('lo marcado sin internet se suma a lo del servidor', conPendientes(['a', 'b'], { c: true }).join() === 'a,b,c');
check('lo quitado sin internet no regresa', conPendientes(['a', 'b'], { a: false }).join() === 'b');
check('nada pendiente: manda el servidor', conPendientes(['x'], {}).join() === 'x');

/** Pide un archivo al service worker con una red y una cache de mentiras: que guardo y que entrego. */
async function pedir(sw: string, tipo: string): Promise<{ guardo: number; dio: string }> {
  const oyentes: Record<string, (e: unknown) => void> = {};
  let guardo = 0;
  let salida: Promise<Response> = Promise.reject(new Error('el service worker no contesto'));
  salida.catch(() => undefined);
  runInNewContext(readFileSync(sw, 'utf8'), {
    URL, Response,
    self: { addEventListener: (n: string, f: (e: unknown) => void) => (oyentes[n] = f), location: new URL('https://app.test/') },
    caches: { open: async () => ({ match: async () => undefined, put: async () => { guardo++; } }) },
    fetch: async () => new Response('...', { headers: { 'content-type': tipo } })
  });
  oyentes['fetch']({
    request: { method: 'GET', mode: 'cors', url: 'https://app.test/recetario.json' },
    respondWith: (r: Promise<Response>) => (salida = r)
  });
  const r = await salida;
  return { guardo, dio: r.headers.get('content-type') ?? '' };
}

async function fin(): Promise<void> {
  console.log('\n== Cambiar de red con la app abierta ==');
  for (const [app, sw] of [['Nutri', 'nutri/public/sw.js'], ['GymTracker', 'public/sw.js']]) {
    const bueno = await pedir(sw, 'application/json');
    const pagina = await pedir(sw, 'text/html; charset=UTF-8');
    check(`${app}: guarda el archivo, no la pagina de verificacion del hosting`, bueno.guardo === 1 && pagina.guardo === 0
          && bueno.dio.includes('json') && pagina.dio.includes('html'), JSON.stringify([bueno, pagina]));
  }
  console.log(fallas.length ? `\nRESULTADO: ${fallas.length} pruebas FALLARON: ${fallas.join('; ')}` : '\nRESULTADO: todas las pruebas pasaron.');
  process.exit(fallas.length ? 1 : 0);
}
void fin();
