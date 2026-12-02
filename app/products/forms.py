from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileSize
from wtforms import DecimalField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional, ValidationError


def validate_price(form, field):
    price = field.data

    if price is None or not price.is_finite() or price <= 0:
        raise ValidationError("Введіть ціну, більшу за нуль.")

    if price.as_tuple().exponent < -2:
        raise ValidationError("Ціна може мати до двох знаків після коми.")


class ProductForm(FlaskForm):
    name = StringField(
        "Назва товару",
        filters=[lambda value: value.strip() if value else value],
        validators=[
            DataRequired(message="Введіть назву товару."),
            Length(min=3, message="Назва має містити щонайменше 3 символи."),
        ],
    )

    content = TextAreaField(
        "Опис",
        validators=[DataRequired(message="Введіть опис товару.")],
        render_kw={"rows": 5, "cols": 40},
    )

    price = DecimalField(
        "Ціна",
        places=2,
        validators=[
            InputRequired(message="Введіть ціну."),
            validate_price,
        ],
        render_kw={"step": "0.01", "min": "0.01"},
    )

    category = SelectField(
        "Категорія",
        choices=[
            ("", "Оберіть категорію"),
            ("Ноутбуки", "Ноутбуки"),
            ("Смартфони", "Смартфони"),
            ("Комп’ютери", "Комп’ютери"),
            ("Аксесуари", "Аксесуари"),
        ],
        validators=[DataRequired(message="Оберіть категорію.")],
    )

    quantity = IntegerField(
        "Кількість",
        validators=[
            InputRequired(message="Введіть кількість."),
            NumberRange(min=0, message="Кількість не може бути від’ємною."),
        ],
        render_kw={"min": 0},
    )

    image = FileField(
        "Зображення",
        validators=[
            Optional(),
            FileAllowed(["png", "jpg", "jpeg"], "Дозволені формати PNG, JPG і JPEG."),
            FileSize(max_size=2 * 1024 * 1024, message="Максимальний розмір файлу — 2 МБ."),
        ],
    )

    submit = SubmitField("Зберегти")


class DeleteProductForm(FlaskForm):
    submit = SubmitField("Видалити")