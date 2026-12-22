<?php
// Pruebas de los accesorios que cambian de sesion (infinityfree/api/ajustes_plan.php).
// Usan una base SQLite en memoria: nunca tocan la MySQL real.
//   php infinityfree/tests/ajustes_plan.test.php
//   (Windows sin php.ini: php -d extension_dir=ext -d extension=pdo_sqlite ...)
declare(strict_types=1);
require __DIR__ . '/../api/ajustes_plan.php';

$fallas = 0;
function check(string $nombre, bool $ok, $detalle = null): void
{
    global $fallas;
    echo '[' . ($ok ? 'OK ' : 'X  ') . "] $nombre" . (!$ok && $detalle !== null ? '  -> ' . json_encode($detalle) : '') . "\n";
    $fallas += $ok ? 0 : 1;
}

function base(): PDO
{
    $pdo = new PDO('sqlite::memory:', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    $pdo->exec('PRAGMA foreign_keys = ON');
    $pdo->exec('CREATE TABLE plan_rutina (id INTEGER PRIMARY KEY, semana_inicio TEXT, dia_semana INT, nombre_dia TEXT, bloque TEXT, orden INT, ejercicio TEXT,
        tecnica TEXT, series_objetivo REAL, reps_min INT, reps_max INT, descanso_seg INT, peso_sugerido REAL, notas TEXT, activo INT DEFAULT 1)');
    $pdo->exec('CREATE TABLE registro_series (id INTEGER PRIMARY KEY, plan_id INT REFERENCES plan_rutina(id) ON DELETE SET NULL, ejercicio TEXT)');
    $pdo->exec('CREATE TABLE plan_ajuste (plan_id INTEGER PRIMARY KEY REFERENCES plan_rutina(id) ON DELETE CASCADE, semana_inicio TEXT NOT NULL,
        dia_semana INT NOT NULL, nombre_dia TEXT NOT NULL, orden INT NOT NULL, notas TEXT)');
    $ins = $pdo->prepare('INSERT INTO plan_rutina (id, semana_inicio, dia_semana, nombre_dia, bloque, orden, ejercicio, series_objetivo, notas) VALUES (?,?,?,?,?,?,?,?,?)');
    foreach ([
        [1, 'S', 2, 'Legs A', 'A - Fuerza maxima', 1, 'Sentadilla', 3, 'n1'], [2, 'S', 2, 'Legs A', 'C - Aislamiento', 2, 'Laterales', 3, 'n2'],
        [3, 'S', 5, 'Push B', 'A - Fuerza maxima', 1, 'Press', 3, null], [4, 'S', 5, 'Push B', 'C - Aislamiento', 2, 'Crunch', 3, 'n4'],
        [5, 'S', 3, 'Pull A', 'C - Aislamiento', 1, 'Face Pull', 4, 'n5'], [9, 'OTRA', 2, 'Legs A', 'C - Aislamiento', 1, 'De otra semana', 3, 'n9'],
    ] as $f) {
        $ins->execute($f);
    }
    return $pdo;
}
$plan = fn (PDO $p) => $p->query('SELECT id, semana_inicio, dia_semana, nombre_dia, orden, notas FROM plan_rutina ORDER BY id')->fetchAll();
$fila = function (PDO $p, int $id) { return $p->query("SELECT dia_semana d, nombre_dia n, orden o, notas t FROM plan_rutina WHERE id = $id")->fetch(); };

echo "== Mover y volver ==\n";
$p = base();
$antes = $plan($p);
$n = aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 2, 'orden' => 2, 'nota' => 'Ajuste: jueves'], ['id' => 2, 'dia' => 3, 'orden' => 2, 'nota' => null]]);
check('aplica los dos', $n === 2, $n);
check('la fila cambia de dia, nombre, orden y nota y conserva su id', $fila($p, 4) == ['d' => 2, 'n' => 'Legs A', 'o' => 2, 't' => 'Ajuste: jueves'], $fila($p, 4));
check('nota null = se queda la del motor', $fila($p, 2) == ['d' => 3, 'n' => 'Pull A', 'o' => 2, 't' => 'n2'], $fila($p, 2));
$o = leer_originales($p, 'S');
check('guarda como lo puso el motor', count($o) === 2 && $o[1]['id'] == 4 && $o[1]['dia_semana'] == 5 && $o[1]['nombre_dia'] === 'Push B' && $o[1]['notas'] === 'n4' && $o[1]['ejercicio'] === 'Crunch', $o);
aplicar_cambios_plan($p, 'S', []);
check('Restaurar (lista vacia) deja el plan identico', $plan($p) == $antes && leer_originales($p, 'S') === []);

echo "\n== Mover dos veces no acumula ==\n";
aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 2, 'orden' => 3, 'nota' => 'uno']]);
aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 3, 'orden' => 2, 'nota' => 'dos']]);
check('queda solo el ultimo', $fila($p, 4)['d'] == 3 && $fila($p, 4)['t'] === 'dos');
check('y el original sigue siendo el del motor', leer_originales($p, 'S')[0]['dia_semana'] == 5 && leer_originales($p, 'S')[0]['notas'] === 'n4');
aplicar_cambios_plan($p, 'S', [['id' => 2, 'dia' => 5, 'orden' => 2, 'nota' => null]]);
check('lo que ya no se pide vuelve a su dia', $fila($p, 4) == ['d' => 5, 'n' => 'Push B', 'o' => 2, 't' => 'n4'], $fila($p, 4));

echo "\n== Lo entrenado no se toca ==\n";
$p = base();
aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 2, 'orden' => 2, 'nota' => 'x']]);
$p->exec("INSERT INTO registro_series (plan_id, ejercicio) VALUES (4, 'Crunch'), (5, 'Face Pull')");
aplicar_cambios_plan($p, 'S', [['id' => 5, 'dia' => 5, 'orden' => 3, 'nota' => 'y']]);
check('una fila movida y ya entrenada se queda donde la hiciste', $fila($p, 4)['d'] == 2, $fila($p, 4));
check('una fila entrenada no se mueve', $fila($p, 5)['d'] == 3);
check('las series siguen enlazadas', $p->query('SELECT COUNT(*) FROM registro_series WHERE plan_id IN (4, 5)')->fetchColumn() == 2);

echo "\n== Entradas raras ==\n";
$p = base();
$antes = $plan($p);
check('no toca filas de otra semana ni ids que no existen', aplicar_cambios_plan($p, 'S', [['id' => 9, 'dia' => 3, 'orden' => 1, 'nota' => null], ['id' => 77, 'dia' => 3, 'orden' => 1, 'nota' => null]]) === 0 && $plan($p) == $antes);
check('no manda nada a un dia sin sesion', aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 7, 'orden' => 1, 'nota' => null]]) === 0 && $plan($p) == $antes);
foreach ([['id' => 4, 'dia' => 8, 'orden' => 1], ['id' => 0, 'dia' => 2, 'orden' => 1], ['id' => 4, 'dia' => 2, 'orden' => 0]] as $malo) {
    $lanzo = false;
    try {
        aplicar_cambios_plan($p, 'S', [['id' => 2, 'dia' => 3, 'orden' => 2, 'nota' => null], $malo]);
    } catch (InvalidArgumentException $e) {
        $lanzo = true;
    }
    check('rechaza ' . json_encode($malo) . ' sin cambiar nada', $lanzo && $plan($p) == $antes);
}
aplicar_cambios_plan($p, 'S', [['id' => 4, 'dia' => 2, 'orden' => 2, 'nota' => str_repeat('ñ', 300)]]);
check('una nota larga se corta a 255 caracteres (no bytes)', preg_match('/^ñ{255}$/u', $fila($p, 4)['t']) === 1);
$p->exec("DELETE FROM plan_rutina WHERE semana_inicio = 'S'");
check('si el motor vuelve a subir la semana, los ajustes viejos se van', $p->query('SELECT COUNT(*) FROM plan_ajuste')->fetchColumn() == 0);

echo "\nRESULTADO: " . ($fallas ? "$fallas pruebas FALLARON" : 'todas las pruebas pasaron.') . "\n";
exit($fallas ? 1 : 0);
