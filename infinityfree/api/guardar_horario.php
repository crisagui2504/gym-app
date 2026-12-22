<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/horario_tabla.php';
require_once __DIR__ . '/ajustes_plan.php';
require_token();

$body = json_input();
$rawFecha = (string) ($body['semana_inicio'] ?? date('Y-m-d'));
try {
    $semanaInicio = monday_for_date($rawFecha);
} catch (Throwable $e) {
    json_response(['ok' => false, 'error' => 'Fecha invalida'], 400);
}

$pdo = db();
asegurar_tabla_horario($pdo);

// "cambios" (opcional): los accesorios que cambian de sesion con el dia movido. Solo lo
// manda GymTracker; el espejo de Nutri no lo trae y alli no hay plan. Si fallan, el
// orden de los dias se guarda igual: es lo que usan Nutri y el recordatorio.
function aplicar_cambios_si_hay(PDO $pdo, array $body, string $semana): array
{
    if (!isset($body['cambios']) || !is_array($body['cambios'])) {
        return [];
    }
    try {
        asegurar_tabla_ajustes($pdo);
        return ['aplicados' => aplicar_cambios_plan($pdo, $semana, $body['cambios'])];
    } catch (Throwable $e) {
        return ['aplicados' => 0, 'error_cambios' => $e instanceof InvalidArgumentException ? $e->getMessage() : 'No se pudieron mover los accesorios'];
    }
}

$restaurar = !empty($body['restaurar']) || !array_key_exists('orden', $body) || $body['orden'] === null;
if (!$restaurar) {
    if (!is_array($body['orden']) || count($body['orden']) !== 7) {
        json_response(['ok' => false, 'error' => 'Orden invalido: se esperan 7 dias'], 400);
    }
    $orden = array_map('intval', array_values($body['orden']));
    $copia = $orden;
    sort($copia);
    if ($copia !== [1, 2, 3, 4, 5, 6, 7]) {
        json_response(['ok' => false, 'error' => 'Orden invalido: debe ser permutacion de 1..7'], 400);
    }
    if ($orden === [1, 2, 3, 4, 5, 6, 7]) {
        $restaurar = true;
    }
}

if ($restaurar) {
    $del = $pdo->prepare('DELETE FROM horario_semana WHERE semana_inicio = :sem');
    $del->execute([':sem' => $semanaInicio]);
    json_response(['ok' => true, 'semana_inicio' => $semanaInicio, 'orden' => null] + aplicar_cambios_si_hay($pdo, $body, $semanaInicio));
}

$up = $pdo->prepare(
    'INSERT INTO horario_semana (semana_inicio, orden) VALUES (:sem, :ord)
     ON DUPLICATE KEY UPDATE orden = VALUES(orden)'
);
$up->execute([
    ':sem' => $semanaInicio,
    ':ord' => json_encode($orden),
]);

json_response(['ok' => true, 'semana_inicio' => $semanaInicio, 'orden' => $orden] + aplicar_cambios_si_hay($pdo, $body, $semanaInicio));
