"""Accès à la base SQLite."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class Database:
    """Ouvre une connexion SQLite par opération (sûr avec un serveur multi-thread)."""

    def __init__(self, path: str):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        # ":memory:" : une base en mémoire partagée, gardée en vie par cette connexion.
        self._uri = path == ":memory:"
        self._target = f"file:school-{id(self)}?mode=memory&cache=shared" if self._uri else path
        self._keep_alive = self._connect() if self._uri else None

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._target, uri=self._uri)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Connexion transactionnelle : commit si tout va bien, rollback sinon."""
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def init_schema(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def contains_pattern(value: str) -> str:
    """Motif LIKE « contient » où %, _ et \\ saisis par l'utilisateur restent littéraux."""
    escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"
