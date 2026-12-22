<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/horario_tabla.php';
require_once __DIR__ . '/ajustes_plan.php';
require_token();

$fecha = (string) ($_GET['semana_inicio'] ?? $_GET['fecha'] ?? date('Y-m-d'));
try {
    $semanaInicio = monday_for_date($fecha);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Fecha invalida'], 400);
}

$pdo = db();
asegurar_tabla_horario($pdo);

$stmt = $pdo->prepare('SELECT semana_inicio, orden, actualizado_en FROM horario_semana WHERE semana_inicio = :sem');
$stmt->execute([':sem' => $semanaInicio]);
$fila = $stmt->fetch();

$orden = null;
if ($fila && isset($fila['orden'])) {
    $dec = json_decode((string) $fila['orden'], true);
    if (is_array($dec) && count($dec) === 7) {
        $orden = array_map('intval', array_values($dec));
    }
}

// los accesorios movidos, como los puso el motor (para partir siempre del plan original).
// null = aqui no hay plan (Nutri) o no se pudo leer
try {
    asegurar_tabla_ajustes($pdo);
    $originales = leer_originales($pdo, $semanaInicio);
} catch (Throwable $e) {
    $originales = null;
}

json_response([
    'ok' => true,
    'semana_inicio' => $semanaInicio,
    'orden' => $orden,
    'actualizado_en' => $fila ? $fila['actualizado_en'] : null,
    'originales' => $originales,
]);
