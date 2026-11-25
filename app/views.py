from flask import render_template, request

from . import app


@app.route("/")
def resume():
    return render_template("resume.html", title="Моє Резюме")


@app.route("/contacts")
def contacts():
    return render_template("contacts.html", title="Контакти")


@app.route("/homepage")
def home():
    return render_template(
        "homepage.html",
        title="Головна сторінка",
        agent=request.user_agent,
    )