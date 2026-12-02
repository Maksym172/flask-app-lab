from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db
from app.users.models import User


post_tags = db.Table(
    "post_tags",
    db.Column(
        "post_id",
        db.Integer,
        db.ForeignKey("post.id", name="fk_post_tags_post_id_post"),
        primary_key=True,
    ),
    db.Column(
        "tag_id",
        db.Integer,
        db.ForeignKey("tags.id", name="fk_post_tags_tag_id_tags"),
        primary_key=True,
    ),
)


class Post(db.Model):
    __tablename__ = "post"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    posted: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(UTC).replace(tzinfo=None),
        nullable=False,
    )
    category: Mapped[str] = mapped_column(
        Enum(
            "news", "publication", "tech", "other",
            name="post_category",
            create_constraint=True,
            validate_strings=True,
        ),
        default="other",
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", name="fk_post_user_id_users"),
        nullable=True,
    )
    user: Mapped[User | None] = relationship(back_populates="posts")
    tags: Mapped[list["Tag"]] = relationship(
        secondary=post_tags,
        back_populates="posts",
    )

    def __repr__(self):
        return f"<Post {self.id}: {self.title!r}>"


class Tag(db.Model):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    posts: Mapped[list[Post]] = relationship(
        secondary=post_tags,
        back_populates="tags",
    )