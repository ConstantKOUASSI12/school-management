"""Conteneur d'injection de dépendances : relie base de données, dépôts et services."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from flask import current_app

from app.database import Database
from app.repositories.school_repository import SchoolRepository
from app.repositories.student_repository import StudentRepository
from app.services.presence_service import PresenceService
from app.services.school_service import SchoolService
from app.services.student_service import StudentService


@dataclass(frozen=True)
class Container:
    database: Database
    school_service: SchoolService
    student_service: StudentService
    presence_service: PresenceService


def build_container(database_path: str, clock: Callable[[], datetime]) -> Container:
    database = Database(database_path)
    database.init_schema()

    school_service = SchoolService(SchoolRepository(database))
    student_service = StudentService(StudentRepository(database), school_service)
    presence_service = PresenceService(student_service, clock)
    return Container(
        database=database,
        school_service=school_service,
        student_service=student_service,
        presence_service=presence_service,
    )


def get_container() -> Container:
    """Renvoie le conteneur de l'application courante."""
    return current_app.extensions["container"]
