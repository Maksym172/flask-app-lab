from datetime import datetime
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from flask import abort, current_app, flash, redirect, render_template, request, url_for
from tinydb import Query

from . import product_bp
from .forms import DeleteProductForm, ProductForm
from .storage import open_products


def upload_directory():
    return Path(
        current_app.config.get(
            "PRODUCT_UPLOAD_FOLDER",
            Path(product_bp.static_folder) / "uploads",
        )
    )


def save_image(image):
    if not image:
        return ""

    extension = Path(image.filename).suffix.lower()
    filename = f"{uuid4().hex}{extension}"
    directory = upload_directory()
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename

    try:
        image.save(path)
    except OSError:
        remove_image(f"uploads/{filename}")
        raise

    return f"uploads/{filename}"


def remove_image(image_path):
    if image_path and image_path.startswith("uploads/"):
        try:
            (upload_directory() / Path(image_path).name).unlink(missing_ok=True)
        except OSError:
            current_app.logger.exception("Не вдалося видалити зображення товару")


def product_data(form):
    return {
        "name": form.name.data,
        "content": form.content.data,
        "price": str(form.price.data),
        "category": form.category.data,
        "quantity": form.quantity.data,
    }


@product_bp.route("/products/")
@product_bp.route("/product")
def product_list():
    with open_products() as table:
        products = table.all()

    return render_template(
        "products/products.html", title="Товари", products=products
    )


@product_bp.route("/products/<int:product_id>")
@product_bp.route("/product/<int:product_id>")
def product_detail(product_id):
    with open_products() as table:
        product = table.get(Query().id == product_id)

    if product is None:
        abort(404)

    return render_template(
        "products/detail_product.html",
        title=product["name"],
        product=product,
        delete_form=DeleteProductForm(),
    )


@product_bp.route("/product/add", methods=["GET", "POST"])
def product_add():
    form = ProductForm()

    if form.validate_on_submit():
        data = product_data(form)
        image_path = ""

        try:
            image_path = save_image(form.image.data)
            with open_products() as table:
                product_id = max((item["id"] for item in table.all()), default=0) + 1
                table.insert({
                    **data,
                    "id": product_id,
                    "image": image_path,
                    "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                })
        except OSError:
            remove_image(image_path)
            current_app.logger.exception("Не вдалося додати товар")
            flash("Не вдалося зберегти товар.", "danger")
        else:
            flash("Товар додано.", "success")
            return redirect(url_for("products.product_detail", product_id=product_id), code=303)

    elif request.method == "POST":
        flash("Перевірте поля форми.", "danger")

    return render_template(
        "products/product_form.html", title="Додати товар", form=form, product=None
    )


@product_bp.route("/product/<int:product_id>/edit", methods=["GET", "POST"])
def product_edit(product_id):
    with open_products() as table:
        product = table.get(Query().id == product_id)

    if product is None:
        abort(404)

    if request.method == "GET":
        form = ProductForm(data={**product, "price": Decimal(str(product["price"]))})
    else:
        form = ProductForm()

    if form.validate_on_submit():
        data = product_data(form)
        new_image = ""

        try:
            new_image = save_image(form.image.data)
            if new_image:
                data["image"] = new_image

            with open_products() as table:
                updated = table.update(data, Query().id == product_id)
        except OSError:
            remove_image(new_image)
            current_app.logger.exception("Не вдалося оновити товар")
            flash("Не вдалося зберегти зміни.", "danger")
        else:
            if not updated:
                remove_image(new_image)
                abort(404)

            if new_image:
                remove_image(product["image"])

            flash("Товар оновлено.", "success")
            return redirect(url_for("products.product_detail", product_id=product_id), code=303)

    elif request.method == "POST":
        flash("Перевірте поля форми.", "danger")

    return render_template(
        "products/product_form.html", title="Редагувати товар", form=form, product=product
    )


@product_bp.route("/product/<int:product_id>/delete", methods=["POST"])
def product_delete(product_id):
    if not DeleteProductForm().validate_on_submit():
        flash("Не вдалося підтвердити видалення. Спробуйте ще раз.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id), code=303)

    try:
        with open_products() as table:
            product = table.get(Query().id == product_id)
            if product is None:
                abort(404)

            table.remove(doc_ids=[product.doc_id])
    except OSError:
        current_app.logger.exception("Не вдалося видалити товар")
        flash("Не вдалося видалити товар.", "danger")
        return redirect(url_for("products.product_detail", product_id=product_id), code=303)

    remove_image(product["image"])
    flash("Товар видалено.", "success")
    return redirect(url_for("products.product_list"), code=303)