<?php
declare(strict_types=1);

// Accesorios que cambian de sesion cuando mueves un dia en "Mi semana".
//
// La fila del plan se MUEVE (UPDATE), no se borra y se crea: conserva su id y las
// series que ya la usan no pierden el enlace (registro_series.plan_id). Lo que decia
// el motor se guarda en plan_ajuste para poder volver con "Restaurar".
//
// Cada envio trae TODOS los cambios de la semana: primero se deshace lo anterior y
// luego se aplica lo nuevo, asi mover dos veces no acumula nada. Una fila con series
// registradas ya se entreno: no se toca en ningun sentido.

function asegurar_tabla_ajustes(PDO $pdo): void
{
    // si el motor vuelve a subir la semana, sus filas se borran y los ajustes con ellas
    $pdo->exec(
        "CREATE TABLE IF NOT EXISTS plan_ajuste (
            plan_id INT UNSIGNED NOT NULL PRIMARY KEY,
            semana_inicio DATE NOT NULL,
            dia_semana TINYINT UNSIGNED NOT NULL,
            nombre_dia VARCHAR(80) NOT NULL,
            orden INT UNSIGNED NOT NULL,
            notas VARCHAR(255) NULL,
            INDEX idx_ajuste_semana (semana_inicio),
            CONSTRAINT fk_ajuste_plan FOREIGN KEY (plan_id) REFERENCES plan_rutina(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    );
}

/** Las filas movidas, como las puso el motor (misma forma que get_rutina_hoy). */
function leer_originales(PDO $pdo, string $semana): array
{
    $q = $pdo->prepare(
        'SELECT a.plan_id AS id, a.semana_inicio, a.dia_semana, a.nombre_dia, p.bloque, a.orden, p.ejercicio, p.tecnica,
                p.series_objetivo, p.reps_min, p.reps_max, p.descanso_seg, p.peso_sugerido, a.notas
         FROM plan_ajuste a JOIN plan_rutina p ON p.id = a.plan_id
         WHERE a.semana_inicio = :s ORDER BY a.dia_semana, a.orden'
    );
    $q->execute([':s' => $semana]);
    return $q->fetchAll(PDO::FETCH_ASSOC);
}

/** Lista limpia de cambios {id, dia, orden, nota}; lanza si algo no cuadra. */
function validar_cambios(array $cambios): array
{
    if (count($cambios) > 100) {
        throw new InvalidArgumentException('Demasiados cambios');
    }
    $ok = [];
    foreach ($cambios as $c) {
        $id = (int) ($c['id'] ?? 0);
        $dia = (int) ($c['dia'] ?? 0);
        $orden = (int) ($c['orden'] ?? 0);
        if ($id < 1 || $dia < 1 || $dia > 7 || $orden < 1 || $orden > 60) {
            throw new InvalidArgumentException('Cambio invalido: se espera {id, dia 1-7, orden 1-60, nota}');
        }
        $nota = $c['nota'] ?? null;
        $ok[$id] = [
            'dia' => $dia,
            'orden' => $orden,
            // null = se queda la nota del motor. Recorte por caracteres, sin mbstring
            'nota' => $nota === null ? null : preg_replace('/^(.{0,255}).*$/us', '$1', trim((string) $nota)),
        ];
    }
    return $ok;
}

/** Deshace los ajustes de la semana y aplica estos. Devuelve cuantas filas cambio. */
function aplicar_cambios_plan(PDO $pdo, string $semana, array $cambios): int
{
    $cambios = validar_cambios($cambios);
    $pdo->beginTransaction();
    try {
        $q = $pdo->prepare('SELECT id, dia_semana, nombre_dia, orden, notas FROM plan_rutina WHERE semana_inicio = :s AND activo = 1');
        $q->execute([':s' => $semana]);
        $filas = [];
        foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $f) {
            $filas[(int) $f['id']] = $f;
        }
        $q = $pdo->prepare('SELECT DISTINCT r.plan_id FROM registro_series r JOIN plan_rutina p ON p.id = r.plan_id WHERE p.semana_inicio = :s');
        $q->execute([':s' => $semana]);
        $entrenadas = array_flip(array_map('intval', $q->fetchAll(PDO::FETCH_COLUMN)));

        $poner = $pdo->prepare('UPDATE plan_rutina SET dia_semana = :d, nombre_dia = :n, orden = :o, notas = :t WHERE id = :id');
        $borrar = $pdo->prepare('DELETE FROM plan_ajuste WHERE plan_id = :id');
        $q = $pdo->prepare('SELECT plan_id, dia_semana, nombre_dia, orden, notas FROM plan_ajuste WHERE semana_inicio = :s');
        $q->execute([':s' => $semana]);
        foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $o) {
            $id = (int) $o['plan_id'];
            if (isset($entrenadas[$id]) || !isset($filas[$id])) {
                continue;
            }
            $poner->execute([':d' => (int) $o['dia_semana'], ':n' => $o['nombre_dia'], ':o' => (int) $o['orden'], ':t' => $o['notas'], ':id' => $id]);
            $borrar->execute([':id' => $id]);
            $filas[$id] = array_merge($filas[$id], $o);
        }

        // el nombre de cada dia es el de sus filas originales, no lo manda el telefono
        $nombres = [];
        foreach ($filas as $f) {
            $nombres[(int) $f['dia_semana']] = $f['nombre_dia'];
        }
        $guardar = $pdo->prepare(
            'INSERT INTO plan_ajuste (plan_id, semana_inicio, dia_semana, nombre_dia, orden, notas) VALUES (:id, :s, :d, :n, :o, :t)'
        );
        $n = 0;
        foreach ($cambios as $id => $c) {
            if (!isset($filas[$id]) || isset($entrenadas[$id]) || !isset($nombres[$c['dia']])) {
                continue;
            }
            $f = $filas[$id];
            $guardar->execute([':id' => $id, ':s' => $semana, ':d' => (int) $f['dia_semana'], ':n' => $f['nombre_dia'], ':o' => (int) $f['orden'], ':t' => $f['notas']]);
            $poner->execute([':d' => $c['dia'], ':n' => $nombres[$c['dia']], ':o' => $c['orden'], ':t' => $c['nota'] ?? $f['notas'], ':id' => $id]);
            $n++;
        }
        $pdo->commit();
        return $n;
    } catch (Throwable $e) {
        $pdo->rollBack();
        throw $e;
    }
}
