"""Application factory de l'API de gestion d'écoles."""
from datetime import datetime
from typing import Callable, Optional

from flask import Flask

from app.container import build_container
from app.errors import register_error_handlers
from app.routes import register_blueprints


def create_app(clock: Optional[Callable[[], datetime]] = None) -> Flask:
    """Construit et configure l'application Flask.

    :param clock: fonction renvoyant l'heure courante (injectable pour les tests).
    """
    app = Flask(__name__)
    app.json.sort_keys = False
    # /school et /school/ désignent la même ressource (doit précéder l'ajout des routes).
    app.url_map.strict_slashes = False

    app.extensions["container"] = build_container(clock or datetime.now)

    register_error_handlers(app)
    register_blueprints(app)
    return app
