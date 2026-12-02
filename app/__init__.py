import os

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

from .config import CONFIGS


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(config_name=None):
    load_dotenv()

    config_name = config_name or os.environ.get("APP_ENV", "development")
    app = Flask(__name__)
    app.config.from_object(CONFIGS[config_name])

    if not app.testing:
        app.config["SECRET_KEY"] = (
            os.environ.get("SECRET_KEY") or os.environ.get("FLASK_SECRET_KEY")
        )
        app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
            "DATABASE_URL", app.config["SQLALCHEMY_DATABASE_URI"]
        )

    if config_name == "production" and not app.config["SECRET_KEY"]:
        raise RuntimeError("Для режиму production задайте SECRET_KEY.")

    db.init_app(app)
    migrate.init_app(app, db)

    from .posts import post_bp
    from .products import product_bp
    from .users import user_bp
    from .views import register_routes

    register_routes(app)
    app.register_blueprint(user_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(post_bp)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html", title="Сторінку не знайдено"), 404

    return app