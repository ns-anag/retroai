import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import aiosqlite

from app.config import settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sprints (
    id TEXT PRIMARY KEY,
    board_id TEXT NOT NULL,
    name TEXT NOT NULL,
    state TEXT NOT NULL,
    start_date TEXT,
    end_date TEXT,
    fetched_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sprint_issues (
    id TEXT PRIMARY KEY,
    sprint_id TEXT NOT NULL REFERENCES sprints(id),
    issue_key TEXT NOT NULL,
    summary TEXT NOT NULL,
    status TEXT NOT NULL,
    status_category TEXT NOT NULL,
    issue_type TEXT NOT NULL,
    priority TEXT,
    assignee_name TEXT,
    assignee_email TEXT,
    reporter_name TEXT,
    created_at TEXT,
    updated_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_sprint_issues_sprint ON sprint_issues(sprint_id);
CREATE INDEX IF NOT EXISTS idx_sprint_issues_status ON sprint_issues(status_category);

CREATE TABLE IF NOT EXISTS retro_sessions (
    id TEXT PRIMARY KEY,
    sprint_id TEXT NOT NULL REFERENCES sprints(id),
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TEXT NOT NULL,
    completed_at TEXT
);

CREATE TABLE IF NOT EXISTS retro_cards (
    id TEXT PRIMARY KEY,
    retro_id TEXT NOT NULL REFERENCES retro_sessions(id),
    category TEXT NOT NULL,
    content TEXT NOT NULL,
    author_name TEXT,
    votes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_retro_cards_retro ON retro_cards(retro_id);

CREATE TABLE IF NOT EXISTS card_votes (
    id TEXT PRIMARY KEY,
    card_id TEXT NOT NULL REFERENCES retro_cards(id),
    voter_name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(card_id, voter_name)
);
"""


async def init_db() -> None:
    """Initialize the database schema."""
    os.makedirs(os.path.dirname(settings.database_path) or ".", exist_ok=True)
    async with aiosqlite.connect(settings.database_path) as db:
        await db.executescript(SCHEMA_SQL)
        await db.execute("PRAGMA journal_mode=WAL")
        await db.commit()


@asynccontextmanager
async def get_db() -> AsyncGenerator[aiosqlite.Connection, None]:
    """Async context manager for database connections."""
    db = await aiosqlite.connect(settings.database_path)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()
