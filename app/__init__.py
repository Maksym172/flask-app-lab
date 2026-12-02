import os

from flask import Flask

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")

from . import views
from .users import user_bp
from .products import product_bp

app.register_blueprint(user_bp)
app.register_blueprint(product_bp)