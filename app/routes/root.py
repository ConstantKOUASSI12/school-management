"""Point d'entrée de l'API : décrit les ressources disponibles."""
from flask import Blueprint, current_app, jsonify, url_for

root_bp = Blueprint("root", __name__)

IGNORED_METHODS = {"HEAD", "OPTIONS"}


def _list_endpoints() -> list:
    """Liste les routes réellement déclarées (toujours à jour avec le code)."""
    methods_by_path = {}
    for rule in current_app.url_map.iter_rules():
        if rule.endpoint in ("static", "root.index"):
            continue
        methods_by_path.setdefault(rule.rule, set()).update(rule.methods - IGNORED_METHODS)
    return [
        {"path": path, "methods": sorted(methods)}
        for path, methods in sorted(methods_by_path.items())
    ]


@root_bp.get("/")
def index():
    return jsonify(
        {
            "name": "School Management API",
            "links": {
                "schools": url_for("schools.list_schools"),
                "documentation": url_for("docs.swagger_ui"),
                "openapi": url_for("docs.openapi_spec"),
            },
            "endpoints": _list_endpoints(),
        }
    )
