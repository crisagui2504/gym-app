#!/usr/bin/env bash
# Sube una carpeta (deploy/ o deploy-nutri/) a htdocs/ de InfinityFree por FTPS, con curl.
#   FTP_USUARIO=... FTP_PASSWORD=... bash servidor/subir_ftp.sh deploy
#
# Reemplaza a SamKirkland/FTP-Deploy-Action: desde el 2026-12-14 el servidor le
# cortaba la conexion a media subida (ECONNRESET), dejaba el archivo mas grande en
# 0 bytes y habia que empezar de nuevo. Aqui cada archivo se reintenta por su cuenta.
#
# El orden importa, para que la app en vivo nunca quede a medias:
#   1. todo menos index.html y sw.js (los .js nuevos llevan otro nombre: no pisan nada),
#      comprobando que cada archivo llego completo;
#   2. sw.js e index.html, que son los que activan la version nueva;
#   3. se borran los .js y .css de versiones viejas. Nada mas se borra nunca
#      (config.php vive solo en el servidor).
set -euo pipefail
cd "$(dirname "$0")/.."
origen="${1:?falta la carpeta a subir}"
: "${FTP_USUARIO:?}" "${FTP_PASSWORD:?}"
BASE="ftp://${FTP_SERVIDOR:-ftpupload.net}/htdocs"
test -s "$origen/index.html"

# usuario y contrasena en un archivo privado: en la linea de comandos los veria `ps`
secreto="$(mktemp)"; errores="$(mktemp)"; chmod 600 "$secreto"
trap 'rm -f "$secreto" "$errores"' EXIT
escapar() { printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'; }
printf 'user = "%s:%s"\n' "$(escapar "$FTP_USUARIO")" "$(escapar "$FTP_PASSWORD")" > "$secreto"

# FTP_SIN_TLS=1 es solo para ensayarlo contra un servidor local
tls=(--ssl-reqd); [ -z "${FTP_SIN_TLS:-}" ] || tls=()
pedir() { curl -K "$secreto" ${tls[@]+"${tls[@]}"} --silent --show-error --connect-timeout 20 --max-time 180 "$@" 2>"$errores"; }
# lo que fallo, sin el usuario, a la vista en GitHub (los registros piden sesion; los avisos no)
avisar() { echo "::warning::$1 $(tail -n 1 "$errores" | sed "s/$(printf '%s' "$FTP_USUARIO" | sed 's/[^A-Za-z0-9_]/./g')/***/g" | cut -c1-200)"; }

# Bytes que hay en el servidor de un archivo (vacio si no esta)
bytes_remotos() { pedir --head "$BASE/$1" | tr -d '\r' | awk 'tolower($1)=="content-length:"{print $2}'; }

# Sube un archivo y comprueba que llego completo; reintenta con esperas cada vez mas largas
subir() {
    local ruta="$1" total n
    total="$(stat -c %s "$origen/$ruta")"
    for n in 1 2 3 4 5 6; do
        if pedir --ftp-create-dirs -T "$origen/$ruta" "$BASE/$ruta" >/dev/null && [ "$(bytes_remotos "$ruta")" = "$total" ]; then
            [ "$n" = 1 ] || echo "   $ruta: al intento $n"
            return 0
        fi
        [ "$n" != 3 ] || avisar "$ruta: van 3 intentos."
        sleep $((n * ${FTP_ESPERA:-6}))
    done
    avisar "$ruta: no se pudo subir en 6 intentos."
    return 1
}

echo "== $origen -> htdocs/"
cuenta=0
while IFS= read -r ruta; do
    subir "$ruta" || { echo "::error::La subida no se completo. La app en vivo sigue en la version anterior, completa."; exit 1; }
    cuenta=$((cuenta + 1))
done < <(cd "$origen" && find . -type f ! -path ./index.html ! -path ./sw.js -printf '%P\n' | sort)
echo "$cuenta archivos completos"

for ruta in sw.js index.html; do
    [ -e "$origen/$ruta" ] || continue
    subir "$ruta" || { echo "::error::No se pudo subir $ruta: vuelve a lanzar el trabajo."; exit 1; }
done
echo "== Version nueva activa"

# limpieza: no es grave si falla
viejos="$(pedir --list-only "$BASE/" | tr -d '\r' | grep -E '^(main|chunk|styles|polyfills)-[A-Z0-9]+\.(js|css)$' | while read -r n; do
    [ -e "$origen/$n" ] || echo "$n"; done || true)"
for n in $viejos; do
    pedir --list-only -Q "-DELE /htdocs/$n" "$BASE/" >/dev/null && echo "Version vieja borrada: $n" || true
done
exit 0
