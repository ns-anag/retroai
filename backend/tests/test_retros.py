"""Tests for retro session CRUD endpoints."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

import aiosqlite
import pytest
from httpx import ASGITransport, AsyncClient

from app.database import SCHEMA_SQL
from app.main import app


@asynccontextmanager
async def make_test_db(db_path: str) -> AsyncGenerator[None, None]:
    """Create a test database with schema and a synced sprint, patch get_db."""
    async with aiosqlite.connect(db_path) as db:
        await db.executescript(SCHEMA_SQL)
        # Seed a sprint so retros can reference it
        await db.execute(
            """
            INSERT INTO sprints (id, board_id, name, state, start_date, end_date, fetched_at)
            VALUES ('57582', '14955', 'R137 - RBI Sprint 137/1', 'active',
                    '2026-03-04T00:00:00Z', '2026-03-17T00:00:00Z', '2026-03-12T18:00:00Z')
            """,
        )
        await db.commit()

    @asynccontextmanager
    async def test_get_db() -> AsyncGenerator[aiosqlite.Connection, None]:
        conn = await aiosqlite.connect(db_path)
        conn.row_factory = aiosqlite.Row
        try:
            yield conn
        finally:
            await conn.close()

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr("app.routers.retros.get_db", test_get_db)
        yield


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# --- Create retro session ---


@pytest.mark.asyncio
async def test_create_retro_session(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Sprint 137/1 Debrief"},
        )
    assert resp.status_code == 201
    data = resp.json()
    assert data["sprint_id"] == "57582"
    assert data["name"] == "Sprint 137/1 Debrief"
    assert data["status"] == "draft"
    assert data["cards"] == []
    assert data["completed_at"] is None


@pytest.mark.asyncio
async def test_create_retro_missing_sprint(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.post(
            "/api/retros",
            json={"sprint_id": "99999", "name": "Nonexistent Sprint Debrief"},
        )
    assert resp.status_code == 404


# --- Get retro session ---


@pytest.mark.asyncio
async def test_get_retro_session(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Sprint 137/1 Debrief"},
        )
        retro_id = create_resp.json()["id"]

        resp = await client.get(f"/api/retros/{retro_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == retro_id
    assert data["name"] == "Sprint 137/1 Debrief"


@pytest.mark.asyncio
async def test_get_retro_not_found(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.get("/api/retros/nonexistent-id")
    assert resp.status_code == 404


# --- Submit cards ---


@pytest.mark.asyncio
async def test_submit_card(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={
                "category": "victories",
                "content": "CI pipeline was green all sprint",
                "author_name": "Alice",
            },
        )
    assert resp.status_code == 201
    data = resp.json()
    assert data["category"] == "victories"
    assert data["content"] == "CI pipeline was green all sprint"
    assert data["author_name"] == "Alice"
    assert data["votes"] == 0


@pytest.mark.asyncio
async def test_submit_card_to_nonexistent_retro(
    client: AsyncClient, tmp_path: Any
) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.post(
            "/api/retros/nonexistent/cards",
            json={
                "category": "victories",
                "content": "Test",
                "author_name": "Alice",
            },
        )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_submit_card_invalid_category(
    client: AsyncClient, tmp_path: Any
) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={
                "category": "invalid_category",
                "content": "Test",
            },
        )
    assert resp.status_code == 422


# --- Voting ---


@pytest.mark.asyncio
async def test_vote_on_card(client: AsyncClient, tmp_path: Any) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        card_resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "casualties", "content": "Deploy process", "author_name": "Alice"},
        )
        card_id = card_resp.json()["id"]

        # First vote
        resp = await client.post(
            f"/api/retros/{retro_id}/cards/{card_id}/vote",
            json={"voter_name": "Bob"},
        )
    assert resp.status_code == 201
    assert resp.json()["votes"] == 1


@pytest.mark.asyncio
async def test_vote_dedup(client: AsyncClient, tmp_path: Any) -> None:
    """Same voter cannot vote twice on the same card."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        card_resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "victories", "content": "Great teamwork"},
        )
        card_id = card_resp.json()["id"]

        # First vote
        resp1 = await client.post(
            f"/api/retros/{retro_id}/cards/{card_id}/vote",
            json={"voter_name": "Bob"},
        )
        assert resp1.status_code == 201

        # Duplicate vote
        resp2 = await client.post(
            f"/api/retros/{retro_id}/cards/{card_id}/vote",
            json={"voter_name": "Bob"},
        )
    assert resp2.status_code == 409


@pytest.mark.asyncio
async def test_multiple_voters(client: AsyncClient, tmp_path: Any) -> None:
    """Different voters can each vote once on the same card."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        card_resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "casualties", "content": "Standups too long"},
        )
        card_id = card_resp.json()["id"]

        await client.post(
            f"/api/retros/{retro_id}/cards/{card_id}/vote",
            json={"voter_name": "Alice"},
        )
        resp = await client.post(
            f"/api/retros/{retro_id}/cards/{card_id}/vote",
            json={"voter_name": "Bob"},
        )
    assert resp.status_code == 201
    assert resp.json()["votes"] == 2


# --- Status transitions ---


@pytest.mark.asyncio
async def test_status_transitions(client: AsyncClient, tmp_path: Any) -> None:
    """Test full lifecycle: draft -> active -> completed."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        # draft -> active
        resp = await client.patch(
            f"/api/retros/{retro_id}",
            json={"status": "active"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "active"

        # active -> completed
        resp = await client.patch(
            f"/api/retros/{retro_id}",
            json={"status": "completed"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "completed"
        assert resp.json()["completed_at"] is not None


@pytest.mark.asyncio
async def test_invalid_status_transition(client: AsyncClient, tmp_path: Any) -> None:
    """Cannot skip from draft to completed."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        resp = await client.patch(
            f"/api/retros/{retro_id}",
            json={"status": "completed"},
        )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_cannot_add_card_to_completed_retro(
    client: AsyncClient, tmp_path: Any
) -> None:
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Debrief"},
        )
        retro_id = create_resp.json()["id"]

        await client.patch(f"/api/retros/{retro_id}", json={"status": "active"})
        await client.patch(f"/api/retros/{retro_id}", json={"status": "completed"})

        resp = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "victories", "content": "Late card"},
        )
    assert resp.status_code == 400


# --- Full flow ---


@pytest.mark.asyncio
async def test_full_retro_flow(client: AsyncClient, tmp_path: Any) -> None:
    """End-to-end: create session, submit cards, vote, complete, verify."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        # 1. Create session
        create_resp = await client.post(
            "/api/retros",
            json={"sprint_id": "57582", "name": "Sprint 137/1 Debrief"},
        )
        assert create_resp.status_code == 201
        retro_id = create_resp.json()["id"]

        # 2. Activate
        await client.patch(f"/api/retros/{retro_id}", json={"status": "active"})

        # 3. Submit cards
        card1 = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "victories", "content": "CI was green", "author_name": "Alice"},
        )
        card2 = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "casualties", "content": "Standups too long", "author_name": "Bob"},
        )
        card3 = await client.post(
            f"/api/retros/{retro_id}/cards",
            json={"category": "reconnaissance", "content": "Shorten standups to 10min"},
        )
        card1_id = card1.json()["id"]
        card2_id = card2.json()["id"]

        # 4. Vote
        await client.post(
            f"/api/retros/{retro_id}/cards/{card2_id}/vote",
            json={"voter_name": "Alice"},
        )
        await client.post(
            f"/api/retros/{retro_id}/cards/{card2_id}/vote",
            json={"voter_name": "Charlie"},
        )
        await client.post(
            f"/api/retros/{retro_id}/cards/{card1_id}/vote",
            json={"voter_name": "Bob"},
        )

        # 5. Complete
        complete_resp = await client.patch(
            f"/api/retros/{retro_id}", json={"status": "completed"}
        )
        assert complete_resp.status_code == 200

        # 6. Verify final state
        get_resp = await client.get(f"/api/retros/{retro_id}")
        data = get_resp.json()

    assert data["status"] == "completed"
    assert data["completed_at"] is not None
    assert len(data["cards"]) == 3
    # Cards ordered by votes desc — card2 (2 votes) first, card1 (1 vote) second
    assert data["cards"][0]["votes"] == 2
    assert data["cards"][0]["content"] == "Standups too long"
    assert data["cards"][1]["votes"] == 1
    assert data["cards"][1]["content"] == "CI was green"
    assert data["cards"][2]["votes"] == 0
