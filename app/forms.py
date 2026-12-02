from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional, Regexp


class ContactForm(FlaskForm):
    name = StringField(
        "Ім’я",
        validators=[
            DataRequired(message="Введіть ім’я."),
            Length(min=4, max=10, message="Ім’я має містити від 4 до 10 символів."),
        ],
    )

    email = StringField(
        "Електронна пошта",
        validators=[
            DataRequired(message="Введіть електронну пошту."),
            Email(message="Введіть коректну адресу електронної пошти."),
        ],
    )

    phone = StringField(
        "Телефон",
        validators=[
            Optional(),
            Regexp(r"\+380[0-9]{9}\Z", message="Введіть номер у форматі +380XXXXXXXXX."),
        ],
    )

    subject = SelectField(
        "Тема",
        choices=[
            ("", "Оберіть тему"),
            ("question", "Запитання"),
            ("feedback", "Відгук"),
            ("cooperation", "Співпраця"),
        ],
        validators=[DataRequired(message="Оберіть тему повідомлення.")],
    )

    message = TextAreaField(
        "Повідомлення",
        validators=[
            DataRequired(message="Введіть повідомлення."),
            Length(max=500, message="Повідомлення має містити до 500 символів."),
        ],
    )

    submit = SubmitField("Надіслати")