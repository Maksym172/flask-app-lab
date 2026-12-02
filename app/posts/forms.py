from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок",
        validators=[
            DataRequired(message="Введіть заголовок."),
            Length(max=150, message="Заголовок має містити до 150 символів."),
        ],
    )

    content = TextAreaField(
        "Текст поста",
        validators=[DataRequired(message="Введіть текст поста.")],
        render_kw={"rows": 6},
    )

    enabled = BooleanField("Показувати пост у списку", default=True)

    publish_date = DateTimeLocalField(
        "Дата й час публікації",
        format=["%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"],
        validators=[Optional()],
    )

    category = SelectField(
        "Категорія",
        choices=[
            ("news", "Новина"),
            ("publication", "Публікація"),
            ("tech", "Технології"),
            ("other", "Інше"),
        ],
        default="other",
        validators=[DataRequired(message="Оберіть категорію.")],
    )

    submit = SubmitField("Зберегти")


class DeletePostForm(FlaskForm):
    submit = SubmitField("Підтвердити видалення")