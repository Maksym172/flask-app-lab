import argparse

from sqlalchemy import event
from sqlalchemy.orm import joinedload, selectinload

from app import create_app, db
from app.posts.models import Post, Tag
from app.users.models import User


TEST_TITLES = tuple(f"Допис для пункту 13 — {number}" for number in range(1, 6))
TAG_NAMES = ("Flask", "SQLAlchemy", "Python")


def prepare_posts():
    authors = [db.session.get(User, user_id) for user_id in (1, 2)]
    if any(author is None for author in authors):
        raise SystemExit("У базі мають бути користувачі з ID 1 і 2.")

    tags = {
        tag.name: tag
        for tag in db.session.scalars(
            db.select(Tag).where(Tag.name.in_(TAG_NAMES))
        ).all()
    }
    if len(tags) != len(TAG_NAMES):
        raise SystemExit("Спочатку додай теги Flask, SQLAlchemy і Python.")

    for index, title in enumerate(TEST_TITLES):
        post = db.session.scalar(db.select(Post).where(Post.title == title))

        if post is None:
            post = Post(title=title, content="Перевірка завантаження зв’язків.")
            db.session.add(post)

        post.user = authors[index % 2]
        post.tags = [tags["Flask"], tags[TAG_NAMES[1 + index % 2]]]

    db.session.commit()
    print("Підготовлено 5 дописів, 2 авторів і 3 теги.")


def measure_queries(mode):
    select_count = 0

    def count_select(conn, cursor, statement, parameters, context, executemany):
        nonlocal select_count
        if statement.lstrip().upper().startswith("SELECT"):
            select_count += 1

    query = (
        db.select(Post)
        .where(Post.title.in_(TEST_TITLES))
        .order_by(Post.id)
    )

    if mode == "optimized":
        query = query.options(joinedload(Post.user), selectinload(Post.tags))

    engine = db.engine
    event.listen(engine, "before_cursor_execute", count_select)
    try:
        posts = db.session.scalars(query).all()
        for post in posts:
            author = post.user.username if post.user else "Anonymous"
            tags = ", ".join(sorted(tag.name for tag in post.tags))
            print(f"{post.title} | {author} | {tags}")
    finally:
        event.remove(engine, "before_cursor_execute", count_select)

    print(f"Режим: {mode} | Дописів: {len(posts)} | SELECT: {select_count}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("prepare", "plain", "optimized"))
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        if args.mode == "prepare":
            prepare_posts()
        else:
            measure_queries(args.mode)