import re

from flask import flash, redirect, render_template, request, session, url_for

from . import user_bp


COOKIE_PREFIX = "lab4_"
COOKIE_PATH = "/users"
THEME_COOKIE = "profile_theme"


@user_bp.route("/hi/<string:name>")
def greetings(name):
    age = request.args.get("age", type=int)
    return render_template(
        "users/hi.html",
        title="Привітання",
        name=name.upper(),
        age=age,
    )


@user_bp.route("/admin")
def admin():
    return redirect(
        url_for("users.greetings", name="administrator", age=45)
    )


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == "user1" and password == "lab4pass":
            session["username"] = username
            flash("Ви успішно увійшли.", "success")
            return redirect(url_for("users.profile"))

        flash("Неправильний логін або пароль.", "danger")
        return redirect(url_for("users.login"))

    return render_template("users/login.html", title="Вхід")


@user_bp.route("/profile")
def profile():
    username = session.get("username")

    if username is None:
        flash("Спочатку увійдіть у систему.", "danger")
        return redirect(url_for("users.login"))

    cookies = {
        key.removeprefix(COOKIE_PREFIX): value
        for key, value in request.cookies.items()
        if key.startswith(COOKIE_PREFIX)
    }

    theme = "dark" if request.cookies.get(THEME_COOKIE) == "dark" else "light"

    return render_template(
        "users/profile.html",
        title="Профіль",
        username=username,
        cookies=cookies,
        theme=theme,
    )


@user_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    flash("Ви вийшли із системи.", "success")
    return redirect(url_for("users.login"))


@user_bp.route("/profile/cookies", methods=["POST"])
def manage_cookies():
    if session.get("username") is None:
        flash("Спочатку увійдіть у систему.", "danger")
        return redirect(url_for("users.login"))

    action = request.form.get("action")
    response = redirect(url_for("users.profile"))

    if action == "clear":
        for cookie_name in request.cookies:
            if cookie_name.startswith(COOKIE_PREFIX):
                response.delete_cookie(cookie_name, path=COOKIE_PATH)

        flash("Усі додані cookie видалено.", "success")
        return response

    key = request.form.get("key", "").strip()
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", key):
        flash(
            "Введіть ключ із латинських літер, цифр, дефісів або підкреслень.",
            "danger",
        )
        return response

    cookie_name = COOKIE_PREFIX + key

    if action == "add":
        value = request.form.get("value", "")
        duration = request.form.get("duration", type=int)

        if not value or len(value.encode("utf-8")) > 512:
            flash("Введіть значення довжиною до 512 байтів.", "danger")
            return response

        if duration is None or not 0 < duration <= 2**31 - 1:
            flash("Введіть коректний термін дії в секундах.", "danger")
            return response

        response.set_cookie(
            cookie_name,
            value,
            max_age=duration,
            path=COOKIE_PATH,
            samesite="Lax",
        )
        flash("Cookie збережено.", "success")

    elif action == "delete":
        if cookie_name in request.cookies:
            response.delete_cookie(cookie_name, path=COOKIE_PATH)
            flash("Cookie видалено.", "success")
        else:
            flash("Cookie з таким ключем не знайдено.", "danger")

    return response


@user_bp.route("/profile/theme", methods=["POST"])
def set_theme():
    if session.get("username") is None:
        flash("Спочатку увійдіть у систему.", "danger")
        return redirect(url_for("users.login"))

    theme = request.form.get("theme")
    response = redirect(url_for("users.profile"))

    if theme in ("light", "dark"):
        response.set_cookie(
            THEME_COOKIE,
            theme,
            max_age=30 * 24 * 60 * 60,
            path=COOKIE_PATH,
            samesite="Lax",
        )

    return response