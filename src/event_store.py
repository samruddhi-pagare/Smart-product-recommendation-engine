"""What a shop reports back: which products were shown, clicked, added or bought.

Kept in its own file, never mixed with the demo or pilot events. No customer IDs
are accepted; `session` is any random identifier the shop chooses.
"""
from __future__ import annotations

import re
import sqlite3
import threading
from contextlib import closing
from pathlib import Path

EVENTS = ("impression", "click", "add_to_basket", "purchase", "hide")
LABEL = re.compile(r"[A-Za-z0-9_-]{1,64}")


class StoreFull(RuntimeError):
    pass


class EventStore:
    def __init__(self, path: Path, max_bytes: int = 500 * 1024 * 1024):
        self.path, self.max_bytes = path, max_bytes
        self._lock = threading.Lock()
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as con, con:
            con.execute("CREATE TABLE IF NOT EXISTS events (ts TEXT DEFAULT CURRENT_TIMESTAMP, "
                        "session TEXT NOT NULL, event TEXT NOT NULL, item_id TEXT NOT NULL, surface TEXT NOT NULL)")

    def add(self, session: str, event: str, item_ids: list[str], surface: str) -> int:
        with self._lock:
            if self.path.stat().st_size >= self.max_bytes:  # a caller must not fill the disk
                raise StoreFull
            with closing(sqlite3.connect(self.path, timeout=10)) as con, con:
                con.executemany("INSERT INTO events (session, event, item_id, surface) VALUES (?,?,?,?)",
                                [(session, event, item, surface) for item in item_ids])
        return len(item_ids)

    def summary(self) -> list[dict]:
        """Counts per surface, with clicks, basket adds and purchases per item shown."""
        with closing(sqlite3.connect(self.path, timeout=10)) as con:
            rows = con.execute("SELECT surface, event, COUNT(*) FROM events GROUP BY surface, event").fetchall()
        table: dict[str, dict] = {}
        for surface, event, count in rows:
            table.setdefault(surface, dict.fromkeys(EVENTS, 0))[event] = count
        for row in table.values():
            shown = row["impression"]
            for name, event in (("ctr", "click"), ("add_rate", "add_to_basket"), ("purchase_rate", "purchase")):
                row[name] = row[event] / shown if shown else None
        return [{"surface": surface, **row} for surface, row in sorted(table.items())]
