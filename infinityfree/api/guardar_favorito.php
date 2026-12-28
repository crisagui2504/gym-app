<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/favoritos_tabla.php';
require_once __DIR__ . '/no_me_gusta_tabla.php';
require_token();

// POST {id: 'pollo_mole'}             -> la marca ❤️ (y si estaba en "no me gusta", sale de ahi)
// POST {id: 'pollo_mole', baja: true} -> le quita el ❤️
// Marcarla dos veces es seguro (no duplica).
$data = json_input();
$id = trim((string) ($data['id'] ?? ''));
if (!preg_match('/^[a-z0-9_]{1,60}$/', $id)) {
    json_response(['ok' => false, 'error' => 'Id invalido'], 400);
}

try {
    $pdo = db();
    asegurar_tabla_favoritos($pdo);
    if (!empty($data['baja'])) {
        $pdo->prepare('DELETE FROM menu_favoritos WHERE id = ?')->execute([$id]);
        json_response(['ok' => true, 'baja' => true]);
    }
    asegurar_tabla_no_me_gusta($pdo);
    $pdo->beginTransaction();
    $pdo->prepare('INSERT IGNORE INTO menu_favoritos (id) VALUES (?)')->execute([$id]);
    $pdo->prepare("DELETE FROM menu_no_me_gusta WHERE tipo = 'receta' AND id = ?")->execute([$id]);
    $pdo->commit();
    json_response(['ok' => true]);
} catch (Throwable $e) {
    if (isset($pdo) && $pdo->inTransaction()) {
        $pdo->rollBack();
    }
    json_response(['ok' => false, 'error' => 'No se pudo guardar'], 500);
}
