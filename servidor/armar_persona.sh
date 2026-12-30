#!/usr/bin/env bash
# Compila las dos apps de OTRA persona contra SU API y las deja en deploy-persona/:
#   deploy-persona/         GymTracker
#   deploy-persona/nutri/   Nutri
#   bash servidor/armar_persona.sh https://gym-ana.mi-cuenta.workers.dev/api
# No llevan ninguna clave adentro: la persona la escribe una vez en su telefono (app/src/app/acceso.ts).
# Cambia los environment.ts de esta carpeta: es para el CI o para una copia, no para tu carpeta de trabajo.
set -euo pipefail
cd "$(dirname "$0")/.."
API="${1:?falta la direccion de su API}"
[[ "$API" =~ ^https?://[A-Za-z0-9.:-]+/api$ ]] || { echo "::error::Direccion de API rara: debe terminar en /api"; exit 1; }
gym=app/src/environments/environment.ts
nutri=app/nutri/environment.ts
ajenas="$(sed -n "s/.*api\(Token\|BaseUrl\): '\([^']\+\)'.*/\2/p" "$gym" "$nutri")"
for f in "$gym" "$nutri"; do
    sed -i "s#apiBaseUrl: '[^']*'#apiBaseUrl: '$API'#; s#apiToken: '[^']*'#apiToken: ''#" "$f"
    grep -q "apiBaseUrl: '$API'" "$f"
    grep -q "apiToken: ''" "$f"
done
sed -i "s#otraApp: ''#otraApp: 'nutri/'#" "$gym"
sed -i "s#otraApp: ''#otraApp: '../'#" "$nutri"
# MSYS_NO_PATHCONV: en Windows, Git Bash convertiria /nutri/ en una carpeta del disco
(cd app && npx ng build && MSYS_NO_PATHCONV=1 npx ng build nutri --base-href /nutri/)
rm -rf deploy-persona
mkdir -p deploy-persona/nutri
cp -r app/dist/gym-rutinas/browser/. deploy-persona/
cp -r app/dist/nutri/browser/. deploy-persona/nutri/
# fuera de los buscadores y de los marcos de otras paginas
cat > deploy-persona/_headers <<'H'
/*
  X-Robots-Tag: noindex
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
H
# lo que nunca debe pasar: su app con la clave o la direccion de otra persona
while IFS= read -r ajena; do
    if [ -n "$ajena" ] && [ "$ajena" != "$API" ] && grep -rqF "$ajena" deploy-persona; then
        echo "::error::La app de otra persona lleva una clave o una direccion ajena: no se publica."
        exit 1
    fi
done <<< "$ajenas"
grep -qF "$API" deploy-persona/*.js
grep -qF "$API" deploy-persona/nutri/*.js
grep -q '<base href="/nutri/">' deploy-persona/nutri/index.html
echo "Listas en deploy-persona/ para $API"
