-- Схема базы данных «Хранилище результатов исследований» (ПР7)
-- Создание: python -m db.import_json   (или .read sql/schema.sql в SQLite CLI)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS files;
DROP TABLE IF EXISTS researches;
DROP TABLE IF EXISTS authors;
DROP TABLE IF EXISTS categories;

-- Категории (области науки)
CREATE TABLE categories (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);

-- Авторы исследований
CREATE TABLE authors (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    email        TEXT NOT NULL UNIQUE,
    organization TEXT NOT NULL DEFAULT ''
);

-- Исследования: «многие к одному» с categories и authors
CREATE TABLE researches (
    id            INTEGER PRIMARY KEY,
    title         TEXT    NOT NULL,
    category_id   INTEGER NOT NULL REFERENCES categories (id),
    author_id     INTEGER NOT NULL REFERENCES authors (id),
    research_date TEXT    NOT NULL,              -- формат ГГГГ-ММ-ДД
    description   TEXT    NOT NULL DEFAULT ''
);

-- Файлы результатов: «многие к одному» с researches
CREATE TABLE files (
    id          INTEGER PRIMARY KEY,
    research_id INTEGER NOT NULL REFERENCES researches (id),
    name        TEXT    NOT NULL,
    extension   TEXT    NOT NULL,
    size_kb     INTEGER NOT NULL CHECK (size_kb > 0 AND size_kb <= 51200),
    uploaded_at TEXT    NOT NULL,
    is_deleted  INTEGER NOT NULL DEFAULT 0 CHECK (is_deleted IN (0, 1))
);

CREATE INDEX idx_researches_category ON researches (category_id);
CREATE INDEX idx_researches_author ON researches (author_id);
CREATE INDEX idx_files_research ON files (research_id);
