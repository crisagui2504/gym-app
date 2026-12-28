// Pruebas del recetario y los favoritos de la app Nutri (app/nutri/libro.ts, app/src/app/gustos.ts).
//   cd app && npx esbuild tests/recetario.test.ts --bundle --platform=node --outfile=tests/.rec.js && node tests/.rec.js
// Lee el recetario.json de verdad (lo genera python-engine/exportar_recetario.py).
import crudo from '../nutri/public/recetario.json';
import { Filtro, abrirLibro, buscar, cantidad, sinAcentos } from '../nutri/libro';
import { conPendientes } from '../src/app/gustos';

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

console.log('\n== Favoritos sin red ==');
check('lo marcado sin internet se suma a lo del servidor', conPendientes(['a', 'b'], { c: true }).join() === 'a,b,c');
check('lo quitado sin internet no regresa', conPendientes(['a', 'b'], { a: false }).join() === 'b');
check('nada pendiente: manda el servidor', conPendientes(['x'], {}).join() === 'x');

console.log(fallas.length ? `\nRESULTADO: ${fallas.length} pruebas FALLARON: ${fallas.join('; ')}` : '\nRESULTADO: todas las pruebas pasaron.');
process.exit(fallas.length ? 1 : 0);
