from datetime import datetime, time
from typing import Dict, List, Optional

from app.database import Database, contains_pattern
from app.models.student import WEEKDAYS, DailySchedule, Student
from app.pagination import Page, PageRequest

TIME_FORMAT = "%H:%M"

STUDENT_COLUMNS = "id, school_id, first_name, last_name"


def _time_to_db(value: Optional[time]) -> Optional[str]:
    return value.strftime(TIME_FORMAT) if value else None


def _time_from_db(value: Optional[str]) -> Optional[time]:
    return datetime.strptime(value, TIME_FORMAT).time() if value else None


class StudentRepository:
    def __init__(self, database: Database):
        self._db = database

    def save(self, student: Student) -> Student:
        """Crée ou remplace l'étudiant et ses 7 jours de planning, en une transaction."""
        with self._db.connect() as connection:
            connection.execute(
                f"INSERT INTO students ({STUDENT_COLUMNS}) VALUES (?, ?, ?, ?) "
                "ON CONFLICT (id) DO UPDATE SET school_id = excluded.school_id, "
                "first_name = excluded.first_name, last_name = excluded.last_name",
                (student.id, student.school_id, student.first_name, student.last_name),
            )
            connection.execute("DELETE FROM schedules WHERE student_id = ?", (student.id,))
            connection.executemany(
                "INSERT INTO schedules (student_id, day_index, arrival, departure) "
                "VALUES (?, ?, ?, ?)",
                [
                    (
                        student.id,
                        WEEKDAYS.index(day.day),
                        _time_to_db(day.arrival),
                        _time_to_db(day.departure),
                    )
                    for day in student.schedule
                ],
            )
        return student

    def get(self, student_id: str) -> Optional[Student]:
        students = self._find("WHERE id = ?", (student_id,))
        return students[0] if students else None

    def list_by_school(self, school_id: str) -> List[Student]:
        """Tous les étudiants de l'école (sans pagination)."""
        return self._find("WHERE school_id = ?", (school_id,))

    def find_page_by_school(
        self, school_id: str, request: PageRequest, filters: Dict[str, str]
    ) -> Page[Student]:
        """Page d'étudiants de l'école ; `filters` : first_name / last_name (contient)."""
        conditions = ["school_id = ?"]
        params: list = [school_id]
        for column in ("first_name", "last_name"):
            if filters.get(column):
                conditions.append(f"{column} LIKE ? ESCAPE '\\'")
                params.append(contains_pattern(filters[column]))
        where = "WHERE " + " AND ".join(conditions)

        with self._db.connect() as connection:
            total = connection.execute(
                f"SELECT COUNT(*) FROM students {where}", params
            ).fetchone()[0]
        students = self._find(where, tuple(params), limit=request.page_size, offset=request.offset)
        return Page(items=students, total=total, request=request)

    def remove(self, student_id: str) -> None:
        """Supprime l'étudiant ; son planning suit (ON DELETE CASCADE)."""
        with self._db.connect() as connection:
            connection.execute("DELETE FROM students WHERE id = ?", (student_id,))

    def _find(
        self, where: str, params: tuple, limit: Optional[int] = None, offset: int = 0
    ) -> List[Student]:
        """Charge les étudiants correspondant au filtre, avec leur planning (2 requêtes)."""
        selection = f"FROM students {where} ORDER BY rowid"
        if limit is not None:
            selection += " LIMIT ? OFFSET ?"
            params = (*params, limit, offset)
        with self._db.connect() as connection:
            rows = connection.execute(f"SELECT {STUDENT_COLUMNS} {selection}", params).fetchall()
            schedule_rows = connection.execute(
                "SELECT student_id, day_index, arrival, departure FROM schedules "
                f"WHERE student_id IN (SELECT id {selection}) "
                "ORDER BY student_id, day_index",
                params,
            ).fetchall()

        schedules: Dict[str, List[DailySchedule]] = {row["id"]: [] for row in rows}
        for row in schedule_rows:
            schedules[row["student_id"]].append(
                DailySchedule(
                    day=WEEKDAYS[row["day_index"]],
                    arrival=_time_from_db(row["arrival"]),
                    departure=_time_from_db(row["departure"]),
                )
            )
        return [
            Student(
                id=row["id"],
                school_id=row["school_id"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                schedule=tuple(schedules[row["id"]]),
            )
            for row in rows
        ]
