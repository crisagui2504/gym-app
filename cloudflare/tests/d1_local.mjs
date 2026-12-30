// Una D1 de mentiras sobre el SQLite que ya trae Node: la parte de su interfaz que usa worker.mjs.
// Sirve para probar sin cuenta de Cloudflare ni internet.
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';

export function d1Local(archivo = ':memory:') {
  const bd = new DatabaseSync(archivo);
  bd.exec(readFileSync(new URL('../esquema.sql', import.meta.url), 'utf8'));
  const prepare = (sql, datos = []) => ({
    bind(...d) {
      const malo = d.findIndex((x) => x === undefined || typeof x === 'boolean');
      if (malo >= 0) throw new TypeError(`parametro ${malo + 1}: D1 no acepta ${d[malo]}`);
      return prepare(sql, d);
    },
    all: async () => ({ results: bd.prepare(sql).all(...datos) }),
    first: async () => bd.prepare(sql).get(...datos) ?? null,
    run: async () => ({ meta: { changes: Number(bd.prepare(sql).run(...datos).changes) } })
  });
  return {
    prepare,
    async batch(pasos) {                       // todo o nada, como en D1
      bd.exec('BEGIN');
      try {
        const r = [];
        for (const p of pasos) r.push(await p.all());
        bd.exec('COMMIT');
        return r;
      } catch (e) {
        bd.exec('ROLLBACK');
        throw e;
      }
    }
  };
}
