"""Utilitaires partagés par les routes."""
from flask import request

from app.errors import BadRequestError, UnsupportedMediaTypeError


def get_json_body() -> dict:
    """Renvoie le corps JSON de la requête, ou lève une erreur 400/415."""
    if not request.is_json:
        raise UnsupportedMediaTypeError("Content-Type must be 'application/json'.")
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise BadRequestError("Request body must be a valid JSON object.")
    return body
