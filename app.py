"""Сервис ремонта техники — учебная ИС (ПМ.05).

Запуск:  pip install flask  →  python app.py  →  http://127.0.0.1:5000
Админ по умолчанию: логин admin, пароль admin123 (создаётся при первом запуске).
"""
import os
import re
import sqlite3
from datetime import date
from functools import wraps

from flask import (Flask, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "repair.db")
PER_PAGE = 5

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")


# ---------- база данных ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    with open(os.path.join(BASE_DIR, "schema.sql"), encoding="utf-8") as f:
        db.executescript(f.read())
    if not db.execute("SELECT 1 FROM users WHERE login='admin'").fetchone():
        db.execute(
            "INSERT INTO users (login, password_hash, fio, phone, email, role) "
            "VALUES (?,?,?,?,?, 'admin')",
            ("admin", generate_password_hash("admin123"), "Администратор сервиса",
             "+7 (900) 000-00-00", "admin@repair.local"))
    db.commit()
    db.close()


# ---------- доступ ----------
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Сначала войдите в систему", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Доступ только для администратора", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ---------- валидация ----------
LOGIN_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
FIO_RE = re.compile(r"^[А-ЯЁа-яё\- ]{5,150}$")
PHONE_RE = re.compile(r"^\+7 ?\(?\d{3}\)? ?\d{3}-?\d{2}-?\d{2}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(form):
    errors = {}
    if not LOGIN_RE.match(form["login"]):
        errors["login"] = "Логин: 3–30 латинских букв, цифр или _"
    elif get_db().execute("SELECT 1 FROM users WHERE login=?", (form["login"],)).fetchone():
        errors["login"] = "Такой логин уже занят"
    if len(form["password"]) < 6:
        errors["password"] = "Пароль: не короче 6 символов"
    if not FIO_RE.match(form["fio"]) or len(form["fio"].split()) < 2:
        errors["fio"] = "ФИО: кириллица, минимум фамилия и имя"
    if not PHONE_RE.match(form["phone"]):
        errors["phone"] = "Телефон в формате +7 (900) 123-45-67"
    if not EMAIL_RE.match(form["email"]):
        errors["email"] = "Некорректный email"
    return errors


# ---------- страницы ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = {k: "" for k in ("login", "password", "fio", "phone", "email")}
    errors = {}
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in form}
        errors = validate_registration(form)
        if not errors:
            db = get_db()
            db.execute(
                "INSERT INTO users (login, password_hash, fio, phone, email) VALUES (?,?,?,?,?)",
                (form["login"], generate_password_hash(form["password"]),
                 form["fio"], form["phone"], form["email"]))
            db.commit()
            flash("Регистрация прошла успешно. Войдите в систему", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form, errors=errors)


@app.route("/api/check-login")
def check_login():
    """AJAX-проверка уникальности логина при регистрации."""
    login_value = request.args.get("login", "").strip()
    busy = bool(get_db().execute("SELECT 1 FROM users WHERE login=?", (login_value,)).fetchone())
    return jsonify(available=not busy)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    login_value = ""
    if request.method == "POST":
        login_value = request.form.get("login", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE login=?", (login_value,)).fetchone()
        if not login_value or not password:
            error = "Введите логин и пароль"
        elif user is None or not check_password_hash(user["password_hash"], password):
            error = "Неверный логин или пароль"
        else:
            session.clear()
            session.update(user_id=user["id"], role=user["role"], fio=user["fio"])
            parts = user["fio"].split()
            name = parts[1] if user["role"] == "user" and len(parts) > 1 else user["fio"]
            flash(f"Добро пожаловать, {name}!", "success")
            return redirect(url_for("admin" if user["role"] == "admin" else "cabinet"))
    return render_template("login.html", error=error, login_value=login_value)


@app.route("/logout")
def logout():
    session.clear()
    flash("Вы вышли из системы", "success")
    return redirect(url_for("index"))


@app.route("/cabinet", methods=["GET", "POST"])
@login_required
def cabinet():
    db = get_db()
    errors = {}
    if request.method == "POST":
        f = request.form
        if not f.get("device_type_id"):
            errors["device_type_id"] = "Выберите тип устройства"
        if len(f.get("model", "").strip()) < 2:
            errors["model"] = "Укажите модель"
        if len(f.get("problem", "").strip()) < 10:
            errors["problem"] = "Опишите неисправность (от 10 символов)"
        if not f.get("visit_date") or f.get("visit_date") < date.today().isoformat():
            errors["visit_date"] = "Дата не может быть в прошлом"
        if f.get("payment") not in ("cash", "card"):
            errors["payment"] = "Выберите способ оплаты"
        if not errors:
            db.execute(
                "INSERT INTO requests (user_id, device_type_id, model, problem, visit_date, payment) "
                "VALUES (?,?,?,?,?,?)",
                (session["user_id"], f["device_type_id"], f["model"].strip(),
                 f["problem"].strip(), f["visit_date"], f["payment"]))
            db.commit()
            flash("Заявка создана", "success")
            return redirect(url_for("cabinet"))
    rows = db.execute(
        "SELECT r.*, d.name AS device, s.name AS status, s.id AS sid FROM requests r "
        "JOIN device_types d ON d.id=r.device_type_id JOIN statuses s ON s.id=r.status_id "
        "WHERE r.user_id=? ORDER BY r.created_at DESC, r.id DESC", (session["user_id"],)).fetchall()
    devices = db.execute("SELECT * FROM device_types ORDER BY id").fetchall()
    return render_template("cabinet.html", rows=rows, devices=devices, errors=errors,
                           form=request.form, today=date.today().isoformat())


@app.route("/admin")
@admin_required
def admin():
    db = get_db()
    status = request.args.get("status", "")
    q = request.args.get("q", "").strip()
    page = max(int(request.args.get("page", 1) or 1), 1)
    where, params = [], []
    if status:
        where.append("r.status_id=?")
        params.append(status)
    if q:
        where.append("(u.fio LIKE ? OR r.model LIKE ?)")
        params += [f"%{q}%", f"%{q}%"]
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    total = db.execute(f"SELECT COUNT(*) FROM requests r JOIN users u ON u.id=r.user_id {where_sql}",
                       params).fetchone()[0]
    pages = max((total + PER_PAGE - 1) // PER_PAGE, 1)
    page = min(page, pages)
    rows = db.execute(
        "SELECT r.*, u.fio, u.phone, d.name AS device, s.name AS status, s.id AS sid "
        "FROM requests r JOIN users u ON u.id=r.user_id "
        "JOIN device_types d ON d.id=r.device_type_id JOIN statuses s ON s.id=r.status_id "
        f"{where_sql} ORDER BY r.id DESC LIMIT ? OFFSET ?",
        params + [PER_PAGE, (page - 1) * PER_PAGE]).fetchall()
    statuses = db.execute("SELECT * FROM statuses ORDER BY id").fetchall()
    counts = {r["status_id"]: r["c"] for r in db.execute(
        "SELECT status_id, COUNT(*) c FROM requests GROUP BY status_id")}
    return render_template("admin.html", rows=rows, statuses=statuses, status=status, q=q,
                           page=page, pages=pages, total=total, counts=counts)


@app.route("/admin/status/<int:req_id>", methods=["POST"])
@admin_required
def change_status(req_id):
    db = get_db()
    status_id = request.form.get("status_id", type=int)
    if not db.execute("SELECT 1 FROM statuses WHERE id=?", (status_id,)).fetchone():
        flash("Неизвестный статус", "error")
    else:
        db.execute("UPDATE requests SET status_id=? WHERE id=?", (status_id, req_id))
        db.commit()
        flash(f"Статус заявки №{req_id} изменён", "success")
    return redirect(request.referrer or url_for("admin"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
