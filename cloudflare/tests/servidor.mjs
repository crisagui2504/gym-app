// El sitio de otra persona en esta computadora: sus dos apps y su API, como en Cloudflare.
//   API_TOKEN=clave node cloudflare/tests/servidor.mjs deploy-persona base.sqlite 4320
import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';
import worker from '../worker.mjs';
import { d1Local } from './d1_local.mjs';

const [carpeta, base, puerto] = process.argv.slice(2);
const env = { DB: d1Local(base), API_TOKEN: process.env.API_TOKEN };
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json',
  '.webmanifest': 'application/manifest+json' };

createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${puerto}`);
  if (url.pathname.startsWith('/api/')) {
    const partes = [];
    for await (const p of req) partes.push(p);
    const r = await worker.fetch(new Request(url, { method: req.method, headers: req.headers, body: partes.length ? Buffer.concat(partes) : undefined }), env);
    res.writeHead(r.status, Object.fromEntries(r.headers));
    res.end(Buffer.from(await r.arrayBuffer()));
    return;
  }
  let ruta = join(carpeta, normalize(decodeURIComponent(url.pathname)));
  if (existsSync(ruta) && statSync(ruta).isDirectory()) ruta = join(ruta, 'index.html');
  if (!existsSync(ruta)) ruta = join(carpeta, 'index.html');
  res.writeHead(200, { 'Content-Type': TIPOS[extname(ruta)] ?? 'application/octet-stream', 'Cache-Control': 'no-cache' });
  createReadStream(ruta).pipe(res);
}).listen(Number(puerto), '127.0.0.1', () => console.log(`listo en http://127.0.0.1:${puerto}/`));
