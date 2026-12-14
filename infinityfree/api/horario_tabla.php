<?php
declare(strict_types=1);

// Reacomodo semanal de dias ("Mi semana" en GymTracker):
//   semana_inicio  lunes de la semana (YYYY-MM-DD)
//   orden          JSON con los 7 numeros de sesion [s1..s7] (permutacion de 1..7)
//                  donde orden[cal - 1] es la sesion del plan asignada al dia cal.
// Lo leen GymTracker, Nutri (para cambiar las kcal del dia entre pesas y descanso)
// y recordatorio.py (para avisar el dia real en que vas a entrenar).
function asegurar_tabla_horario(PDO $pdo): void
{
    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS horario_semana (
            semana_inicio DATE NOT NULL PRIMARY KEY,
            orden VARCHAR(64) NOT NULL,
            actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    );
}
