<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_token();

// Corrige el NOMBRE de un ejercicio ya registrado en un dia, sin tocar nada mas
// (peso, reps, RPE, notas, enlace al plan). Ej.: unas series anotadas como
// "Fondos en Banco" (peso corporal) que en realidad fueron en la maquina de triceps.
// Reenviar el dia completo con guardar_entreno.php borraria las notas viejas,
// que la API no devuelve.
//   POST {"fecha_entreno": "2026-07-20", "de": "Fondos en Banco", "a": "Press Triceps en Maquina"}

$data = json_input();
$fecha = (string) ($data['fecha_entreno'] ?? '');
$de = trim((string) ($data['de'] ?? ''));
$a = trim((string) ($data['a'] ?? ''));

$fechaValida = DateTimeImmutable::createFromFormat('Y-m-d', $fecha);
if (!$fechaValida || $fechaValida->format('Y-m-d') !== $fecha) {
    json_response(['ok' => false, 'error' => 'Fecha invalida'], 400);
}
if ($de === '' || $a === '' || $de === $a || strlen($a) > 150) {
    json_response(['ok' => false, 'error' => 'Nombres invalidos'], 400);
}

$stmt = db()->prepare('UPDATE registro_series SET ejercicio = :a WHERE fecha_entreno = :f AND ejercicio = :de');
$stmt->execute([':a' => $a, ':f' => $fecha, ':de' => $de]);
json_response(['ok' => true, 'renombradas' => $stmt->rowCount()]);
