"""Заполнение БД демонстрационными данными: python seed_demo.py"""
import sqlite3
from werkzeug.security import generate_password_hash
import app as application

application.init_db()
db = sqlite3.connect(application.DB_PATH)
users = [("kristina", "Шарковская Кристина Эдуардовна", "+7 (912) 345-67-89", "kristina@mail.ru"),
         ("ivan_petrov", "Петров Иван Сергеевич", "+7 (903) 111-22-33", "petrov@yandex.ru"),
         ("anna_s", "Смирнова Анна Олеговна", "+7 (926) 555-44-11", "anna.s@mail.ru")]
for login, fio, phone, email in users:
    db.execute("INSERT OR IGNORE INTO users (login,password_hash,fio,phone,email) VALUES (?,?,?,?,?)",
               (login, generate_password_hash("password1"), fio, phone, email))
ids = {r[0]: r[1] for r in db.execute("SELECT login,id FROM users")}
reqs = [("kristina", 1, 2, "iPhone 13", "Разбит экран после падения, сенсор работает частично", "2026-12-23", "card"),
        ("kristina", 2, 1, "ASUS VivoBook 15", "Сильно греется и шумит вентилятор", "2026-12-25", "cash"),
        ("kristina", 5, 3, "Bosch Serie 4", "Стиральная машина не сливает воду", "2026-12-10", "card"),
        ("ivan_petrov", 4, 1, "Системный блок DEXP", "Не включается, нет реакции на кнопку", "2026-12-24", "cash"),
        ("ivan_petrov", 1, 2, "Xiaomi Redmi Note 12", "Не заряжается, разъём шатается", "2026-12-22", "card"),
        ("anna_s", 3, 1, "iPad 9", "Быстро разряжается батарея", "2026-12-26", "card"),
        ("anna_s", 2, 4, "Lenovo IdeaPad 3", "Залит клавиатурный блок чаем", "2026-12-15", "cash")]
for login, dev, st, model, prob, d, pay in reqs:
    db.execute("INSERT INTO requests (user_id,device_type_id,status_id,model,problem,visit_date,payment) VALUES (?,?,?,?,?,?,?)",
               (ids[login], dev, st, model, prob, d, pay))
db.commit()
print("Демо-данные добавлены. Пользователи: kristina / ivan_petrov / anna_s, пароль password1")
