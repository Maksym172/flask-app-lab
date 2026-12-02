from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional

from app import db
from app.users.models import User

from .models import Tag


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

    author_id = SelectField(
        "Автор",
        coerce=int,
        validators=[DataRequired(message="Оберіть автора.")],
    )

    tags = SelectMultipleField("Теги", coerce=int, render_kw={"size": 3})

    submit = SubmitField("Зберегти")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        authors = db.session.scalars(db.select(User).order_by(User.id)).all()
        self.author_id.choices = [(0, "Оберіть автора")] + [
            (author.id, author.username) for author in authors
        ]

        tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
        self.tags.choices = [(tag.id, tag.name) for tag in tags]


class DeletePostForm(FlaskForm):
    submit = SubmitField("Підтвердити видалення")