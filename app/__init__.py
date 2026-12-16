"""Application factory de l'API de gestion d'écoles."""
import os
from datetime import datetime
from typing import Callable, Optional

from flask import Flask

from app.container import build_container
from app.errors import register_error_handlers
from app.routes import register_blueprints


def create_app(
    database_path: Optional[str] = None,
    clock: Optional[Callable[[], datetime]] = None,
) -> Flask:
    """Construit et configure l'application Flask.

    :param database_path: fichier SQLite (":memory:" pour une base temporaire).
        Par défaut : variable d'environnement DATABASE_PATH, sinon instance/school.db.
    :param clock: fonction renvoyant l'heure courante (injectable pour les tests).
    """
    app = Flask(__name__)
    app.json.sort_keys = False
    # /school et /school/ désignent la même ressource (doit précéder l'ajout des routes).
    app.url_map.strict_slashes = False

    app.config["DATABASE_PATH"] = (
        database_path
        or os.environ.get("DATABASE_PATH")
        or os.path.join(app.instance_path, "school.db")
    )
    app.extensions["container"] = build_container(
        app.config["DATABASE_PATH"], clock or datetime.now
    )

    register_error_handlers(app)
    register_blueprints(app)
    return app
