"""SQLite-backed operation history for undo support."""

import json
import sqlite3
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Optional

HISTORY_DB = Path.home() / ".config" / "fileflow" / "history.db"


@dataclass
class Operation:
    id: Optional[int]
    timestamp: str
    source: str
    destination: str
    action: str  # 'move', 'copy', 'delete'
    undone: int  # 0 or 1


class History:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or HISTORY_DB
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS operations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    source TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    action TEXT NOT NULL,
                    undone INTEGER DEFAULT 0
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_timestamp ON operations(timestamp)"
            )
            conn.commit()

    def record(self, source: Path, destination: Path, action: str = "move"):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO operations (timestamp, source, destination, action, undone) VALUES (?, ?, ?, ?, 0)",
                (datetime.now().isoformat(), str(source), str(destination), action),
            )
            conn.commit()

    def get_recent(self, limit: int = 50) -> List[Operation]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM operations ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [Operation(**dict(r)) for r in rows]

    def get_undoable(self, limit: int = 10) -> List[Operation]:
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM operations WHERE undone = 0 ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [Operation(**dict(r)) for r in rows]

    def undo_last(self, count: int = 1) -> List[Operation]:
        undone = []
        ops = self.get_undoable(count)
        for op in ops:
            src = Path(op.source)
            dst = Path(op.destination)
            if op.action == "move" and dst.exists():
                # Move back
                dst.rename(src)
            elif op.action == "copy" and dst.exists():
                dst.unlink()
            elif op.action == "delete" and not src.exists():
                # Cannot restore deleted files without backup
                continue

            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute(
                    "UPDATE operations SET undone = 1 WHERE id = ?",
                    (op.id,),
                )
                conn.commit()
            undone.append(op)
        return undone

    def export_json(self, output_path: Path):
        ops = self.get_recent(limit=10000)
        data = [asdict(op) for op in ops]
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
