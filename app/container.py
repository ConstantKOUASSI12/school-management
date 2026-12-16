"""Conteneur d'injection de dépendances : relie dépôts et services."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from flask import current_app

from app.repositories.school_repository import SchoolRepository
from app.repositories.student_repository import StudentRepository
from app.services.school_service import SchoolService
from app.services.student_service import StudentService


@dataclass(frozen=True)
class Container:
    clock: Callable[[], datetime]
    school_service: SchoolService
    student_service: StudentService


def build_container(clock: Callable[[], datetime]) -> Container:
    school_service = SchoolService(SchoolRepository())
    student_service = StudentService(StudentRepository(), school_service)
    return Container(clock=clock, school_service=school_service, student_service=student_service)


def get_container() -> Container:
    """Renvoie le conteneur de l'application courante."""
    return current_app.extensions["container"]
