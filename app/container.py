"""Conteneur d'injection de dépendances : relie dépôts et services."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from flask import current_app

from app.repositories.school_repository import SchoolRepository
from app.repositories.student_repository import StudentRepository
from app.services.presence_service import PresenceService
from app.services.school_service import SchoolService
from app.services.student_service import StudentService


@dataclass(frozen=True)
class Container:
    school_service: SchoolService
    student_service: StudentService
    presence_service: PresenceService


def build_container(clock: Callable[[], datetime]) -> Container:
    student_repository = StudentRepository()
    school_service = SchoolService(SchoolRepository(), student_repository)
    student_service = StudentService(student_repository, school_service)
    presence_service = PresenceService(student_service, clock)
    return Container(
        school_service=school_service,
        student_service=student_service,
        presence_service=presence_service,
    )


def get_container() -> Container:
    """Renvoie le conteneur de l'application courante."""
    return current_app.extensions["container"]
