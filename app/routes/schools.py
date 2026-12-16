"""Endpoints de la ressource /school."""
from flask import Blueprint, jsonify, url_for

from app.container import get_container
from app.routes.pagination import get_filters, get_page_request, paginated_body
from app.routes.utils import get_json_body

schools_bp = Blueprint("schools", __name__, url_prefix="/school")


@schools_bp.post("")
def create_school():
    school = get_container().school_service.create(get_json_body())
    response = jsonify(school.to_dict())
    response.status_code = 201
    response.headers["Location"] = url_for("schools.get_school", school_id=school.id)
    return response


@schools_bp.get("")
def list_schools():
    filters = get_filters("name")
    page = get_container().school_service.list(get_page_request(), **filters)
    return jsonify(
        paginated_body(page, "schools", (s.to_dict() for s in page.items), link_args=filters)
    )


@schools_bp.get("/<school_id>")
def get_school(school_id: str):
    return jsonify(get_container().school_service.get(school_id).to_dict())


@schools_bp.route("/<school_id>", methods=["PUT", "PATCH"])
def update_school(school_id: str):
    # L'école n'a qu'un attribut : PUT et PATCH ont le même effet.
    school = get_container().school_service.update(school_id, get_json_body())
    return jsonify(school.to_dict())


@schools_bp.delete("/<school_id>")
def delete_school(school_id: str):
    get_container().school_service.delete(school_id)
    return "", 204
