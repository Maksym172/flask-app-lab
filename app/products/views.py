from flask import abort, render_template
from tinydb import Query

from . import product_bp
from .storage import open_products


@product_bp.route("/")
def product_list():
    with open_products() as table:
        products = table.all()

    return render_template(
        "products/products.html", title="Товари", products=products
    )


@product_bp.route("/<int:product_id>")
def product_detail(product_id):
    with open_products() as table:
        product = table.get(Query().id == product_id)

    if product is None:
        abort(404)

    return render_template(
        "products/detail_product.html", title=product["name"], product=product
    )