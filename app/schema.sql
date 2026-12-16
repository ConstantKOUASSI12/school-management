-- Schéma de la base SQLite (idempotent : exécuté à chaque démarrage).

CREATE TABLE IF NOT EXISTS schools (
    id   TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    id         TEXT PRIMARY KEY,
    school_id  TEXT NOT NULL REFERENCES schools (id) ON DELETE CASCADE,
    first_name TEXT NOT NULL,
    last_name  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_students_school_id ON students (school_id);

-- Une ligne par étudiant et par jour (0 = lundi ... 6 = dimanche).
-- arrival et departure sont au format HH:MM, ou tous deux NULL (pas de cours ce jour-là).
CREATE TABLE IF NOT EXISTS schedules (
    student_id TEXT    NOT NULL REFERENCES students (id) ON DELETE CASCADE,
    day_index  INTEGER NOT NULL CHECK (day_index BETWEEN 0 AND 6),
    arrival    TEXT,
    departure  TEXT,
    PRIMARY KEY (student_id, day_index),
    CHECK ((arrival IS NULL) = (departure IS NULL)),
    CHECK (arrival IS NULL OR arrival < departure)
);
