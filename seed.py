"""Peuple la base avec des écoles et des étudiants de démonstration.

Usage :
    python seed.py            # ajoute les données (refuse si elles sont déjà présentes)
    python seed.py --reset    # vide la base puis la peuple

Les données passent par les services de l'API : elles sont validées comme une requête HTTP.
Le tirage est déterministe (graine fixe) : deux exécutions donnent les mêmes données.
"""
import argparse
import random
from typing import Callable, Dict, List, Optional

from app import create_app
from app.container import Container
from app.models.student import WEEKDAYS
from app.pagination import MAX_PAGE_SIZE, PageRequest

SEED = 2026

# Écoles fictives et nombre d'étudiants de chacune (assez pour voir plusieurs pages).
SCHOOLS = {
    "Lycée Les Flamboyants": 48,
    "Collège Sainte-Marie des Lagunes": 37,
    "Groupe Scolaire Les Palmiers": 23,
    "Institut Horizon": 12,
    "Lycée Technique du Plateau": 5,
}

FIRST_NAMES = [
    "Aya", "Kouadio", "Awa", "Yao", "Adjoua", "Koffi", "Aminata", "Moussa", "Fatou", "Ibrahim",
    "Mariam", "Serge", "Christelle", "Jean", "Marie", "Paul", "Ange", "Grâce", "Didier",
    "Salimata", "Konan", "Affoué", "Seydou", "Rokia", "Hervé", "Prisca", "Lamine", "Nadège",
]
LAST_NAMES = [
    "Kouassi", "Koné", "Traoré", "Ouattara", "Bamba", "Coulibaly", "Yao", "N'Guessan", "Konan",
    "Diabaté", "Touré", "Kouamé", "Diallo", "Bakayoko", "Fofana", "Aka", "Gnagne", "Assi",
]

Day = Dict[str, Optional[str]]


def _day(day: str, arrival: Optional[str], departure: Optional[str]) -> Day:
    return {"day": day, "arrival": arrival, "departure": departure}


def full_day(rng: random.Random) -> List[Day]:
    """Lundi-vendredi en journée, mercredi matin seulement, week-end libre."""
    return [
        _day(d, "07:30", "12:00" if d == "wednesday" else "17:00") if i < 5 else _day(d, None, None)
        for i, d in enumerate(WEEKDAYS)
    ]


def mornings(rng: random.Random) -> List[Day]:
    """Lundi-samedi le matin, dimanche libre."""
    return [_day(d, "07:30", "12:30") if i < 6 else _day(d, None, None) for i, d in enumerate(WEEKDAYS)]


def afternoons(rng: random.Random) -> List[Day]:
    """Lundi-vendredi l'après-midi, week-end libre."""
    return [_day(d, "13:00", "18:00") if i < 5 else _day(d, None, None) for i, d in enumerate(WEEKDAYS)]


def variable(rng: random.Random) -> List[Day]:
    """Horaires différents chaque jour ; samedi matin une fois sur deux."""
    days = []
    for i, d in enumerate(WEEKDAYS):
        if i == 6 or (i == 5 and rng.random() < 0.5):
            days.append(_day(d, None, None))
        elif i == 5:
            days.append(_day(d, "08:00", "12:00"))
        else:
            arrival = f"{rng.choice([7, 8, 9, 10])}:{rng.choice(['00', '30'])}".zfill(5)
            departure = f"{rng.choice([12, 15, 16, 17, 18])}:{rng.choice(['00', '30'])}"
            days.append(_day(d, arrival, departure))
    return days


SCHEDULE_PATTERNS: List[Callable[[random.Random], List[Day]]] = [
    full_day, full_day, mornings, afternoons, variable,
]


def reset(container: Container) -> int:
    """Supprime toutes les écoles (et, en cascade, leurs étudiants)."""
    schools = container.school_service.list(PageRequest(page=1, page_size=MAX_PAGE_SIZE))
    deleted = 0
    while schools.items:
        for school in schools.items:
            container.school_service.delete(school.id)
            deleted += 1
        schools = container.school_service.list(PageRequest(page=1, page_size=MAX_PAGE_SIZE))
    return deleted


def already_seeded(container: Container) -> List[str]:
    return [
        name
        for name in SCHOOLS
        if any(s.name == name for s in container.school_service.list(PageRequest(1, MAX_PAGE_SIZE), name).items)
    ]


def seed(container: Container) -> None:
    rng = random.Random(SEED)
    for school_name, student_count in SCHOOLS.items():
        school = container.school_service.create({"name": school_name})
        for _ in range(student_count):
            pattern = rng.choice(SCHEDULE_PATTERNS)
            container.student_service.create(
                school.id,
                {
                    "first_name": rng.choice(FIRST_NAMES),
                    "last_name": rng.choice(LAST_NAMES),
                    "schedule": pattern(rng),
                },
            )
        print(f"  + {school_name:<35} {student_count:>3} étudiants  (/school/{school.id})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reset", action="store_true", help="vider la base avant de la peupler")
    parser.add_argument("--database", help="fichier SQLite (défaut : DATABASE_PATH ou instance/school.db)")
    args = parser.parse_args()

    app = create_app(database_path=args.database)
    container: Container = app.extensions["container"]
    print(f"Base : {app.config['DATABASE_PATH']}")

    if args.reset:
        print(f"Réinitialisation : {reset(container)} école(s) supprimée(s).")
    else:
        present = already_seeded(container)
        if present:
            print(f"Déjà peuplée ({', '.join(present)}). Relancez avec --reset pour repartir de zéro.")
            return

    seed(container)
    total = sum(SCHOOLS.values())
    print(f"Terminé : {len(SCHOOLS)} écoles et {total} étudiants ajoutés.")


if __name__ == "__main__":
    main()
