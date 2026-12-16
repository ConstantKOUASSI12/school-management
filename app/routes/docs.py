"""Documentation de l'API : spécification OpenAPI et interface Swagger UI."""
from flask import Blueprint, jsonify, url_for

from app.docs.openapi import build_openapi_spec

docs_bp = Blueprint("docs", __name__)

SWAGGER_UI_VERSION = "5.17.14"
SWAGGER_UI_CDN = f"https://cdn.jsdelivr.net/npm/swagger-ui-dist@{SWAGGER_UI_VERSION}"

SWAGGER_UI_PAGE = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>School Management API - Swagger UI</title>
  <link rel="stylesheet" href="{cdn}/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="{cdn}/swagger-ui-bundle.js"></script>
  <script>
    window.ui = SwaggerUIBundle({{ url: "{spec_url}", dom_id: "#swagger-ui" }});
  </script>
</body>
</html>
"""


@docs_bp.get("/openapi.json")
def openapi_spec():
    return jsonify(build_openapi_spec())


@docs_bp.get("/docs")
def swagger_ui():
    page = SWAGGER_UI_PAGE.format(cdn=SWAGGER_UI_CDN, spec_url=url_for("docs.openapi_spec"))
    return page, 200, {"Content-Type": "text/html; charset=utf-8"}
