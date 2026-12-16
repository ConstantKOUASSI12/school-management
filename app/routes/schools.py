"""Endpoints de la ressource /school."""
from flask import Blueprint, jsonify, url_for

from app.container import get_container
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
    schools = get_container().school_service.list()
    return jsonify({"count": len(schools), "schools": [s.to_dict() for s in schools]})


@schools_bp.get("/<school_id>")
def get_school(school_id: str):
    return jsonify(get_container().school_service.get(school_id).to_dict())
