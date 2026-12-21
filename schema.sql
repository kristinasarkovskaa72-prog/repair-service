-- Схема БД «Сервис ремонта техники» (SQLite; MySQL-версия в schema_mysql.sql)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    login         VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    fio           VARCHAR(150) NOT NULL,
    phone         VARCHAR(20)  NOT NULL,
    email         VARCHAR(100) NOT NULL,
    role          VARCHAR(10)  NOT NULL DEFAULT 'user' CHECK (role IN ('user','admin')),
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS device_types (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS statuses (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS requests (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    device_type_id INTEGER      NOT NULL REFERENCES device_types(id),
    status_id      INTEGER      NOT NULL DEFAULT 1 REFERENCES statuses(id),
    model          VARCHAR(100) NOT NULL,
    problem        TEXT         NOT NULL,
    visit_date     DATE         NOT NULL,
    payment        VARCHAR(10)  NOT NULL CHECK (payment IN ('cash','card')),
    created_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_requests_user   ON requests(user_id);
CREATE INDEX IF NOT EXISTS idx_requests_status ON requests(status_id);

INSERT OR IGNORE INTO statuses (id, name) VALUES
    (1, 'Новая'), (2, 'В работе'), (3, 'Готово'), (4, 'Отменена');

INSERT OR IGNORE INTO device_types (id, name) VALUES
    (1, 'Смартфон'), (2, 'Ноутбук'), (3, 'Планшет'), (4, 'Компьютер'), (5, 'Бытовая техника');
