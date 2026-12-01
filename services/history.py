"""User-scoped SQLite persistence for local and single-instance deployments.

For horizontally scaled production deployments, replace this adapter with a
managed relational database and migrations. Every read/delete is scoped by
user_id so a caller cannot access another account's review by guessing an ID.
"""
import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional


class HistoryManager:
    """Manages review history with user-level ownership checks."""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_dir = Path.home() / ".gen_astra_ai"
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "history.db")
        self.db_path = str(db_path)
        Path(self.db_path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _initialize_database(self):
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS code_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    filename TEXT,
                    language TEXT NOT NULL,
                    original_code TEXT NOT NULL,
                    review_summary TEXT,
                    intent_analysis TEXT,
                    errors TEXT,
                    optimized_code TEXT,
                    execution_output TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Add the new JSON field to existing local databases without data loss.
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(code_history)").fetchall()}
            if "intent_analysis" not in columns:
                conn.execute("ALTER TABLE code_history ADD COLUMN intent_analysis TEXT")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_history_user_created ON code_history(user_id, created_at DESC)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_history_language ON code_history(language)")

    @staticmethod
    def _require_user(user_id: str):
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("A valid user_id is required.")

    def add_review(
        self, user_id: str, filename: Optional[str], language: str,
        original_code: str, review_summary: Optional[str] = None,
        intent_analysis: Optional[Dict] = None, errors: Optional[Dict] = None,
        optimized_code: Optional[str] = None,
        execution_output: Optional[Dict] = None
    ) -> int:
        self._require_user(user_id)
        if not isinstance(original_code, str) or not original_code:
            raise ValueError("Original source code is required.")
        with self._connect() as conn:
            cursor = conn.execute("""
                INSERT INTO code_history (
                    user_id, filename, language, original_code,
                    review_summary, intent_analysis, errors, optimized_code, execution_output
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, filename, language, original_code, review_summary,
                json.dumps(intent_analysis) if intent_analysis is not None else None,
                json.dumps(errors) if errors is not None else None,
                optimized_code,
                json.dumps(execution_output) if execution_output is not None else None
            ))
            return int(cursor.lastrowid)

    def get_user_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        if not isinstance(user_id, str) or not user_id.strip():
            return []
        safe_limit = max(1, min(int(limit), 100))
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT * FROM code_history
                WHERE user_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT ?
            """, (user_id, safe_limit)).fetchall()
            return [self._row_to_dict(row) for row in rows]

    def get_review_by_id(self, review_id: int, user_id: str) -> Optional[Dict]:
        """Return a review only if it belongs to the requesting user."""
        if not isinstance(user_id, str) or not user_id.strip():
            return None
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM code_history WHERE id = ? AND user_id = ?",
                (review_id, user_id)
            ).fetchone()
            return self._row_to_dict(row) if row else None

    def delete_review(self, review_id: int, user_id: str) -> bool:
        if not isinstance(user_id, str) or not user_id.strip():
            return False
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM code_history WHERE id = ? AND user_id = ?",
                (review_id, user_id)
            )
            return cursor.rowcount > 0

    def clear_user_history(self, user_id: str) -> int:
        if not isinstance(user_id, str) or not user_id.strip():
            return 0
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM code_history WHERE user_id = ?", (user_id,))
            return cursor.rowcount

    def get_statistics(self, user_id: str) -> Dict:
        if not isinstance(user_id, str) or not user_id.strip():
            return {"total_reviews": 0, "by_language": {}, "recent_reviews": 0}
        with self._connect() as conn:
            total = conn.execute(
                "SELECT COUNT(*) FROM code_history WHERE user_id = ?", (user_id,)
            ).fetchone()[0]
            by_language = dict(conn.execute("""
                SELECT language, COUNT(*) FROM code_history
                WHERE user_id = ? GROUP BY language
            """, (user_id,)).fetchall())
            recent = conn.execute("""
                SELECT COUNT(*) FROM code_history
                WHERE user_id = ? AND created_at >= datetime('now', '-7 days')
            """, (user_id,)).fetchone()[0]
        return {"total_reviews": total, "by_language": by_language, "recent_reviews": recent}

    @staticmethod
    def _row_to_dict(row: sqlite3.Row) -> Dict:
        record = dict(row)
        for field in ("intent_analysis", "errors", "execution_output"):
            if record.get(field):
                try:
                    record[field] = json.loads(record[field])
                except (TypeError, ValueError, json.JSONDecodeError):
                    record[field] = None
        return record


_history_manager = None


def get_history_manager() -> HistoryManager:
    global _history_manager
    if _history_manager is None:
        _history_manager = HistoryManager()
    return _history_manager
