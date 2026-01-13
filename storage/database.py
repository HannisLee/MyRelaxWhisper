"""Database management for Wispr."""

import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from .models import Transcription, Setting, BackendType

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager for Wispr."""

    # Default database schema version
    SCHEMA_VERSION = 1

    def __init__(self, db_path: Optional[str] = None):
        """Initialize the database manager.

        Args:
            db_path: Path to the database file. If None, uses default location.
        """
        if db_path is None:
            # Default to user data directory
            db_path = Path.home() / ".wispr" / "wispr.db"
        else:
            db_path = Path(db_path)

        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()

    def _ensure_db_directory(self) -> None:
        """Ensure the database directory exists."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def _get_connection(self):
        """Get a database connection with context management."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _init_database(self) -> None:
        """Initialize the database schema."""
        with self._get_connection() as conn:
            # Transcriptions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transcriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    text TEXT NOT NULL,
                    duration REAL,
                    model_name TEXT,
                    language TEXT,
                    backend TEXT
                )
            """)

            # Settings table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                )
            """)

            # Schema version table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER PRIMARY KEY
                )
            """)

            # Initialize schema version
            cursor = conn.execute("SELECT count(*) FROM schema_version")
            if cursor.fetchone()[0] == 0:
                conn.execute("INSERT INTO schema_version (version) VALUES (?)",
                           (self.SCHEMA_VERSION,))

            # Create indexes for better query performance
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_transcriptions_timestamp
                ON transcriptions(timestamp DESC)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_transcriptions_text
                ON transcriptions(text COLLATE NOCASE)
            """)

        logger.info(f"Database initialized at {self.db_path}")

    # ==================== Transcription Operations ====================

    def add_transcription(
        self,
        text: str,
        duration: float,
        model_name: str,
        language: str,
        backend: BackendType,
        timestamp: Optional[datetime] = None,
    ) -> int:
        """Add a new transcription record.

        Args:
            text: Transcribed text
            duration: Audio duration in seconds
            model_name: Name of the model used
            language: Language code
            backend: Backend type used
            timestamp: Timestamp (defaults to now)

        Returns:
            ID of the inserted record
        """
        if timestamp is None:
            timestamp = datetime.now()

        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO transcriptions (timestamp, text, duration, model_name, language, backend)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (timestamp.isoformat(), text, duration, model_name, language, backend.value),
            )
            return cursor.lastrowid

    def get_transcription(self, transcription_id: int) -> Optional[Transcription]:
        """Get a transcription by ID.

        Args:
            transcription_id: ID of the transcription

        Returns:
            Transcription object or None if not found
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM transcriptions WHERE id = ?",
                (transcription_id,)
            )
            row = cursor.fetchone()

            if row:
                return self._row_to_transcription(row)
            return None

    def get_all_transcriptions(
        self,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Transcription]:
        """Get all transcriptions.

        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip

        Returns:
            List of Transcription objects
        """
        with self._get_connection() as conn:
            query = "SELECT * FROM transcriptions ORDER BY timestamp DESC"
            if limit is not None:
                query += f" LIMIT {limit} OFFSET {offset}"

            cursor = conn.execute(query)
            return [self._row_to_transcription(row) for row in cursor.fetchall()]

    def search_transcriptions(
        self,
        search_text: str,
        limit: Optional[int] = None,
    ) -> List[Transcription]:
        """Search transcriptions by text content.

        Args:
            search_text: Text to search for
            limit: Maximum number of records to return

        Returns:
            List of matching Transcription objects
        """
        with self._get_connection() as conn:
            query = """
                SELECT * FROM transcriptions
                WHERE text LIKE ?
                ORDER BY timestamp DESC
            """
            if limit is not None:
                query += f" LIMIT {limit}"

            cursor = conn.execute(query, (f"%{search_text}%",))
            return [self._row_to_transcription(row) for row in cursor.fetchall()]

    def delete_transcription(self, transcription_id: int) -> bool:
        """Delete a transcription by ID.

        Args:
            transcription_id: ID of the transcription to delete

        Returns:
            True if deleted, False if not found
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM transcriptions WHERE id = ?",
                (transcription_id,)
            )
            return cursor.rowcount > 0

    def update_transcription(self, transcription_id: int, text: str) -> bool:
        """Update the text of a transcription.

        Args:
            transcription_id: ID of the transcription
            text: New text content

        Returns:
            True if updated, False if not found
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE transcriptions SET text = ? WHERE id = ?",
                (text, transcription_id)
            )
            return cursor.rowcount > 0

    def clear_all_transcriptions(self) -> int:
        """Delete all transcription records.

        Returns:
            Number of records deleted
        """
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM transcriptions")
            return cursor.rowcount

    def get_transcription_count(self) -> int:
        """Get the total number of transcriptions.

        Returns:
            Count of transcription records
        """
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM transcriptions")
            return cursor.fetchone()[0]

    @staticmethod
    def _row_to_transcription(row: sqlite3.Row) -> Transcription:
        """Convert a database row to Transcription object.

        Args:
            row: Database row

        Returns:
            Transcription object
        """
        return Transcription(
            id=row["id"],
            text=row["text"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            duration=row["duration"],
            model_name=row["model_name"],
            language=row["language"],
            backend=BackendType(row["backend"]),
        )

    # ==================== Settings Operations ====================

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a setting value.

        Args:
            key: Setting key
            default: Default value if not found

        Returns:
            Setting value or default
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT value FROM settings WHERE key = ?",
                (key,)
            )
            row = cursor.fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        """Set a setting value.

        Args:
            key: Setting key
            value: Setting value
        """
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO settings (key, value)
                VALUES (?, ?)
                """,
                (key, value)
            )

    def get_all_settings(self) -> Dict[str, str]:
        """Get all settings.

        Returns:
            Dictionary of all settings
        """
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT key, value FROM settings")
            return {row["key"]: row["value"] for row in cursor.fetchall()}

    # ==================== Export Operations ====================

    def export_to_txt(self, output_path: str) -> None:
        """Export all transcriptions to a text file.

        Args:
            output_path: Path to the output file
        """
        transcriptions = self.get_all_transcriptions()

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("# Wispr Transcription History\n")
            f.write(f"# Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            for t in transcriptions:
                f.write(f"[{t.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] ")
                f.write(f"({t.model_name}, {t.language})\n")
                f.write(f"{t.text}\n")
                f.write("-" * 80 + "\n\n")

        logger.info(f"Exported {len(transcriptions)} transcriptions to {output_path}")

    def export_to_json(self, output_path: str) -> None:
        """Export all transcriptions to a JSON file.

        Args:
            output_path: Path to the output file
        """
        import json

        transcriptions = self.get_all_transcriptions()

        data = {
            "exported_at": datetime.now().isoformat(),
            "count": len(transcriptions),
            "transcriptions": [t.to_dict() for t in transcriptions],
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info(f"Exported {len(transcriptions)} transcriptions to {output_path}")
