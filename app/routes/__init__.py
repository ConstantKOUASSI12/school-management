"""Enregistrement des Blueprints de l'API."""
from flask import Flask

from app.routes.docs import docs_bp
from app.routes.presence import presence_bp
from app.routes.root import root_bp
from app.routes.schools import schools_bp
from app.routes.students import students_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(root_bp)
    app.register_blueprint(schools_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(presence_bp)
    app.register_blueprint(docs_bp)
