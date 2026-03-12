"""Tests for sprint data pipeline endpoints."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator
from unittest.mock import AsyncMock, patch

import aiosqlite
import pytest
from httpx import ASGITransport, AsyncClient

from app.database import SCHEMA_SQL
from app.main import app
from app.services.jira_service import normalize_issue


# --- Test fixtures ---


@asynccontextmanager
async def make_test_db(db_path: str) -> AsyncGenerator[None, None]:
    """Create a test database and patch get_db to use it."""
    async with aiosqlite.connect(db_path) as db:
        await db.executescript(SCHEMA_SQL)
        await db.commit()

    @asynccontextmanager
    async def test_get_db() -> AsyncGenerator[aiosqlite.Connection, None]:
        conn = await aiosqlite.connect(db_path)
        conn.row_factory = aiosqlite.Row
        try:
            yield conn
        finally:
            await conn.close()

    with patch("app.routers.sprints.get_db", test_get_db):
        yield


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# --- Mock data ---

MOCK_SPRINT_INFO = {
    "id": 57582,
    "name": "R137 - RBI Sprint 137/1",
    "state": "active",
    "startDate": "2026-03-04T00:00:00.000Z",
    "endDate": "2026-03-17T00:00:00.000Z",
}

MOCK_JIRA_ISSUES_REST = [
    {
        "id": "4623995",
        "key": "ENG-873901",
        "fields": {
            "summary": "Stabilize MSSway - Add Test Case Cleanup",
            "status": {
                "name": "Open",
                "statusCategory": {"name": "To Do"},
            },
            "issuetype": {"name": "Task"},
            "priority": {"name": "Lowest"},
            "assignee": {
                "displayName": "Derek Johnson",
                "emailAddress": "djohnson@netskope.com",
            },
            "reporter": {"displayName": "Alice Smith"},
            "created": "2026-03-04T10:00:00.000Z",
            "updated": "2026-03-10T14:00:00.000Z",
        },
    },
    {
        "id": "4623996",
        "key": "ENG-873902",
        "fields": {
            "summary": "Fix auth token refresh race condition",
            "status": {
                "name": "Done",
                "statusCategory": {"name": "Done"},
            },
            "issuetype": {"name": "Bug"},
            "priority": {"name": "High"},
            "assignee": None,
            "reporter": {"displayName": "Bob Brown"},
            "created": "2026-03-05T09:00:00.000Z",
            "updated": "2026-03-11T16:00:00.000Z",
        },
    },
    {
        "id": "4623997",
        "key": "ENG-873903",
        "fields": {
            "summary": "Implement new dashboard widgets",
            "status": {
                "name": "In Progress",
                "statusCategory": {"name": "In Progress"},
            },
            "issuetype": {"name": "Story"},
            "priority": None,
            "assignee": {
                "displayName": "Charlie Davis",
                "emailAddress": "cdavis@netskope.com",
            },
            "reporter": None,
            "created": "2026-03-06T11:00:00.000Z",
            "updated": "2026-03-12T08:00:00.000Z",
        },
    },
]

MOCK_JIRA_ISSUE_MCP = {
    "id": "4623995",
    "key": "ENG-873901",
    "summary": "Stabilize-MSSway-Add Test Case Cleanup code to MS Sway",
    "created": "2026-01-07T08:45:55.553-0800",
    "updated": "2026-02-18T08:30:53.906-0800",
    "status": {
        "id": "1",
        "name": "Open",
        "category": {"id": 2, "key": "new", "name": "To Do"},
    },
    "issue_type": {"id": "3", "name": "Task"},
    "priority": {"id": "10000", "name": "Lowest"},
    "assignee": {
        "account_id": "60a8525f97f3d40070809a70",
        "display_name": "Derek Johnson",
        "email": "djohnson@netskope.com",
        "active": True,
    },
    "reporter": {
        "account_id": "60a8525f97f3d40070809a70",
        "display_name": "Derek Johnson",
        "email": "djohnson@netskope.com",
        "active": True,
    },
}


@pytest.fixture
def mock_jira() -> Any:
    """Mock JIRA API calls."""
    with patch(
        "app.routers.sprints.fetch_sprint_info",
        new_callable=AsyncMock,
        return_value=MOCK_SPRINT_INFO,
    ) as mock_info, patch(
        "app.routers.sprints.fetch_sprint_issues",
        new_callable=AsyncMock,
        return_value=MOCK_JIRA_ISSUES_REST,
    ) as mock_issues:
        yield mock_info, mock_issues


# --- Unit tests for normalize_issue ---


@pytest.mark.asyncio
async def test_normalize_rest_api_issue() -> None:
    """Test normalization of REST API format issues."""
    result = normalize_issue(MOCK_JIRA_ISSUES_REST[0])
    assert result["id"] == "4623995"
    assert result["issue_key"] == "ENG-873901"
    assert result["status"] == "Open"
    assert result["status_category"] == "To Do"
    assert result["issue_type"] == "Task"
    assert result["priority"] == "Lowest"
    assert result["assignee_name"] == "Derek Johnson"
    assert result["assignee_email"] == "djohnson@netskope.com"


@pytest.mark.asyncio
async def test_normalize_rest_api_issue_null_fields() -> None:
    """Test normalization handles null assignee/priority."""
    result = normalize_issue(MOCK_JIRA_ISSUES_REST[1])
    assert result["assignee_name"] is None
    assert result["assignee_email"] is None
    assert result["priority"] == "High"

    result2 = normalize_issue(MOCK_JIRA_ISSUES_REST[2])
    assert result2["priority"] is None
    assert result2["reporter_name"] is None


@pytest.mark.asyncio
async def test_normalize_mcp_issue() -> None:
    """Test normalization of MCP format issues."""
    result = normalize_issue(MOCK_JIRA_ISSUE_MCP)
    assert result["id"] == "4623995"
    assert result["issue_key"] == "ENG-873901"
    assert result["summary"] == "Stabilize-MSSway-Add Test Case Cleanup code to MS Sway"
    assert result["status"] == "Open"
    assert result["status_category"] == "To Do"
    assert result["issue_type"] == "Task"
    assert result["priority"] == "Lowest"
    assert result["assignee_name"] == "Derek Johnson"
    assert result["assignee_email"] == "djohnson@netskope.com"
    assert result["reporter_name"] == "Derek Johnson"


# --- API endpoint tests ---


@pytest.mark.asyncio
async def test_health(client: AsyncClient) -> None:
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_sync_sprint(
    client: AsyncClient, mock_jira: Any, tmp_path: Any
) -> None:
    """Test sprint sync endpoint with mocked JIRA data."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.get(
            "/api/sprints/sync",
            params={"board_id": "14955", "sprint_id": "57582"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "57582"
    assert data["name"] == "R137 - RBI Sprint 137/1"
    assert data["state"] == "active"
    assert data["stats"]["total"] == 3
    assert data["stats"]["by_status"]["To Do"] == 1
    assert data["stats"]["by_status"]["Done"] == 1
    assert data["stats"]["by_status"]["In Progress"] == 1
    assert data["stats"]["by_type"]["Task"] == 1
    assert data["stats"]["by_type"]["Bug"] == 1
    assert data["stats"]["by_type"]["Story"] == 1
    assert data["stats"]["completion_pct"] == 33.3


@pytest.mark.asyncio
async def test_get_sprint_issues_after_sync(
    client: AsyncClient, mock_jira: Any, tmp_path: Any
) -> None:
    """Test getting paginated issues after a sync."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        # Sync first
        resp = await client.get(
            "/api/sprints/sync",
            params={"board_id": "14955", "sprint_id": "57582"},
        )
        assert resp.status_code == 200

        # Query all issues
        resp = await client.get("/api/sprints/57582/issues")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert data["page"] == 1
        assert len(data["items"]) == 3

        # Filter by status category
        resp = await client.get(
            "/api/sprints/57582/issues",
            params={"status_category": "Done"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["issue_key"] == "ENG-873902"

        # Pagination
        resp = await client.get(
            "/api/sprints/57582/issues",
            params={"per_page": 2, "page": 1},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert len(data["items"]) == 2
        assert data["per_page"] == 2


@pytest.mark.asyncio
async def test_get_sprint_issues_not_found(
    client: AsyncClient, tmp_path: Any
) -> None:
    """Test 404 when sprint not synced yet."""
    db_path = str(tmp_path / "test.db")
    async with make_test_db(db_path):
        resp = await client.get("/api/sprints/99999/issues")
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_sync_sprint_jira_failure(client: AsyncClient) -> None:
    """Test 502 when JIRA API fails."""
    with patch(
        "app.routers.sprints.fetch_sprint_info",
        new_callable=AsyncMock,
        side_effect=Exception("Connection refused"),
    ):
        resp = await client.get(
            "/api/sprints/sync",
            params={"board_id": "14955", "sprint_id": "57582"},
        )
        assert resp.status_code == 502
        assert "Connection refused" in resp.json()["detail"]
