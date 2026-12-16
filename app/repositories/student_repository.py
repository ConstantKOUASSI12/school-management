from datetime import datetime, time
from typing import Dict, List, Optional

from app.database import Database
from app.models.student import WEEKDAYS, DailySchedule, Student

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
        return self._find("WHERE school_id = ?", (school_id,))

    def remove(self, student_id: str) -> None:
        """Supprime l'étudiant ; son planning suit (ON DELETE CASCADE)."""
        with self._db.connect() as connection:
            connection.execute("DELETE FROM students WHERE id = ?", (student_id,))

    def _find(self, where: str, params: tuple) -> List[Student]:
        """Charge les étudiants correspondant au filtre, avec leur planning (2 requêtes)."""
        with self._db.connect() as connection:
            rows = connection.execute(
                f"SELECT {STUDENT_COLUMNS} FROM students {where} ORDER BY rowid", params
            ).fetchall()
            schedule_rows = connection.execute(
                "SELECT student_id, day_index, arrival, departure FROM schedules "
                f"WHERE student_id IN (SELECT id FROM students {where}) "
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
