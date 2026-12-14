#!/usr/bin/env bash
# Sube una carpeta (deploy/ o deploy-nutri/) a htdocs/ de InfinityFree por FTPS.
#   FTP_USUARIO=... FTP_PASSWORD=... bash servidor/subir_ftp.sh deploy
#
# Reemplaza a SamKirkland/FTP-Deploy-Action: desde el 2026-12-14 el servidor le
# cortaba la conexion a media subida (ECONNRESET) y dejaba el archivo mas grande
# en 0 bytes. lftp reintenta cada archivo por su cuenta.
#
# El orden importa, para que la app en vivo nunca quede a medias:
#   1. todo menos index.html y sw.js (los .js nuevos llevan otro nombre: no pisan nada);
#   2. se comprueba que los .js y .css llegaron completos; si no, se reintenta;
#   3. index.html y sw.js, que son los que activan la version nueva;
#   4. se borran los .js y .css de versiones viejas. Nada mas se borra nunca
#      (config.php vive solo en el servidor).
set -euo pipefail
cd "$(dirname "$0")/.."
origen="${1:?falta la carpeta a subir}"
: "${FTP_USUARIO:?}" "${FTP_PASSWORD:?}"
servidor="${FTP_SERVIDOR:-ftpupload.net}"
export LFTP_PASSWORD="$FTP_PASSWORD"
test -s "$origen/index.html"

ftp() {
    lftp --env-password -u "$FTP_USUARIO" -e "
        set cmd:fail-exit true
        set ftp:ssl-force true
        set ftp:ssl-protect-data true
        set ssl:verify-certificate true
        set net:timeout 30
        set net:max-retries 4
        set net:reconnect-interval-base 8
        set xfer:clobber true
        $1
        bye" "ftp://$servidor"
}

# "tamano nombre" de los .js y .css que hay en el servidor
listar() { ftp "cls -1 --size --block-size=1 htdocs/*.js htdocs/*.css" | awk '{n=$2; sub(/^.*\//, "", n); print $1, n}'; }

completos() {
    local remoto f n mal=0
    remoto="$(listar)" || return 1
    for f in "$origen"/*.js "$origen"/*.css; do
        n="$(basename "$f")"
        [ "$n" = sw.js ] && continue
        if ! grep -qx "$(stat -c %s "$f") $n" <<<"$remoto"; then
            echo "  incompleto en el servidor: $n ($(awk -v n="$n" '$2==n{print $1}' <<<"$remoto") de $(stat -c %s "$f") bytes)"
            mal=1
        fi
    done
    return $mal
}

ok=no
for intento in 1 2 3 4; do
    echo "== Intento $intento: $origen -> htdocs/"
    if ftp "mirror --reverse --verbose=1 --no-perms --exclude-glob index.html --exclude-glob sw.js $origen htdocs" && completos; then
        ok=si
        break
    fi
    sleep $((intento * 30))
done
if [ "$ok" != si ]; then
    echo "::error::La subida no se completo. La app en vivo sigue en la version anterior, completa."
    exit 1
fi

for intento in 1 2 3; do
    if ftp "put -O htdocs $origen/sw.js; put -O htdocs $origen/index.html"; then
        echo "== Version nueva activa"
        ok=activa
        break
    fi
    sleep 20
done
[ "$ok" = activa ] || { echo "::error::No se pudo subir index.html: vuelve a lanzar el trabajo."; exit 1; }

# limpieza: no es grave si falla
viejos="$(listar | awk '{print $2}' | grep -E '^(main|chunk|styles|polyfills)-[A-Z0-9]+\.(js|css)$' | while read -r n; do
    [ -e "$origen/$n" ] || echo "htdocs/$n"; done || true)"
if [ -n "$viejos" ]; then
    ftp "rm -f $(tr '\n' ' ' <<<"$viejos") htdocs/.ftp-deploy-sync-state.json" && echo "Versiones viejas borradas: $(wc -l <<<"$viejos")" || true
fi
