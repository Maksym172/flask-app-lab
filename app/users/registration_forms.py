from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Regexp,
    ValidationError,
)


class RegistrationForm(FlaskForm):
    username = StringField(
        "Ім’я користувача",
        filters=[lambda value: value.strip() if value else value],
        validators=[
            DataRequired(message="Введіть ім’я користувача."),
            Length(min=3, max=64, message="Ім’я має містити від 3 до 64 символів."),
            Regexp(
                r"^[a-zA-Z0-9_]+$",
                message="Використовуйте латинські літери, цифри або підкреслення.",
            ),
        ],
    )

    email = EmailField(
        "Електронна пошта",
        filters=[lambda value: value.strip().lower() if value else value],
        validators=[
            DataRequired(message="Введіть електронну пошту."),
            Length(max=254, message="Email має містити до 254 символів."),
            Email(message="Введіть коректну адресу електронної пошти."),
        ],
    )

    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Введіть пароль."),
            Length(min=8, message="Пароль має містити щонайменше 8 символів."),
        ],
    )

    confirm_password = PasswordField(
        "Підтвердьте пароль",
        validators=[
            DataRequired(message="Підтвердьте пароль."),
            EqualTo("password", message="Паролі мають збігатися."),
        ],
    )

    submit = SubmitField("Зареєструватися")

    def validate_password(self, field):
        if len(field.data.encode("utf-8")) > 72:
            raise ValidationError("Пароль має містити до 72 байтів.")
