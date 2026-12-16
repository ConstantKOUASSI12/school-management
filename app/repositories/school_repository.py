from typing import Optional

from app.database import Database, contains_pattern
from app.models.school import School
from app.pagination import Page, PageRequest


class SchoolRepository:
    def __init__(self, database: Database):
        self._db = database

    def save(self, school: School) -> School:
        """Crée l'école ou met à jour son nom si elle existe déjà."""
        with self._db.connect() as connection:
            connection.execute(
                "INSERT INTO schools (id, name) VALUES (?, ?) "
                "ON CONFLICT (id) DO UPDATE SET name = excluded.name",
                (school.id, school.name),
            )
        return school

    def get(self, school_id: str) -> Optional[School]:
        with self._db.connect() as connection:
            row = connection.execute(
                "SELECT id, name FROM schools WHERE id = ?", (school_id,)
            ).fetchone()
        return School(id=row["id"], name=row["name"]) if row else None

    def find_page(self, request: PageRequest, name: Optional[str] = None) -> Page[School]:
        """Page d'écoles, filtrées par nom (contient, insensible à la casse)."""
        where, params = ("WHERE name LIKE ? ESCAPE '\\'", (contains_pattern(name),)) if name else ("", ())
        with self._db.connect() as connection:
            total = connection.execute(f"SELECT COUNT(*) FROM schools {where}", params).fetchone()[0]
            rows = connection.execute(
                f"SELECT id, name FROM schools {where} ORDER BY rowid LIMIT ? OFFSET ?",
                (*params, request.page_size, request.offset),
            ).fetchall()
        schools = [School(id=row["id"], name=row["name"]) for row in rows]
        return Page(items=schools, total=total, request=request)

    def remove(self, school_id: str) -> None:
        """Supprime l'école ; ses étudiants et leurs plannings suivent (ON DELETE CASCADE)."""
        with self._db.connect() as connection:
            connection.execute("DELETE FROM schools WHERE id = ?", (school_id,))
