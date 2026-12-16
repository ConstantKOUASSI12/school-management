"""Enregistrement des Blueprints de l'API."""
from flask import Flask

from app.routes.schools import schools_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(schools_bp)
