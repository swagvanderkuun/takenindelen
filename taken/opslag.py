"""Lokale opslag in SQLite: benoemde JSON-documenten, per wijziging als geheel."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Opslag:
    def __init__(self, pad="data/taken.db"):
        self.pad = Path(pad)
        self.pad.parent.mkdir(parents=True, exist_ok=True)
        with self._verbinding() as v:
            v.execute("CREATE TABLE IF NOT EXISTS document (naam TEXT PRIMARY KEY, waarde TEXT NOT NULL)")

    @contextmanager
    def _verbinding(self):
        v = sqlite3.connect(self.pad, timeout=10)
        try:
            with v:
                yield v
        finally:
            v.close()

    def lees(self, naam, standaard=None):
        with self._verbinding() as v:
            rij = v.execute("SELECT waarde FROM document WHERE naam = ?", (naam,)).fetchone()
        return standaard if rij is None else json.loads(rij[0])

    def schrijf(self, **documenten):
        """Alle documenten in één transactie."""
        with self._verbinding() as v:
            v.executemany("INSERT OR REPLACE INTO document VALUES (?, ?)",
                          [(n, json.dumps(w, ensure_ascii=False)) for n, w in documenten.items()])
