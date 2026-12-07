<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/config_motor_tabla.php';
require_token();

// GET -> {ok, config: {...} | null, actualizado_en: 'YYYY-MM-DD HH:MM:SS' | null}
// null si todavia nadie la ha subido. Lo usa python-engine/config_nube.py.
$pdo = db();
asegurar_tabla_config_motor($pdo);
$fila = $pdo->query('SELECT config, actualizado_en FROM config_motor WHERE id = 1')->fetch();
if (!$fila) {
    json_response(['ok' => true, 'config' => null, 'actualizado_en' => null]);
}
$config = json_decode((string) $fila['config'], true);
json_response([
    'ok' => true,
    'config' => is_array($config) ? $config : null,
    'actualizado_en' => $fila['actualizado_en'],
]);
