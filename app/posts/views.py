from flask import flash, redirect, render_template, request, url_for

from app import db

from . import post_bp
from .forms import DeletePostForm, PostForm
from .models import Post, Tag


def get_selected_tags(tag_ids):
    if not tag_ids:
        return []

    return db.session.scalars(
        db.select(Tag).where(Tag.id.in_(tag_ids))
    ).all()


@post_bp.get("")
def all_posts():
    query = (
        db.select(Post)
        .where(Post.is_active.is_(True))
        .order_by(Post.posted.desc(), Post.id.desc())
    )
    posts = db.session.scalars(query).all()

    return render_template("posts/all_posts.html", title="Публікації", posts=posts)


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()

    if form.validate_on_submit():
        post = Post(
            title=form.title.data.strip(),
            content=form.content.data,
            category=form.category.data,
            is_active=form.enabled.data,
            user_id=form.author_id.data,
            tags=get_selected_tags(form.tags.data),
        )

        if form.publish_date.data is not None:
            post.posted = form.publish_date.data

        db.session.add(post)
        db.session.commit()

        flash("Пост успішно додано.", "success")
        return redirect(url_for("posts.all_posts"), code=303)

    if request.method == "POST":
        flash("Перевірте поля форми.", "danger")

    return render_template("posts/add_post.html", title="Додати пост", form=form)


@post_bp.get("/<int:post_id>")
def detail_post(post_id):
    post = db.get_or_404(Post, post_id)

    return render_template(
        "posts/detail_post.html",
        title=post.title,
        post=post,
    )


@post_bp.route("/<int:post_id>/update", methods=["GET", "POST"])
def update_post(post_id):
    post = db.get_or_404(Post, post_id)

    if request.method == "GET":
        form = PostForm(data={
            "title": post.title,
            "content": post.content,
            "category": post.category,
            "enabled": post.is_active,
            "publish_date": post.posted,
            "author_id": post.user_id,
            "tags": [tag.id for tag in post.tags],
        })
    else:
        form = PostForm()

    if form.validate_on_submit():
        post.title = form.title.data.strip()
        post.content = form.content.data
        post.category = form.category.data
        post.is_active = form.enabled.data
        post.user_id = form.author_id.data
        post.tags = get_selected_tags(form.tags.data)

        if form.publish_date.data is not None:
            post.posted = form.publish_date.data

        db.session.commit()
        flash("Пост успішно оновлено.", "success")
        return redirect(url_for("posts.detail_post", post_id=post.id), code=303)

    if request.method == "POST":
        flash("Перевірте поля форми.", "danger")

    return render_template(
        "posts/add_post.html",
        title="Редагувати пост",
        form=form,
    )


@post_bp.route("/<int:post_id>/delete", methods=["GET", "POST"])
def delete_post(post_id):
    post = db.get_or_404(Post, post_id)
    form = DeletePostForm()

    if form.validate_on_submit():
        db.session.delete(post)
        db.session.commit()
        flash("Пост видалено.", "success")
        return redirect(url_for("posts.all_posts"), code=303)

    if request.method == "POST":
        flash("Не вдалося підтвердити видалення. Спробуйте ще раз.", "danger")

    return render_template(
        "posts/delete_confirm.html",
        title="Видалити пост",
        post=post,
        form=form,
    )