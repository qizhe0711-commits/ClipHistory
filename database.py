# 数据访问层：SQLite 增删查 + 自动清理过期记录
import sqlite3
import os
from datetime import datetime
from typing import Optional

from settings import APPDATA_DIR

DB_PATH = os.path.join(APPDATA_DIR, "cliphistory.db")

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS clipboard_items (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    content_type TEXT    NOT NULL CHECK(content_type IN ('text', 'image')),
    content      BLOB    NOT NULL,
    preview      TEXT    NOT NULL DEFAULT '',
    created_at   TEXT    NOT NULL,
    is_pinned    INTEGER NOT NULL DEFAULT 0 CHECK(is_pinned IN (0, 1))
);
CREATE INDEX IF NOT EXISTS idx_created_at ON clipboard_items(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_is_pinned  ON clipboard_items(is_pinned);
"""


class Database:
    def __init__(self, db_path: str = DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(CREATE_TABLE_SQL)
        self._conn.commit()

    def add_item(self, content_type: str, content: bytes, preview: str) -> int:
        now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        cur = self._conn.execute(
            "INSERT INTO clipboard_items (content_type, content, preview, created_at) VALUES (?,?,?,?)",
            (content_type, content, preview, now),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_items(self, search: str = "", limit: int = 500) -> list[dict]:
        if search:
            cur = self._conn.execute(
                """
                SELECT * FROM clipboard_items
                WHERE preview LIKE ?
                ORDER BY is_pinned DESC, created_at DESC
                LIMIT ?
                """,
                (f"%{search}%", limit),
            )
        else:
            cur = self._conn.execute(
                """
                SELECT * FROM clipboard_items
                ORDER BY is_pinned DESC, created_at DESC
                LIMIT ?
                """,
                (limit,),
            )
        return [dict(row) for row in cur.fetchall()]

    def delete_item(self, item_id: int) -> None:
        self._conn.execute("DELETE FROM clipboard_items WHERE id = ?", (item_id,))
        self._conn.commit()

    def toggle_pin(self, item_id: int) -> bool:
        cur = self._conn.execute(
            "SELECT is_pinned FROM clipboard_items WHERE id = ?", (item_id,)
        )
        row = cur.fetchone()
        if row is None:
            return False
        new_state = 0 if row["is_pinned"] else 1
        self._conn.execute(
            "UPDATE clipboard_items SET is_pinned = ? WHERE id = ?",
            (new_state, item_id),
        )
        self._conn.commit()
        return bool(new_state)

    def clear_all(self) -> None:
        self._conn.execute("DELETE FROM clipboard_items WHERE is_pinned = 0")
        self._conn.commit()

    def clear_including_pinned(self) -> None:
        self._conn.execute("DELETE FROM clipboard_items")
        self._conn.commit()

    def cleanup_expired(self, days: int) -> int:
        cur = self._conn.execute(
            """
            DELETE FROM clipboard_items
            WHERE is_pinned = 0
              AND created_at < datetime('now', ? || ' days', 'localtime')
            """,
            (f"-{days}",),
        )
        self._conn.commit()
        return cur.rowcount

    def close(self) -> None:
        self._conn.close()
