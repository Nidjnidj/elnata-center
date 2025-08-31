from __future__ import annotations
import csv, os, datetime as dt
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash
import requests   # для Telegram

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
BOOKINGS_CSV = DATA_DIR / "bookings.csv"

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET", "dev-secret-el-nata"),
    TEMPLATES_AUTO_RELOAD=True,
)

# ── Бренд-настройки (можно поменять под себя)
BRAND = {
    "short": "El Nata",
    "full": "El Nata — Центр Натальи",
    "tagline": "Пространство без телефонов. Время для себя.",
    "phone": "Nijat Bilir",
    "email": "Nana- Nyama",
    "address": "Nabrana geden gozeller kucesi",
}

# ── Настройки Telegram (заполни токен и chat_id)
TELEGRAM = {
    "enabled": True,  # можно отключить
    "bot_token": os.environ.get("TG_BOT_TOKEN", "PASTE_BOT_TOKEN_HERE"),
    "chat_id":   os.environ.get("TG_CHAT_ID",   "PASTE_CHAT_ID_HERE"),
}


@app.context_processor
def inject_brand():
    return dict(BRAND=BRAND, year=dt.date.today().year)


# ── Уведомление в Telegram
def tg_notify(text: str):
    if not TELEGRAM.get("enabled"):
        return
    token = TELEGRAM.get("bot_token")
    chat_id = TELEGRAM.get("chat_id")
    if not token or not chat_id or "PASTE_" in token or "PASTE_" in chat_id:
        return
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=5)
    except Exception:
        pass


# ── Маршруты
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/program")
def program():
    schedule = [
        ("07:30", "Немая утренняя медитация (без телефонов)"),
        ("08:00", "Йога и дыхательные практики"),
        ("09:00", "Осознанный завтрак"),
        ("10:00", "Индивидуальная терапия / коуч-сессии"),
        ("12:00", "Арт-терапия: рисование/глина"),
        ("13:30", "Лёгкий обед и прогулка в тишине"),
        ("15:00", "Групповая работа / психообучение"),
        ("17:00", "Танцевально-двигательная практика"),
        ("18:30", "Свободное творчество (скетчи, музыка)"),
        ("20:00", "Вечерняя медитация, круг благодарности"),
    ]
    return render_template("program.html", schedule=schedule)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/rules")
def rules():
    return render_template("rules.html")
@app.route("/team")
def team():
    team_members = [
        {
            "name": "Наталья М.",
            "role": "Психолог, арт-терапевт",
            "desc": "Гуманистический подход, работа с тревогой и выгоранием, арт-практики.",
            "photo": "https://placehold.co/240x240?text=NM"
        },
        {
            "name": "Илья К.",
            "role": "Инструктор йоги и дыхательных практик",
            "desc": "Мягкая йога, расслабление и работа с дыханием для снижения напряжения.",
            "photo": "https://placehold.co/240x240?text=IK"
        },
        {
            "name": "Алина Р.",
            "role": "Танцевально-двигательная терапия",
            "desc": "Пластика и импровизация как способ выразить и прожить чувства.",
            "photo": "https://placehold.co/240x240?text=AR"
        },
    ]
    return render_template("team.html", team=team_members)


@app.route("/pricing")
def pricing():
    plans = [
        {
            "title": "День тишины",
            "price": "120 AZN",
            "bullets": [
                "Йога и дыхательные практики",
                "1 индивидуальная мини-сессия",
                "Арт-практика",
                "Вечерняя медитация",
            ],
            "cta": "Записаться на 1 день"
        },
        {
            "title": "3-дневная программа",
            "price": "320 AZN",
            "bullets": [
                "Ежедневные практики тела и дыхания",
                "2 индивидуальные сессии",
                "Группа поддержки",
                "Творческие мастерские",
            ],
            "cta": "Записаться на 3 дня",
            "featured": True
        },
        {
            "title": "Недельный ретрит",
            "price": "700 AZN",
            "bullets": [
                "Глубокое погружение",
                "3 индивидуальные сессии",
                "Полный цикл практик",
                "Личные рекомендации",
            ],
            "cta": "Записаться на неделю"
        },
    ]
    return render_template("pricing.html", plans=plans)


@app.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        start = request.form.get("start", "").strip()
        package = request.form.get("package", "1 день").strip()
        notes = request.form.get("notes", "").strip()

        if not name or not phone or not start:
            flash("Пожалуйста, заполните имя, телефон и дату.", "error")
            return redirect(url_for("booking"))

        is_new = not BOOKINGS_CSV.exists()
        with BOOKINGS_CSV.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(
                    ["timestamp", "name", "phone", "email", "start", "package", "notes"]
                )
            writer.writerow(
                [dt.datetime.now().isoformat(), name, phone, email, start, package, notes]
            )

        # ── Уведомление в Telegram
        tg_notify(
            f"Новая заявка в El Nata / Центр Натальи:\n"
            f"Имя: {name}\nТелефон: {phone}\nEmail: {email or '-'}\n"
            f"Дата начала: {start}\nПакет: {package}\nКомментарий: {notes or '-'}"
        )

        flash("Заявка отправлена. Мы свяжемся с вами в ближайшее время.", "ok")
        return redirect(url_for("success"))

    return render_template("booking.html")


@app.route("/success")
def success():
    return render_template("success.html")


@app.route("/health")
def health():
    return {"status": "ok", "time": dt.datetime.utcnow().isoformat()}


if __name__ == "__main__":
    app.run(debug=True)
