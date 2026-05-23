"""SQLite-backed conversation memory for the agent."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Optional


class ConversationMemory:
    """Persistent conversation memory using SQLite."""

    def __init__(self, db_path: str = "agent_memory.db", session_id: str | None = None):
        self.db_path = db_path
        self.session_id = session_id or str(uuid.uuid4())[:8]
        self._conn: Optional[sqlite3.Connection] = None

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._init_tables()
        return self._conn

    def _init_tables(self) -> None:
        conn = self._get_conn()
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                tool_call_id TEXT,
                tool_name TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                task TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                status TEXT DEFAULT 'active'
            );

            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                UNIQUE(session_id, key)
            );

            CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id);
            CREATE INDEX IF NOT EXISTS idx_memories_session
                ON memories(session_id);
        """)
        conn.commit()

    def start_session(self, task: str = "") -> str:
        """Start a new conversation session."""
        conn = self._get_conn()
        conn.execute(
            """INSERT OR REPLACE INTO sessions (session_id, task, updated_at)
               VALUES (?, ?, datetime('now'))""",
            (self.session_id, task),
        )
        conn.commit()
        return self.session_id

    def add_message(self, role: str, content: str,
                    tool_call_id: str | None = None,
                    tool_name: str | None = None) -> None:
        """Add a message to the conversation history."""
        conn = self._get_conn()
        conn.execute(
            """INSERT INTO messages (session_id, role, content, tool_call_id, tool_name)
               VALUES (?, ?, ?, ?, ?)""",
            (self.session_id, role, content, tool_call_id, tool_name),
        )
        conn.execute(
            "UPDATE sessions SET updated_at = datetime('now') WHERE session_id = ?",
            (self.session_id,),
        )
        conn.commit()

    def get_messages(self, limit: int = 50) -> list[dict]:
        """Get recent messages for the current session."""
        conn = self._get_conn()
        rows = conn.execute(
            """SELECT role, content, tool_call_id, tool_name, created_at
               FROM messages WHERE session_id = ?
               ORDER BY id ASC LIMIT ?""",
            (self.session_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_context_messages(self, limit: int = 20) -> list[dict]:
        """Get messages formatted for LLM context."""
        raw = self.get_messages(limit)
        messages = []
        for m in raw:
            msg: dict = {"role": m["role"], "content": m["content"]}
            if m["tool_call_id"]:
                msg["tool_call_id"] = m["tool_call_id"]
                msg["name"] = m["tool_name"]
            messages.append(msg)
        return messages

    def store_memory(self, key: str, value: str) -> None:
        """Store a key-value memory for the session."""
        conn = self._get_conn()
        conn.execute(
            """INSERT OR REPLACE INTO memories (session_id, key, value)
               VALUES (?, ?, ?)""",
            (self.session_id, key, value),
        )
        conn.commit()

    def get_memory(self, key: str) -> Optional[str]:
        """Retrieve a stored memory value."""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT value FROM memories WHERE session_id = ? AND key = ?",
            (self.session_id, key),
        ).fetchone()
        return row["value"] if row else None

    def get_all_memories(self) -> dict[str, str]:
        """Get all stored memories for the session."""
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT key, value FROM memories WHERE session_id = ?",
            (self.session_id,),
        ).fetchall()
        return {r["key"]: r["value"] for r in rows}

    def get_sessions(self, limit: int = 20) -> list[dict]:
        """Get recent sessions."""
        conn = self._get_conn()
        rows = conn.execute(
            """SELECT session_id, task, created_at, updated_at, status
               FROM sessions ORDER BY updated_at DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

    def get_context_summary(self) -> str:
        """Generate a text summary of recent context for planning."""
        messages = self.get_messages(limit=10)
        memories = self.get_all_memories()

        parts = []
        if memories:
            parts.append("Stored memories:")
            for k, v in memories.items():
                parts.append(f"  - {k}: {v}")

        if messages:
            parts.append("\nRecent conversation:")
            for m in messages[-5:]:
                parts.append(f"  [{m['role']}] {m['content'][:200]}")

        return "\n".join(parts) if parts else ""

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None
