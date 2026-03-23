"""
Epstein Entity Registry — pseudonymous entity tracking.
Adapted from epstein_extract/tools/pipeline/entity_registry.py.

Names are NEVER stored in plaintext — only salted SHA-256 hashes.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3
import tempfile
import threading
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional


class EpsteinEntityType(str, Enum):
    VICTIM = "VICTIM"
    PERPETRATOR = "PERP"
    ASSOCIATE = "ASSOC"
    WITNESS = "WITNESS"
    ORGANIZATION = "ORG"
    LOCATION = "LOC"
    UNKNOWN_PERSON = "PERSON"


@dataclass
class EpsteinEntityRecord:
    entity_id: str
    entity_type: EpsteinEntityType
    name_hash: str
    document_count: int
    first_seen_doc: str
    context_hints: str


class EpsteinEntityRegistry:
    """
    Thread-safe pseudonymous entity registry backed by SQLite.

    Usage:
        reg = EpsteinEntityRegistry()          # uses tempfile DB
        eid = reg.register("John Doe", EpsteinEntityType.ASSOCIATE, "doc001")
        rec = reg.lookup("John Doe")
        print(rec.entity_id)  # "ASSOC-0001"
    """

    _SALT = "veritaxis_epstein_2026"

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or os.path.join(
            tempfile.gettempdir(), "epstein_entity_registry.db"
        )
        self._lock = threading.Lock()
        self._conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _init_db(self) -> None:
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                entity_id TEXT PRIMARY KEY,
                entity_type TEXT,
                name_hash TEXT UNIQUE,
                document_count INTEGER DEFAULT 1,
                first_seen_doc TEXT,
                context_hints TEXT
            )
        """)
        conn.commit()
        conn.close()

    def _hash(self, name: str) -> str:
        salted = f"{self._SALT}:{name.strip().lower()}"
        return hashlib.sha256(salted.encode()).hexdigest()

    def _next_id(self, conn: sqlite3.Connection, entity_type: EpsteinEntityType) -> str:
        prefix = entity_type.value
        cursor = conn.execute(
            "SELECT COUNT(*) FROM entities WHERE entity_type = ?", (entity_type.value,)
        )
        count = cursor.fetchone()[0]
        return f"{prefix}-{count + 1:04d}"

    def register(self, name: str, entity_type: EpsteinEntityType,
                 document_id: str = "", context: str = "") -> str:
        """Register entity (or increment doc count if already known). Returns entity_id."""
        name_hash = self._hash(name)
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            existing = conn.execute(
                "SELECT entity_id, document_count FROM entities WHERE name_hash = ?",
                (name_hash,)
            ).fetchone()
            if existing:
                eid, count = existing
                conn.execute(
                    "UPDATE entities SET document_count = ? WHERE entity_id = ?",
                    (count + 1, eid)
                )
                conn.commit()
                conn.close()
                return eid
            eid = self._next_id(conn, entity_type)
            conn.execute(
                "INSERT INTO entities VALUES (?, ?, ?, ?, ?, ?)",
                (eid, entity_type.value, name_hash, 1, document_id, context)
            )
            conn.commit()
            conn.close()
            return eid

    def lookup(self, name: str) -> Optional[EpsteinEntityRecord]:
        name_hash = self._hash(name)
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT * FROM entities WHERE name_hash = ?", (name_hash,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        return EpsteinEntityRecord(
            entity_id=row[0],
            entity_type=EpsteinEntityType(row[1]),
            name_hash=row[2],
            document_count=row[3],
            first_seen_doc=row[4],
            context_hints=row[5],
        )

    def all_ids(self) -> Dict[str, str]:
        """Return {entity_id: entity_type} mapping (no names, no hashes)."""
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute("SELECT entity_id, entity_type FROM entities").fetchall()
        conn.close()
        return {r[0]: r[1] for r in rows}

    def stats(self) -> Dict:
        conn = sqlite3.connect(self.db_path)
        total = conn.execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        by_type = {
            row[0]: row[1]
            for row in conn.execute(
                "SELECT entity_type, COUNT(*) FROM entities GROUP BY entity_type"
            ).fetchall()
        }
        conn.close()
        return {"total": total, "by_type": by_type}
