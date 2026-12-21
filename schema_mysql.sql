-- Схема БД «Сервис ремонта техники» для MySQL 8
CREATE DATABASE IF NOT EXISTS repair_service CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE repair_service;

CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    login         VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    fio           VARCHAR(150) NOT NULL,
    phone         VARCHAR(20)  NOT NULL,
    email         VARCHAR(100) NOT NULL,
    role          ENUM('user','admin') NOT NULL DEFAULT 'user',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE device_types (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE statuses (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE requests (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL,
    device_type_id INT NOT NULL,
    status_id      INT NOT NULL DEFAULT 1,
    model          VARCHAR(100) NOT NULL,
    problem        TEXT NOT NULL,
    visit_date     DATE NOT NULL,
    payment        ENUM('cash','card') NOT NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)        REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (device_type_id) REFERENCES device_types(id),
    FOREIGN KEY (status_id)      REFERENCES statuses(id),
    INDEX idx_requests_user (user_id),
    INDEX idx_requests_status (status_id)
);

INSERT INTO statuses (id, name) VALUES (1,'Новая'),(2,'В работе'),(3,'Готово'),(4,'Отменена');
INSERT INTO device_types (id, name) VALUES (1,'Смартфон'),(2,'Ноутбук'),(3,'Планшет'),(4,'Компьютер'),(5,'Бытовая техника');
