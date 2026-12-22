<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_token();

$data = json_input();
$fecha = $data['fecha_entreno'] ?? date('Y-m-d');
$items = $data['items'] ?? [];

if (!is_array($items) || count($items) === 0) {
    json_response(['ok' => false, 'error' => 'No hay series para guardar'], 400);
}

$fechaValida = DateTimeImmutable::createFromFormat('Y-m-d', (string) $fecha);
if (!$fechaValida || $fechaValida->format('Y-m-d') !== $fecha) {
    json_response(['ok' => false, 'error' => 'Fecha invalida'], 400);
}

// reemplazar: true -> el envio trae TODAS las series hechas del dia: se borran
// las que ya habia de esa fecha y se guardan estas, en la misma transaccion.
// Asi volver a guardar (o reenviar desde la cola sin conexion) ACTUALIZA el
// entreno en vez de duplicar series. Sin el campo, se inserta como siempre.
$reemplazar = !empty($data['reemplazar']);

$pdo = db();
$pdo->beginTransaction();

try {
    if ($reemplazar) {
        $pdo->prepare('DELETE FROM registro_series WHERE fecha_entreno = ?')->execute([$fecha]);
    }
    $stmt = $pdo->prepare(
        'INSERT INTO registro_series
        (plan_id, fecha_entreno, ejercicio, tecnica, numero_serie, peso_kg, repeticiones, rpe, notas)
        VALUES
        (:plan_id, :fecha_entreno, :ejercicio, :tecnica, :numero_serie, :peso_kg, :repeticiones, :rpe, :notas)'
    );

    // Un plan_id que ya no existe (la semana se volvio a subir mientras la app
    // tenia la rutina abierta) haria fallar TODO el guardado por la llave
    // foranea. Mejor guardar la serie sin enlace que perder el entreno.
    $ids = [];
    foreach ($items as $item) {
        if (isset($item['plan_id']) && (int) $item['plan_id'] > 0) {
            $ids[(int) $item['plan_id']] = true;
        }
    }
    $existen = [];
    if ($ids) {
        $q = $pdo->query('SELECT id FROM plan_rutina WHERE id IN (' . implode(',', array_keys($ids)) . ')');
        foreach ($q->fetchAll(PDO::FETCH_COLUMN) as $id) {
            $existen[(int) $id] = true;
        }
    }

    $inserted = 0;
    foreach ($items as $item) {
        $rpe = (int) ($item['rpe'] ?? 0);
        if ($rpe < 1 || $rpe > 10) {
            throw new InvalidArgumentException('RPE debe estar entre 1 y 10');
        }

        $stmt->execute([
            ':plan_id' => isset($item['plan_id']) && isset($existen[(int) $item['plan_id']]) ? (int) $item['plan_id'] : null,
            ':fecha_entreno' => $fecha,
            ':ejercicio' => trim((string) ($item['ejercicio'] ?? '')),
            ':tecnica' => $item['tecnica'] ?? null,
            ':numero_serie' => (int) ($item['numero_serie'] ?? 1),
            ':peso_kg' => (float) ($item['peso_kg'] ?? 0),
            ':repeticiones' => (int) ($item['repeticiones'] ?? 0),
            ':rpe' => $rpe,
            // notas VARCHAR(255): una nota larga no debe tumbar el entreno entero.
            // Recorte por caracteres (regex /u), sin depender de mbstring.
            ':notas' => (isset($item['notas']) && trim((string) $item['notas']) !== '')
                ? preg_replace('/^(.{0,200}).*$/us', '$1', trim((string) $item['notas']))
                : null,
        ]);
        $inserted++;
    }

    $pdo->commit();
    json_response(['ok' => true, 'inserted' => $inserted, 'reemplazado' => $reemplazar]);
} catch (Throwable $e) {
    $pdo->rollBack();
    json_response(['ok' => false, 'error' => $e->getMessage()], 400);
}
