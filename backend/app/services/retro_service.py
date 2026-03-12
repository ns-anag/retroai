from __future__ import annotations

import uuid
from datetime import datetime, timezone

import aiosqlite


async def create_session(
    db: aiosqlite.Connection, sprint_id: str, name: str
) -> dict[str, str | None]:
    """Create a new retro session linked to a sprint."""
    # Verify sprint exists
    cursor = await db.execute("SELECT id FROM sprints WHERE id = ?", (sprint_id,))
    if not await cursor.fetchone():
        raise ValueError(f"Sprint {sprint_id} not found. Sync the sprint first.")

    session_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    await db.execute(
        """
        INSERT INTO retro_sessions (id, sprint_id, name, status, created_at)
        VALUES (?, ?, ?, 'draft', ?)
        """,
        (session_id, sprint_id, name, now),
    )
    await db.commit()

    return {
        "id": session_id,
        "sprint_id": sprint_id,
        "name": name,
        "status": "draft",
        "created_at": now,
        "completed_at": None,
    }


async def get_session(
    db: aiosqlite.Connection, retro_id: str
) -> dict[str, str | None] | None:
    """Get a retro session by ID."""
    cursor = await db.execute(
        "SELECT id, sprint_id, name, status, created_at, completed_at "
        "FROM retro_sessions WHERE id = ?",
        (retro_id,),
    )
    row = await cursor.fetchone()
    if not row:
        return None

    return {
        "id": row["id"],
        "sprint_id": row["sprint_id"],
        "name": row["name"],
        "status": row["status"],
        "created_at": row["created_at"],
        "completed_at": row["completed_at"],
    }


async def get_cards(
    db: aiosqlite.Connection, retro_id: str
) -> list[dict[str, str | int | None]]:
    """Get all cards for a retro session, ordered by votes descending."""
    cursor = await db.execute(
        """
        SELECT id, retro_id, category, content, author_name, votes, created_at
        FROM retro_cards
        WHERE retro_id = ?
        ORDER BY votes DESC, created_at ASC
        """,
        (retro_id,),
    )
    rows = await cursor.fetchall()
    return [
        {
            "id": r["id"],
            "retro_id": r["retro_id"],
            "category": r["category"],
            "content": r["content"],
            "author_name": r["author_name"],
            "votes": r["votes"],
            "created_at": r["created_at"],
        }
        for r in rows
    ]


async def update_session_status(
    db: aiosqlite.Connection, retro_id: str, new_status: str
) -> dict[str, str | None] | None:
    """Update retro session status with lifecycle validation."""
    session = await get_session(db, retro_id)
    if not session:
        return None

    current = session["status"]
    valid_transitions = {
        "draft": {"active"},
        "active": {"completed"},
        "completed": set(),
    }
    if new_status not in valid_transitions.get(str(current), set()):
        raise ValueError(
            f"Cannot transition from '{current}' to '{new_status}'. "
            f"Valid: {valid_transitions.get(str(current), set())}"
        )

    completed_at = (
        datetime.now(timezone.utc).isoformat() if new_status == "completed" else None
    )

    await db.execute(
        "UPDATE retro_sessions SET status = ?, completed_at = ? WHERE id = ?",
        (new_status, completed_at, retro_id),
    )
    await db.commit()

    session["status"] = new_status
    session["completed_at"] = completed_at
    return session


async def create_card(
    db: aiosqlite.Connection,
    retro_id: str,
    category: str,
    content: str,
    author_name: str | None,
) -> dict[str, str | int | None]:
    """Submit a card to a retro session."""
    # Verify retro exists and is not completed
    session = await get_session(db, retro_id)
    if not session:
        raise ValueError(f"Retro session {retro_id} not found.")
    if session["status"] == "completed":
        raise ValueError("Cannot add cards to a completed retro session.")

    card_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    await db.execute(
        """
        INSERT INTO retro_cards (id, retro_id, category, content, author_name, votes, created_at)
        VALUES (?, ?, ?, ?, ?, 0, ?)
        """,
        (card_id, retro_id, category, content, author_name, now),
    )
    await db.commit()

    return {
        "id": card_id,
        "retro_id": retro_id,
        "category": category,
        "content": content,
        "author_name": author_name,
        "votes": 0,
        "created_at": now,
    }


async def vote_on_card(
    db: aiosqlite.Connection, card_id: str, voter_name: str
) -> dict[str, str | int]:
    """Vote on a card. Deduplicates by card_id + voter_name."""
    # Verify card exists
    cursor = await db.execute(
        "SELECT id, retro_id FROM retro_cards WHERE id = ?", (card_id,)
    )
    card_row = await cursor.fetchone()
    if not card_row:
        raise ValueError(f"Card {card_id} not found.")

    # Check retro is not completed
    session = await get_session(db, card_row["retro_id"])
    if session and session["status"] == "completed":
        raise ValueError("Cannot vote on cards in a completed retro session.")

    vote_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    try:
        await db.execute(
            "INSERT INTO card_votes (id, card_id, voter_name, created_at) VALUES (?, ?, ?, ?)",
            (vote_id, card_id, voter_name, now),
        )
        await db.execute(
            "UPDATE retro_cards SET votes = votes + 1 WHERE id = ?",
            (card_id,),
        )
        await db.commit()
    except aiosqlite.IntegrityError:
        raise ValueError(f"Voter '{voter_name}' has already voted on this card.")

    cursor = await db.execute(
        "SELECT votes FROM retro_cards WHERE id = ?", (card_id,)
    )
    row = await cursor.fetchone()
    return {"card_id": card_id, "votes": row["votes"]}
