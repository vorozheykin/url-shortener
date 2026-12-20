import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from url_shortener.models import Link, Visit


class SQLiteStorage:
    """Store and retrieve application data using SQLite."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def _connect(self) -> sqlite3.Connection:
        """Create a database connection with foreign key enforcement."""
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        """Create database tables and indexes if necessary."""
        with closing(self._connect()) as connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS links (
                    code TEXT PRIMARY KEY NOT NULL,
                    original_url TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT,
                    is_disabled INTEGER NOT NULL DEFAULT 0
                        CHECK (is_disabled IN (0, 1))
                );

                CREATE TABLE IF NOT EXISTS visits (
                    id INTEGER PRIMARY KEY,
                    code TEXT NOT NULL,
                    visited_at TEXT NOT NULL,
                    FOREIGN KEY (code) REFERENCES links(code)
                );

                CREATE INDEX IF NOT EXISTS idx_visits_code_date
                ON visits (code, visited_at);
            """)

    def add_link(self, link: Link) -> bool:
        """Save a link and return False if its code already exists."""
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO links (
                        code, original_url, created_at, expires_at, is_disabled
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(code) DO NOTHING
                    """,
                    (
                        link.code,
                        link.original_url,
                        link.created_at.isoformat(),
                        link.expires_at.isoformat() if link.expires_at else None,
                        int(link.is_disabled),
                    ),
                )
                return cursor.rowcount == 1

    def get_link(self, code: str) -> Link | None:
        """Retrieve a link by its code."""
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM links WHERE code = ?",
                (code,),
            ).fetchone()

        return self._to_link(row) if row is not None else None

    def list_links(self) -> list[Link]:
        """Retrieve all stored links."""
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT * FROM links ORDER BY code"
            )

            return [self._to_link(row) for row in rows]

    @staticmethod
    def _to_link(row: sqlite3.Row) -> Link:
        """Convert a database row into a Link object."""
        return Link(
            code=row["code"],
            original_url=row["original_url"],
            created_at=datetime.fromisoformat(row["created_at"]),
            expires_at=(
                datetime.fromisoformat(row["expires_at"])
                if row["expires_at"]
                else None
            ),
            is_disabled=bool(row["is_disabled"]),
        )

    def disable_link(self, code: str) -> bool:
        """Disable an existing link."""
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                "UPDATE links SET is_disabled = 1 WHERE code = ?",
                (code,),
            )
            return cursor.rowcount == 1

    def record_visit(self, visit: Visit) -> bool:
        """Record a visit if the link is active."""
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                """
                INSERT INTO visits (code, visited_at)
                SELECT code, :now FROM links
                WHERE code = :code AND is_disabled = 0
                  AND (expires_at IS NULL OR :now < expires_at)
                """,
                {"code": visit.code, "now": visit.visited_at.isoformat()},
            )
            return cursor.rowcount == 1

    def visits_by_date(self, code: str) -> dict[str, int]:
        """Return daily visit counts for a link."""
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT substr(visited_at, 1, 10) AS day, COUNT(*) AS total
                FROM visits WHERE code = ?
                GROUP BY day ORDER BY day
                """,
                (code,),
            )
            return {row["day"]: row["total"] for row in rows}