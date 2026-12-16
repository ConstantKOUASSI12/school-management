"""Conteneur d'injection de dépendances : relie dépôts et services."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from flask import current_app


@dataclass(frozen=True)
class Container:
    clock: Callable[[], datetime]


def build_container(clock: Callable[[], datetime]) -> Container:
    return Container(clock=clock)


def get_container() -> Container:
    """Renvoie le conteneur de l'application courante."""
    return current_app.extensions["container"]
