-- Tablas de la copia de otra persona en Cloudflare D1 (que es SQLite): las mismas de
-- infinityfree/schema.sql. Se corre en cada publicacion y solo crea lo que falte.

-- AUTOINCREMENT: un id borrado no se vuelve a usar. El telefono puede traer uno viejo
-- (la semana se volvio a subir con la rutina abierta) y apuntaria a otro ejercicio.
CREATE TABLE IF NOT EXISTS plan_rutina (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  semana_inicio TEXT NOT NULL,
  dia_semana INTEGER NOT NULL,                 -- 1 = lunes, 7 = domingo
  nombre_dia TEXT NOT NULL,
  bloque TEXT,
  orden INTEGER NOT NULL DEFAULT 1,
  ejercicio TEXT NOT NULL,
  tecnica TEXT,
  series_objetivo REAL NOT NULL DEFAULT 1,
  reps_min INTEGER,
  reps_max INTEGER,
  descanso_seg INTEGER,
  peso_sugerido REAL,
  notas TEXT,
  activo INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_plan_dia ON plan_rutina (semana_inicio, dia_semana, activo);

CREATE TABLE IF NOT EXISTS registro_series (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  plan_id INTEGER REFERENCES plan_rutina (id) ON DELETE SET NULL,
  fecha_entreno TEXT NOT NULL,
  ejercicio TEXT NOT NULL,
  tecnica TEXT,
  numero_serie INTEGER NOT NULL DEFAULT 1,
  peso_kg REAL NOT NULL DEFAULT 0,
  repeticiones INTEGER NOT NULL DEFAULT 0,
  rpe INTEGER NOT NULL CHECK (rpe BETWEEN 1 AND 10),
  notas TEXT
);
CREATE INDEX IF NOT EXISTS idx_series_fecha ON registro_series (fecha_entreno);
CREATE INDEX IF NOT EXISTS idx_series_plan ON registro_series (plan_id);

-- Accesorios que cambiaron de sesion al mover un dia: como los puso el motor
CREATE TABLE IF NOT EXISTS plan_ajuste (
  plan_id INTEGER PRIMARY KEY REFERENCES plan_rutina (id) ON DELETE CASCADE,
  semana_inicio TEXT NOT NULL,
  dia_semana INTEGER NOT NULL,
  nombre_dia TEXT NOT NULL,
  orden INTEGER NOT NULL,
  notas TEXT
);

CREATE TABLE IF NOT EXISTS horario_semana (
  semana_inicio TEXT PRIMARY KEY,
  orden TEXT NOT NULL,
  actualizado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Encuesta de la sesion. tipo: musculo | ejercicio | dia
CREATE TABLE IF NOT EXISTS feedback_sesion (
  id INTEGER PRIMARY KEY,
  fecha TEXT NOT NULL,
  tipo TEXT NOT NULL,
  clave TEXT NOT NULL,
  bombeo INTEGER,
  carga INTEGER,
  agujetas INTEGER,
  dolor INTEGER,
  UNIQUE (fecha, tipo, clave)
);

CREATE TABLE IF NOT EXISTS preferencia_ejercicio (
  id INTEGER PRIMARY KEY,
  original TEXT NOT NULL UNIQUE COLLATE NOCASE,
  reemplazo TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS push_suscripciones (
  endpoint TEXT PRIMARY KEY,
  p256dh TEXT NOT NULL,
  auth TEXT NOT NULL
);

-- Nutri
CREATE TABLE IF NOT EXISTS nutricion_dia (
  fecha TEXT PRIMARY KEY,
  proteina_g REAL NOT NULL DEFAULT 0,
  porciones TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS nutricion_meta (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  proteina_min INTEGER NOT NULL,
  proteina_max INTEGER NOT NULL,
  kcal INTEGER,
  peso REAL,
  enfoque TEXT,
  actualizado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS nutricion_checkin (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  evaluacion TEXT,
  aplicar_delta INTEGER,
  aplicar_pedido TEXT,
  actualizado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS menu_semana (
  semana_inicio TEXT PRIMARY KEY,
  datos TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS menu_no_me_gusta (
  tipo TEXT NOT NULL,                          -- receta | alimento
  id TEXT NOT NULL,
  creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (tipo, id)
);
CREATE TABLE IF NOT EXISTS menu_favoritos (
  id TEXT PRIMARY KEY,
  creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS peso_corporal (
  fecha TEXT PRIMARY KEY,
  peso REAL NOT NULL,
  cintura REAL
);

-- Reloj (Apple Salud), ya resumido por dia en el telefono
CREATE TABLE IF NOT EXISTS reloj_dias (
  fecha TEXT PRIMARY KEY,
  sueno_min INTEGER,
  pulso_noche INTEGER,
  pulso_reposo INTEGER,
  hrv REAL,
  pasos INTEGER,
  peso REAL
);
CREATE TABLE IF NOT EXISTS reloj_entrenos (
  inicio TEXT NOT NULL,
  tipo TEXT NOT NULL,
  fin TEXT NOT NULL,
  minutos REAL NOT NULL,
  pulso_prom INTEGER,
  PRIMARY KEY (inicio, tipo)
);

-- La config del motor (python-engine/config_nube.py)
CREATE TABLE IF NOT EXISTS config_motor (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  config TEXT NOT NULL,
  actualizado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
