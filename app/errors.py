"""Exceptions métier et gestionnaires d'erreurs renvoyant du JSON."""
from typing import Any, Optional

from flask import Flask, json, jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """Erreur applicative convertie en réponse JSON."""

    status_code = 400
    code = "bad_request"

    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.details = details

    def to_dict(self) -> dict:
        body = {"error": self.code, "message": self.message}
        if self.details:
            body["details"] = self.details
        return body


class BadRequestError(ApiError):
    status_code = 400
    code = "bad_request"


class UnsupportedMediaTypeError(ApiError):
    status_code = 415
    code = "unsupported_media_type"


class ValidationError(ApiError):
    status_code = 422
    code = "validation_error"


class NotFoundError(ApiError):
    status_code = 404
    code = "not_found"


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        # On repart de la réponse Werkzeug pour conserver ses en-têtes
        # (ex. `Allow` sur une 405) et on remplace seulement le corps par du JSON.
        response = error.get_response()
        response.data = json.dumps(
            {
                "error": (error.name or "error").lower().replace(" ", "_"),
                "message": error.description,
            }
        )
        response.content_type = "application/json"
        return response
