"""Endpoints de la sous-ressource /school/<school_id>/student."""
from flask import Blueprint, jsonify, url_for

from app.container import get_container
from app.routes.pagination import get_filters, get_page_request, paginated_body
from app.routes.utils import get_json_body

students_bp = Blueprint("students", __name__, url_prefix="/school/<school_id>/student")


@students_bp.post("")
def create_student(school_id: str):
    student = get_container().student_service.create(school_id, get_json_body())
    response = jsonify(student.to_dict())
    response.status_code = 201
    response.headers["Location"] = url_for(
        "students.get_student", school_id=school_id, student_id=student.id
    )
    return response


@students_bp.get("")
def list_students(school_id: str):
    filters = get_filters("first_name", "last_name")
    page = get_container().student_service.list(school_id, get_page_request(), filters)
    return jsonify(
        paginated_body(
            page,
            "students",
            (s.to_dict() for s in page.items),
            link_args=filters,
            school_id=school_id,
        )
    )


@students_bp.get("/<student_id>")
def get_student(school_id: str, student_id: str):
    return jsonify(get_container().student_service.get(school_id, student_id).to_dict())


@students_bp.put("/<student_id>")
def replace_student(school_id: str, student_id: str):
    student = get_container().student_service.replace(school_id, student_id, get_json_body())
    return jsonify(student.to_dict())


@students_bp.patch("/<student_id>")
def patch_student(school_id: str, student_id: str):
    student = get_container().student_service.patch(school_id, student_id, get_json_body())
    return jsonify(student.to_dict())


@students_bp.delete("/<student_id>")
def delete_student(school_id: str, student_id: str):
    get_container().student_service.delete(school_id, student_id)
    return "", 204
