<?php
declare(strict_types=1);

// Favoritos del menu (❤️): recetas que quieres volver a comer. Las marcas en la
// app (boton en cada comida o en el recetario) o en el dashboard; el generador
// (python-engine/menu.py) las repite y pone cosas parecidas.
// La tabla se crea sola la primera vez: no hace falta pasar por phpMyAdmin.
function asegurar_tabla_favoritos(PDO $pdo): void
{
    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS menu_favoritos (
            id VARCHAR(60) NOT NULL PRIMARY KEY,
            creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    );
}
