<?php
declare(strict_types=1);

// La config del motor (python-engine/config_usuario.json) guardada en MySQL.
// GitHub Actions corre el motor en una maquina nueva cada vez y no conserva
// archivos; la config cambia sola (el "Aplicar" del check-in de calorias, el
// ultimo pesaje), asi que vive aqui: el motor la baja al empezar y la sube al
// terminar (python-engine/config_nube.py). Una sola fila (id = 1).
// La tabla se crea sola la primera vez.
function asegurar_tabla_config_motor(PDO $pdo): void
{
    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS config_motor (
            id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
            config MEDIUMTEXT NOT NULL,
            actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    );
}
