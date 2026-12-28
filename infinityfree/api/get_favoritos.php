<?php
declare(strict_types=1);

require_once __DIR__ . '/bootstrap.php';
require_once __DIR__ . '/favoritos_tabla.php';
require_token();

// Tus recetas favoritas: {ok, recetas: [...]}, de la primera que marcaste a la ultima.
// Las leen la app y el motor (menu.py).
$pdo = db();
asegurar_tabla_favoritos($pdo);
$recetas = $pdo->query('SELECT id FROM menu_favoritos ORDER BY creado_en ASC, id ASC')->fetchAll(PDO::FETCH_COLUMN);

json_response(['ok' => true, 'recetas' => $recetas]);
