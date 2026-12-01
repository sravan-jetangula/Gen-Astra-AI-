"""
History Management Service
Stores and retrieves code review history using SQLite
"""

import sqlite3
import json
from typing import List, Dict, Optional
from pathlib import Path

class HistoryManager:
    """Manages code review history in SQLite database"""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_dir = Path.home() / '.gen_astra_ai'
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / 'history.db')

        self.db_path = db_path
        self._initialize_database()

    def _initialize_database(self):
        with sqlite3.connect(self.db_path, timeout=10) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            cursor = conn.cursor()

            # Create main table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS code_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    filename TEXT,
                    language TEXT NOT NULL,
                    original_code TEXT NOT NULL,
                    review_summary TEXT,
                    errors TEXT,
                    optimized_code TEXT,
                    execution_output TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Indexes (SQLite-safe)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_history_user
                ON code_history(user_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_history_language
                ON code_history(language)
            """)

            conn.commit()

    def add_review(
        self,
        user_id: str,
        filename: Optional[str],
        language: str,
        original_code: str,
        review_summary: Optional[str] = None,
        errors: Optional[Dict] = None,
        optimized_code: Optional[str] = None,
        execution_output: Optional[Dict] = None
    ) -> int:

        if not user_id or not str(user_id).strip():
            raise ValueError("A valid user_id is required to save review history.")

        with sqlite3.connect(self.db_path, timeout=10) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO code_history (
                    user_id, filename, language, original_code,
                    review_summary, errors, optimized_code, execution_output
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                filename,
                language,
                original_code,
                review_summary,
                json.dumps(errors) if errors else None,
                optimized_code,
                json.dumps(execution_output) if execution_output else None
            ))

            conn.commit()
            return cursor.lastrowid

    def get_user_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT *
                FROM code_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))

            rows = cursor.fetchall()
            return [self._row_to_dict(row) for row in rows]

    def get_review_by_id(self, review_id: int) -> Optional[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("""
                SELECT *
                FROM code_history
                WHERE id = ? AND user_id = ?
            """, (review_id, user_id))

            row = cursor.fetchone()
            return self._row_to_dict(row) if row else None

    def delete_review(self, review_id: int, user_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM code_history
                WHERE id = ? AND user_id = ?
            """, (review_id, user_id))

            conn.commit()
            return cursor.rowcount > 0

    def clear_user_history(self, user_id: str) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM code_history
                WHERE user_id = ?
            """, (user_id,))

            conn.commit()
            return cursor.rowcount

    def get_statistics(self, user_id: str) -> Dict:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT COUNT(*) FROM code_history
                WHERE user_id = ?
            """, (user_id,))
            total_reviews = cursor.fetchone()[0]

            cursor.execute("""
                SELECT language, COUNT(*)
                FROM code_history
                WHERE user_id = ?
                GROUP BY language
            """, (user_id,))
            by_language = dict(cursor.fetchall())

            cursor.execute("""
                SELECT COUNT(*)
                FROM code_history
                WHERE user_id = ?
                AND created_at >= datetime('now', '-7 days')
            """, (user_id,))
            recent_reviews = cursor.fetchone()[0]

            return {
                "total_reviews": total_reviews,
                "by_language": by_language,
                "recent_reviews": recent_reviews
            }

    def _row_to_dict(self, row: sqlite3.Row) -> Dict:
        record = dict(row)

        for field in ("errors", "execution_output"):
            if record.get(field):
                try:
                    record[field] = json.loads(record[field])
                except Exception:
                    record[field] = None

        return record


# Singleton instance
_history_manager = None

def get_history_manager() -> HistoryManager:
    global _history_manager
    if _history_manager is None:
        _history_manager = HistoryManager()
    return _history_manager
