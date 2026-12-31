"""SQLite-based graph schema for motif storage."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from .config import get_settings


_initialized_db_path: Path | None = None


def get_db_path() -> Path:
    """Extract database file path from DATABASE_URL."""
    url = get_settings().database_url
    if url.startswith("sqlite:///"):
        return Path(url.replace("sqlite:///", ""))
    return Path("patternpedia.db")


def _ensure_db_initialized() -> None:
    """Ensure the database schema is initialized for the current database path."""
    global _initialized_db_path
    db_path = get_db_path()
    if _initialized_db_path == db_path:
        return
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS motifs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                frequency INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                content TEXT NOT NULL,
                posted_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS motif_occurrences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                motif_id INTEGER NOT NULL,
                post_id INTEGER NOT NULL,
                context TEXT,
                confidence REAL DEFAULT 1.0,
                FOREIGN KEY (motif_id) REFERENCES motifs(id),
                FOREIGN KEY (post_id) REFERENCES posts(id)
            );

            CREATE TABLE IF NOT EXISTS motif_relations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                motif_id_1 INTEGER NOT NULL,
                motif_id_2 INTEGER NOT NULL,
                relation_type TEXT DEFAULT 'co_occurrence',
                strength REAL DEFAULT 1.0,
                FOREIGN KEY (motif_id_1) REFERENCES motifs(id),
                FOREIGN KEY (motif_id_2) REFERENCES motifs(id),
                CHECK (motif_id_1 < motif_id_2)
            );

            CREATE INDEX IF NOT EXISTS idx_motifs_name ON motifs(name);
            CREATE INDEX IF NOT EXISTS idx_motif_occurrences_motif ON motif_occurrences(motif_id);
            CREATE INDEX IF NOT EXISTS idx_motif_occurrences_post ON motif_occurrences(post_id);
            CREATE INDEX IF NOT EXISTS idx_posts_posted_at ON posts(posted_at);
        """)
        conn.commit()
    _initialized_db_path = db_path


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    """Get a database connection with row factory."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Initialize the database schema (public API)."""
    _ensure_db_initialized()


def upsert_motif(name: str, description: str = "") -> int:
    """Insert or update a motif, return its ID."""
    _ensure_db_initialized()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO motifs (name, description, last_seen, frequency)
            VALUES (?, ?, CURRENT_TIMESTAMP, 1)
            ON CONFLICT(name) DO UPDATE SET
                last_seen = CURRENT_TIMESTAMP,
                frequency = frequency + 1,
                description = CASE
                    WHEN excluded.description != '' THEN excluded.description
                    ELSE description
                END
            RETURNING id
            """,
            (name, description),
        )
        row = cursor.fetchone()
        conn.commit()
        return row["id"]


def insert_post(source: str, content: str, posted_at: str = None) -> int:
    """Insert a post and return its ID."""
    _ensure_db_initialized()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO posts (source, content, posted_at)
            VALUES (?, ?, ?)
            RETURNING id
            """,
            (source, content, posted_at),
        )
        row = cursor.fetchone()
        conn.commit()
        return row["id"]


def link_motif_to_post(motif_id: int, post_id: int, context: str = "", confidence: float = 1.0) -> None:
    """Create a motif-post occurrence link."""
    _ensure_db_initialized()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO motif_occurrences (motif_id, post_id, context, confidence)
            VALUES (?, ?, ?, ?)
            """,
            (motif_id, post_id, context, confidence),
        )
        conn.commit()


def get_top_motifs(limit: int = 10) -> list[dict]:
    """Get top motifs by frequency."""
    _ensure_db_initialized()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT name, description, frequency, first_seen, last_seen
            FROM motifs
            ORDER BY frequency DESC, last_seen DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(row) for row in cursor.fetchall()]


def get_motif_timeline(motif_name: str) -> list[dict]:
    """Get timeline of a motif's occurrences."""
    _ensure_db_initialized()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT p.posted_at, p.source, mo.context, mo.confidence
            FROM motif_occurrences mo
            JOIN posts p ON mo.post_id = p.id
            JOIN motifs m ON mo.motif_id = m.id
            WHERE m.name = ?
            ORDER BY p.posted_at ASC
            """,
            (motif_name,),
        )
        return [dict(row) for row in cursor.fetchall()]


def get_related_motifs(motif_name: str, limit: int = 5) -> list[dict]:
    """Get motifs related to the given motif."""
    _ensure_db_initialized()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT m2.name, m2.frequency, mr.strength
            FROM motif_relations mr
            JOIN motifs m1 ON mr.motif_id_1 = m1.id
            JOIN motifs m2 ON mr.motif_id_2 = m2.id
            WHERE m1.name = ?
            UNION
            SELECT m1.name, m1.frequency, mr.strength
            FROM motif_relations mr
            JOIN motifs m1 ON mr.motif_id_1 = m1.id
            JOIN motifs m2 ON mr.motif_id_2 = m2.id
            WHERE m2.name = ?
            ORDER BY strength DESC
            LIMIT ?
            """,
            (motif_name, motif_name, limit),
        )
        return [dict(row) for row in cursor.fetchall()]