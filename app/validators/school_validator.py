"""Validation des données d'entrée d'une école."""
from app.errors import ValidationError


def validate_school_payload(payload: dict) -> str:
    """Valide le corps de création d'une école et renvoie le nom nettoyé."""
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError(
            "Invalid school payload.",
            {"name": "This field is required and must be a non-empty string."},
        )
    return name.strip()
