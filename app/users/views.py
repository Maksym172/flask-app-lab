import re

from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError

from app import db

from . import user_bp
from .models import User
from .registration_forms import RegistrationForm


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


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = RegistrationForm()

    if form.validate_on_submit():
        username_taken = db.session.scalar(
            db.select(User.id).where(User.username == form.username.data)
        )
        email_taken = db.session.scalar(
            db.select(User.id).where(User.email == form.email.data)
        )

        if username_taken is not None:
            form.username.errors.append("Це ім’я користувача вже зайняте.")
        if email_taken is not None:
            form.email.errors.append("Ця електронна пошта вже зареєстрована.")

        if not form.errors:
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)

            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash(
                    "Не вдалося зареєструватися. Перевірте, чи вільні ім’я та email.",
                    "danger",
                )
            else:
                flash("Реєстрація успішна. Тепер можна увійти.", "success")
                return redirect(url_for("users.login"), code=303)

    return render_template(
        "users/register.html",
        title="Реєстрація",
        form=form,
    )


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.session.scalar(
            db.select(User).where(User.username == username)
        )

        if user is not None and user.check_password(password):
            session.pop("username", None)
            login_user(user)
            flash("Ви успішно увійшли.", "success")
            return redirect(url_for("users.account"), code=303)

        flash("Неправильний логін або пароль.", "danger")
        return redirect(url_for("users.login"), code=303)

    return render_template("users/login.html", title="Вхід")


@user_bp.get("/account")
@login_required
def account():
    return render_template("users/account.html", title="Акаунт", user=current_user)


@user_bp.get("/list")
@login_required
def user_list():
    users = db.session.scalars(
        db.select(User).order_by(User.username)
    ).all()

    return render_template(
        "users/user_list.html",
        title="Користувачі",
        users=users,
    )


@user_bp.route("/profile")
@login_required
def profile():
    username = current_user.username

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
    logout_user()
    session.pop("username", None)
    flash("Ви вийшли із системи.", "success")
    return redirect(url_for("users.login"))


@user_bp.route("/profile/cookies", methods=["POST"])
@login_required
def manage_cookies():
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
@login_required
def set_theme():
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