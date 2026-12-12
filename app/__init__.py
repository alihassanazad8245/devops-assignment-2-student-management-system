"""Student Management System - application factory."""
import os

from flask import Flask, render_template

from . import db

APP_VERSION = "1.0.0"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-me"),
        DATABASE=os.environ.get(
            "DATABASE_PATH", os.path.join(app.instance_path, "students.db")
        ),
        APP_VERSION=APP_VERSION,
    )
    if test_config:
        app.config.update(test_config)

    db_folder = os.path.dirname(app.config["DATABASE"]) or "."
    os.makedirs(db_folder, exist_ok=True)

    db.init_app(app)
    with app.app_context():
        db.init_db()

    from . import routes

    app.register_blueprint(routes.bp)

    @app.context_processor
    def inject_version():
        return {"app_version": app.config["APP_VERSION"]}

    @app.errorhandler(404)
    def page_not_found(_error):
        return render_template("404.html"), 404

    return app
