-- Base de datos para Rutinas Inteligentes en InfinityFree/MySQL.
-- Ejecuta este archivo en phpMyAdmin antes de subir los endpoints PHP.

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";

CREATE TABLE IF NOT EXISTS plan_rutina (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  semana_inicio DATE NOT NULL,
  dia_semana TINYINT UNSIGNED NOT NULL COMMENT '1=Lunes, 7=Domingo',
  nombre_dia VARCHAR(80) NOT NULL,
  bloque VARCHAR(80) NULL,
  orden INT UNSIGNED NOT NULL DEFAULT 1,
  ejercicio VARCHAR(160) NOT NULL,
  tecnica VARCHAR(120) NULL,
  series_objetivo DECIMAL(4,1) NOT NULL DEFAULT 1,
  reps_min INT UNSIGNED NULL,
  reps_max INT UNSIGNED NULL,
  descanso_seg INT UNSIGNED NULL,
  peso_sugerido DECIMAL(6,2) NULL,
  notas VARCHAR(255) NULL,
  activo TINYINT(1) NOT NULL DEFAULT 1,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_plan_fecha_dia (semana_inicio, dia_semana, activo),
  INDEX idx_plan_ejercicio (ejercicio)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS registro_series (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  plan_id INT UNSIGNED NULL,
  fecha_entreno DATE NOT NULL,
  ejercicio VARCHAR(160) NOT NULL,
  tecnica VARCHAR(120) NULL,
  numero_serie INT UNSIGNED NOT NULL DEFAULT 1,
  peso_kg DECIMAL(6,2) NOT NULL DEFAULT 0,
  repeticiones INT UNSIGNED NOT NULL DEFAULT 0,
  rpe TINYINT UNSIGNED NOT NULL,
  tonelaje_serie DECIMAL(9,2) GENERATED ALWAYS AS (peso_kg * repeticiones) STORED,
  notas VARCHAR(255) NULL,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_rpe CHECK (rpe BETWEEN 1 AND 10),
  CONSTRAINT fk_registro_plan FOREIGN KEY (plan_id) REFERENCES plan_rutina(id) ON DELETE SET NULL,
  INDEX idx_registro_fecha (fecha_entreno),
  INDEX idx_registro_ejercicio_fecha (ejercicio, fecha_entreno)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sincronizaciones_plan (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  semana_inicio DATE NOT NULL,
  origen VARCHAR(40) NOT NULL DEFAULT 'python',
  payload_json JSON NULL,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Semana semilla. Cambia semana_inicio si quieres arrancar otra semana.
INSERT INTO plan_rutina
(semana_inicio, dia_semana, nombre_dia, bloque, orden, ejercicio, tecnica, series_objetivo, reps_min, reps_max, descanso_seg, peso_sugerido, notas)
VALUES
('2026-06-22', 1, 'Torso A - Fuerza', 'Fuerza maxima', 1, 'Press Militar Mancuernas (Sentado)', 'TOP SET', 1, 6, 8, 180, 25.00, 'Hombro prioritario'),
('2026-06-22', 1, 'Torso A - Fuerza', 'Fuerza maxima', 2, 'Press Militar Mancuernas (Sentado)', 'Back-off', 2, 8, 12, 180, 20.00, '-20% del top set'),
('2026-06-22', 1, 'Torso A - Fuerza', 'Fuerza maxima', 3, 'Remo con Mancuerna a 1 Mano', 'TOP SET', 1, 6, 8, 180, 15.00, 'Por brazo'),
('2026-06-22', 1, 'Torso A - Fuerza', 'Volumen', 4, 'Press de Banca con Barra', 'Tradicional', 2, 8, 12, 90, 36.00, NULL),
('2026-06-22', 1, 'Torso A - Fuerza', 'Volumen', 5, 'Jalon al Pecho Agarre Amplio', 'AMRAP', 1, NULL, NULL, 90, NULL, 'Ultima serie al fallo'),
('2026-06-22', 2, 'Pierna A - Fuerza', 'Fuerza maxima', 1, 'Sentadilla Libre con Barra', 'Top Set', 1, 5, 8, 180, NULL, NULL),
('2026-06-22', 2, 'Pierna A - Fuerza', 'Fuerza maxima', 2, 'Peso Muerto Rumano con Mancuernas', 'Tradicional', 3, 10, 12, 90, NULL, NULL),
('2026-06-22', 2, 'Pierna A - Fuerza', 'Volumen', 3, 'Prensa de Piernas 45 grados', 'Tradicional + AMRAP', 3, 10, 15, 90, NULL, NULL),
('2026-06-22', 2, 'Pierna A - Fuerza', 'Aislamiento', 4, 'Extensiones de Cuadriceps (Maquina)', 'Rest-Pause', 2, 12, 15, 60, NULL, NULL),
('2026-06-22', 5, 'Torso Bombeo', 'Fuerza maxima', 1, 'Press Arnold con Mancuernas', 'TOP SET', 1, 6, 8, 180, NULL, 'Registrar top set'),
('2026-06-22', 5, 'Torso Bombeo', 'Fuerza maxima', 2, 'Press Arnold con Mancuernas', 'Back-off', 2, 10, 12, 180, NULL, '-20%'),
('2026-06-22', 5, 'Torso Bombeo', 'Volumen', 3, 'Remo en Polea Baja Agarre Neutro', 'AMRAP', 3, 10, 12, 90, NULL, NULL),
('2026-06-22', 5, 'Torso Bombeo', 'Bombeo', 4, 'Face Pull Polea Alta', 'Tradicional', 3, 15, 15, 60, NULL, NULL),
('2026-06-22', 6, 'Pierna Bombeo', 'Fuerza maxima', 1, 'Hip Thrust con Barra', 'TOP SET', 1, 6, 8, 180, NULL, NULL),
('2026-06-22', 6, 'Pierna Bombeo', 'Fuerza maxima', 2, 'Peso Muerto Rumano con Barra', 'TOP SET', 1, 5, 8, 180, NULL, NULL),
('2026-06-22', 6, 'Pierna Bombeo', 'Volumen', 3, 'Prensa de Piernas 45 grados', 'Drop Set', 3, 10, 15, 90, NULL, NULL),
('2026-06-22', 6, 'Pierna Bombeo', 'Bombeo', 4, 'Curl de Isquios Tumbado (Maquina)', 'Drop Set', 2, 12, 15, 60, NULL, NULL),
('2026-06-22', 7, 'Cardio LISS + Core', 'Cardio', 1, 'Eliptica', 'Zona 2', 1, 35, 45, NULL, NULL, 'Minutos en lugar de repeticiones'),
('2026-06-22', 7, 'Cardio LISS + Core', 'Core', 2, 'Plancha Frontal', 'Tradicional', 3, NULL, NULL, 60, NULL, 'Al fallo');

-- ── Tablas que los endpoints CREAN SOLOS la primera vez (no hace falta ejecutar
-- esto a mano; se deja aqui como referencia del esquema) ─────────────────────
-- Encuesta de la sesion (feedback_tabla.php)
CREATE TABLE IF NOT EXISTS feedback_sesion (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  fecha DATE NOT NULL,
  tipo VARCHAR(16) NOT NULL,            -- 'musculo' | 'ejercicio'
  clave VARCHAR(160) NOT NULL,          -- id del musculo o nombre del ejercicio
  bombeo TINYINT UNSIGNED NULL,         -- 1 poco | 2 bueno | 3 brutal
  carga TINYINT UNSIGNED NULL,          -- 1 facil | 2 justa | 3 demasiado
  agujetas TINYINT UNSIGNED NULL,       -- 1 nada | 2 sanaron justo | 3 aun duelen
  dolor TINYINT UNSIGNED NULL,          -- 1 = molestia articular
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_feedback (fecha, tipo, clave),
  INDEX idx_feedback_fecha (fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Suscripciones a avisos push (push_tabla.php)
CREATE TABLE IF NOT EXISTS push_suscripciones (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  endpoint VARCHAR(500) NOT NULL,
  endpoint_hash CHAR(64) NOT NULL,
  p256dh VARCHAR(200) NOT NULL,
  auth VARCHAR(100) NOT NULL,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_push_endpoint (endpoint_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- "Usar siempre" de la app (preferencias_tabla.php)
CREATE TABLE IF NOT EXISTS preferencia_ejercicio (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  original VARCHAR(160) NOT NULL,
  reemplazo VARCHAR(160) NOT NULL,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_preferencia_original (original)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
-- feedback_sesion tambien guarda tipo='dia' (clave energia | sueno, valor en `carga`)

-- Nutricion (nutricion_tabla.php): proteina del dia que registra la app y la
-- meta (rango de proteina y kcal) que sube el motor.
CREATE TABLE IF NOT EXISTS nutricion_dia (
  fecha DATE NOT NULL PRIMARY KEY,
  proteina_g DECIMAL(6,1) NOT NULL DEFAULT 0,
  porciones VARCHAR(2000) NOT NULL DEFAULT '{}',
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS nutricion_meta (
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  proteina_min SMALLINT UNSIGNED NOT NULL,
  proteina_max SMALLINT UNSIGNED NOT NULL,
  kcal SMALLINT UNSIGNED NULL,
  peso DECIMAL(5,1) NULL,
  enfoque VARCHAR(40) NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Menu semanal barato (menu_tabla.php): todo el menu de la semana en JSON
CREATE TABLE IF NOT EXISTS menu_semana (
  semana_inicio DATE NOT NULL PRIMARY KEY,
  datos MEDIUMTEXT NOT NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Peso corporal (peso_tabla.php): un pesaje por dia (la app o el dashboard).
-- La cintura es opcional (1-2 veces por semana); re-pesarse sin cintura la conserva.
CREATE TABLE IF NOT EXISTS peso_corporal (
  fecha DATE NOT NULL PRIMARY KEY,
  peso DECIMAL(5,1) NOT NULL,
  cintura DECIMAL(5,1) NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- "No me gusta" del menu (recetas o alimentos). (auto: api/no_me_gusta_tabla.php)
CREATE TABLE IF NOT EXISTS menu_no_me_gusta (
  tipo VARCHAR(10) NOT NULL,
  id VARCHAR(60) NOT NULL,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (tipo, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Favoritos del menu (recetas que quieres repetir). (auto: api/favoritos_tabla.php)
CREATE TABLE IF NOT EXISTS menu_favoritos (
  id VARCHAR(60) NOT NULL PRIMARY KEY,
  creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Check-in semanal de nutricion (checkin_tabla.php): la evaluacion que sube el
-- motor y el ajuste de kcal pedido desde la app (el motor lo aplica y lo limpia).
CREATE TABLE IF NOT EXISTS nutricion_checkin (
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  evaluacion MEDIUMTEXT NULL,
  aplicar_delta SMALLINT NULL,
  aplicar_pedido TIMESTAMP NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Datos del reloj (Amazfit -> Zepp -> Apple Salud), ya resumidos por dia en el
-- telefono (app/src/app/salud.ts). (auto: api/reloj_tabla.php)
CREATE TABLE IF NOT EXISTS reloj_dias (
  fecha DATE NOT NULL PRIMARY KEY,
  sueno_min SMALLINT UNSIGNED NULL,
  pulso_noche TINYINT UNSIGNED NULL,
  pulso_reposo TINYINT UNSIGNED NULL,
  hrv DECIMAL(5,1) NULL,
  pasos MEDIUMINT UNSIGNED NULL,
  peso DECIMAL(5,1) NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS reloj_entrenos (
  inicio DATETIME NOT NULL,
  tipo VARCHAR(60) NOT NULL,
  fin DATETIME NOT NULL,
  minutos DECIMAL(5,1) NOT NULL,
  pulso_prom TINYINT UNSIGNED NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (inicio, tipo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- La config del motor (config_usuario.json) para correrlo sin VM: GitHub
-- Actions la baja y la sube (python-engine/config_nube.py). (auto: api/config_motor_tabla.php)
CREATE TABLE IF NOT EXISTS config_motor (
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  config MEDIUMTEXT NOT NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Reacomodo semanal de dias ("Mi semana" en GymTracker -> Nutri y recordatorio.py). (auto: api/horario_tabla.php)
CREATE TABLE IF NOT EXISTS horario_semana (
  semana_inicio DATE NOT NULL PRIMARY KEY,
  orden VARCHAR(64) NOT NULL,
  actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Accesorios que cambiaron de sesion al mover un dia: como los puso el motor (api/ajustes_plan.php).
CREATE TABLE IF NOT EXISTS plan_ajuste (
  plan_id INT UNSIGNED NOT NULL PRIMARY KEY,
  semana_inicio DATE NOT NULL,
  dia_semana TINYINT UNSIGNED NOT NULL,
  nombre_dia VARCHAR(80) NOT NULL,
  orden INT UNSIGNED NOT NULL,
  notas VARCHAR(255) NULL,
  INDEX idx_ajuste_semana (semana_inicio),
  CONSTRAINT fk_ajuste_plan FOREIGN KEY (plan_id) REFERENCES plan_rutina(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
