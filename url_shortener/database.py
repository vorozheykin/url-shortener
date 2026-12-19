import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from url_shortener.models import Link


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

    def add_link(self, link: Link) -> None:
        """Save a new link."""
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO links (
                        code, original_url, created_at, expires_at, is_disabled
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        link.code,
                        link.original_url,
                        link.created_at.isoformat(),
                        link.expires_at.isoformat() if link.expires_at else None,
                        int(link.is_disabled),
                    ),
                )

    def get_link(self, code: str) -> Link | None:
        """Retrieve a link by its code."""
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM links WHERE code = ?",
                (code,),
            ).fetchone()

        if row is None:
            return None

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