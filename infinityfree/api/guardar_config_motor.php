<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/config_motor_tabla.php';
require_token();

// POST {config: {...}} -> {ok}. Reemplaza la config completa (la manda
// python-engine/config_nube.py cuando cambio). Solo un objeto JSON de hasta 60 KB.
$data = json_input();
$config = $data['config'] ?? null;
// objeto = arreglo con llaves de texto (una lista [..] no es una config)
if (!is_array($config) || $config === [] || array_keys($config) === range(0, count($config) - 1)) {
    json_response(['ok' => false, 'error' => 'config debe ser un objeto JSON'], 400);
}
$texto = json_encode($config, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
if ($texto === false || strlen($texto) > 60000) {
    json_response(['ok' => false, 'error' => 'config invalida o demasiado grande'], 400);
}

try {
    $pdo = db();
    asegurar_tabla_config_motor($pdo);
    $stmt = $pdo->prepare(
        'INSERT INTO config_motor (id, config) VALUES (1, :config)
         ON DUPLICATE KEY UPDATE config = VALUES(config)'
    );
    $stmt->execute([':config' => $texto]);
    json_response(['ok' => true]);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Error al guardar'], 500);
}
