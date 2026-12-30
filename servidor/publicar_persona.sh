#!/usr/bin/env bash
# Publica la copia de OTRA persona en Cloudflare: su base (D1), su API (cloudflare/worker.mjs)
# y sus dos apps (deploy-persona/, de armar_persona.sh). Lo usa .github/workflows/personas.yml.
#   CLOUDFLARE_API_TOKEN=... CLOUDFLARE_ACCOUNT_ID=... CLAVE=... bash servidor/publicar_persona.sh ana
#   bash servidor/publicar_persona.sh ana --local   solo escribe la configuracion para `wrangler dev`
# Repetirlo actualiza: la base se crea si falta y el esquema solo agrega lo nuevo. Nunca borra datos.
set -euo pipefail
cd "$(dirname "$0")/.."
WRANGLER=4.177.0
N="${1:?falta el nombre}"
[[ "$N" =~ ^[a-z][a-z0-9]{1,14}$ ]] || { echo "::error::Nombre raro: $N"; exit 1; }
sitio="gym-$N"
export WRANGLER_SEND_METRICS=false
w() { npx --yes "wrangler@$WRANGLER" "$@"; }

configurar() {   # $1 = id de su base. preview_urls: que las versiones viejas no tengan direccion propia
    cat > cloudflare/wrangler.json <<J
{
  "name": "$sitio",
  "main": "worker.mjs",
  "compatibility_date": "2026-12-01",
  "workers_dev": true,
  "preview_urls": false,
  "observability": { "enabled": false },
  "assets": { "directory": "../deploy-persona", "run_worker_first": ["/api/*"], "not_found_handling": "single-page-application" },
  "d1_databases": [{ "binding": "DB", "database_name": "$sitio", "database_id": "$1" }]
}
J
}
if [ "${2:-}" = --local ]; then configurar local; exit 0; fi

: "${CLOUDFLARE_API_TOKEN:?}" "${CLOUDFLARE_ACCOUNT_ID:?}" "${CLAVE:?}"
id_base() { w d1 list --json | jq -r --arg n "$sitio" '.[] | select(.name == $n) | .uuid'; }
id="$(id_base)"
if [ -z "$id" ]; then
    w d1 create "$sitio" > /dev/null
    id="$(id_base)"
    echo "Base nueva: $sitio"
fi
test -n "$id"
configurar "$id"
w d1 execute DB --remote --yes --file cloudflare/esquema.sql -c cloudflare/wrangler.json > /dev/null
echo "Tablas al dia"
# su clave va cifrada en Cloudflare, junto con el codigo; aqui pasa por un archivo privado que se borra
privado="$(mktemp -d)"
trap 'rm -rf "$privado"' EXIT
jq -n --arg c "$CLAVE" '{API_TOKEN: $c}' > "$privado/clave.json"
w deploy -c cloudflare/wrangler.json --secrets-file "$privado/clave.json" > /dev/null
echo "Publicada: $sitio"
