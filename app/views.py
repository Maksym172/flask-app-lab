import json
from datetime import datetime
from pathlib import Path

from flask import flash, redirect, render_template, request, url_for

from . import app
from .forms import ContactForm


@app.route("/")
def resume():
    return render_template("resume.html", title="Моє Резюме")


@app.route("/contacts", methods=["GET", "POST"])
@app.route("/contact", methods=["GET", "POST"])
def contacts():
    form = ContactForm()

    if form.validate_on_submit():
        entry = {
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "name": form.name.data.strip(),
            "email": form.email.data.strip(),
            "phone": (form.phone.data or "").strip(),
            "subject": form.subject.data,
            "message": form.message.data,
        }

        log_path = Path(app.instance_path) / "contacts.log"
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            with log_path.open("a", encoding="utf-8") as log_file:
                log_file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            app.logger.exception("Не вдалося записати повідомлення у файл")
            flash("Не вдалося зберегти повідомлення. Спробуйте ще раз.", "danger")
        else:
            flash("Повідомлення успішно надіслано й збережено.", "success")

        return redirect(url_for("contacts"), code=303)

    if request.method == "POST":
        flash("Перевірте поля форми й спробуйте ще раз.", "danger")

    return render_template("contacts.html", title="Контакти", form=form)


@app.route("/homepage")
def home():
    return render_template(
        "homepage.html",
        title="Головна сторінка",
        agent=request.user_agent,
    )