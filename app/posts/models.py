from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Enum, String, Text, true
from sqlalchemy.orm import Mapped, mapped_column

from app import db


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
    author: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Anonymous", server_default="Anonymous"
    )

    def __repr__(self):
        return f"<Post {self.id}: {self.title!r}>"