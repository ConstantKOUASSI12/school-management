"""Endpoints /school/<school_id>/in et /school/<school_id>/out.

Le calcul se fait à l'heure de réception de la requête. Le paramètre de requête
optionnel `at` (ISO 8601, ex. 2026-12-16T10:30) permet d'interroger un autre instant.
Résultats paginés avec ?page= et ?page_size=.
"""
from datetime import datetime
from typing import Optional

from flask import Blueprint, jsonify, request

from app.container import get_container
from app.errors import BadRequestError
from app.routes.pagination import get_page_request, paginated_body
from app.services.presence_service import PresenceStatus

presence_bp = Blueprint("presence", __name__, url_prefix="/school/<school_id>")


def _requested_moment() -> Optional[datetime]:
    raw = request.args.get("at")
    if raw is None:
        return None
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        raise BadRequestError("Query parameter 'at' must be an ISO 8601 datetime.")


def _presence_response(school_id: str, status: PresenceStatus):
    report = get_container().presence_service.report(
        school_id, status, get_page_request(), _requested_moment()
    )
    at = report.moment.isoformat(timespec="seconds")
    return jsonify(
        paginated_body(
            report.page,
            "students",
            report.student_summaries(),
            # Les liens figent l'instant : toutes les pages décrivent le même moment.
            link_args={"at": at},
            school_id=school_id,
            status=status.value,
            at=at,
        )
    )


@presence_bp.get("/in")
def students_in(school_id: str):
    return _presence_response(school_id, PresenceStatus.IN)


@presence_bp.get("/out")
def students_out(school_id: str):
    return _presence_response(school_id, PresenceStatus.OUT)
