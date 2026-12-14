# La API (PHP + MySQL en InfinityFree)

Guarda y sirve todos los datos. El mismo código se publica en dos sitios, cada uno con su base:

| Sitio | Qué guarda |
|---|---|
| `aguilarmunoz.infinityfree.me` (entreno) | Rutina, series, encuesta, preferencias, avisos, reloj y config del motor |
| `crisrodrigo.infinityfree.io` (Nutri) | Proteína, peso, metas, menú, "no me gusta" y check-in |

La entrada y la respuesta de cada endpoint: [`../DOCUMENTACION.md`, sección 8](../DOCUMENTACION.md#8-api-php).

## Instalar

1. Crea la base MySQL en InfinityFree e importa `schema.sql` en phpMyAdmin. Las tablas marcadas con *(auto)* también se crean solas.
2. Copia `api/config.example.php` como `config.php` **directo en el servidor** (`htdocs/api/`) y llena los datos de la base y un `API_TOKEN` largo. No se versiona, y ni el CI ni `deploy/` lo tocan. (El de Nutri sí lo arma el CI, con sus secretos).
3. Lo demás lo publica GitHub Actions en cada push a `main`. A mano: `Construir app para subir.bat`.

## Endpoints

Todos piden `X-API-Token` (o `?token=` en GET).

| Grupo | Endpoints |
|---|---|
| Entreno | `get_rutina_hoy`, `get_historial`, `guardar_entreno`, `actualizar_plan`, `exportar_csv`, `get_notas` |
| Encuesta y preferencias | `guardar_feedback`, `get_feedback`, `guardar_preferencia`, `get_preferencias` |
| Avisos push | `guardar_suscripcion`, `get_suscripciones` |
| Reloj | `guardar_reloj`, `get_reloj` |
| Días movidos (en los dos sitios) | `guardar_horario`, `get_horario` |
| Config del motor | `get_config_motor`, `guardar_config_motor` |
| Comida (Nutri) | `guardar_proteina`, `get_nutricion`, `guardar_meta_nutricion`, `guardar_menu`, `get_menu`, `guardar_no_me_gusta`, `get_no_me_gusta` |
| Peso y check-in (Nutri) | `guardar_peso`, `get_peso`, `get_checkin`, `guardar_checkin`, `aplicar_ajuste` |

Archivos de apoyo: `bootstrap.php` (CORS, conexión, token y JSON) y los `*_tabla.php`, que crean las tablas automáticas.

Las tablas, una por una: [sección 9](../DOCUMENTACION.md#9-modelo-de-datos-mysql).

## `.htaccess`

- Lo que no es un archivo va a `index.html`. Así se evitan los 404, que InfinityFree castiga.
- `index.html`, `sw.js` y el manifiesto van sin caché, para que el teléfono cargue la versión nueva después de cada despliegue.
