from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone

import aiosqlite
from fastapi import APIRouter, HTTPException, Query

from app.database import get_db
from app.schemas.sprint import (
    SprintIssueResponse,
    SprintIssuesPageResponse,
    SprintStats,
    SprintSummaryResponse,
)
from app.services.jira_service import (
    fetch_sprint_info,
    fetch_sprint_issues,
    normalize_issue,
)

router = APIRouter(prefix="/api/sprints", tags=["sprints"])


@router.get("/sync", response_model=SprintSummaryResponse)
async def sync_sprint(
    board_id: str = Query(..., description="JIRA board ID"),
    sprint_id: str = Query(..., description="JIRA sprint ID"),
) -> SprintSummaryResponse:
    """Fetch sprint data from JIRA via REST API and cache in SQLite."""
    try:
        sprint_info = await fetch_sprint_info(sprint_id)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to fetch sprint info from JIRA: {exc}",
        ) from exc

    try:
        raw_issues = await fetch_sprint_issues(sprint_id, board_id)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to fetch sprint issues from JIRA: {exc}",
        ) from exc

    now = datetime.now(timezone.utc).isoformat()
    issues = [normalize_issue(raw) for raw in raw_issues]

    async with get_db() as db:
        await db.execute(
            """
            INSERT OR REPLACE INTO sprints
                (id, board_id, name, state, start_date, end_date, fetched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(sprint_info.get("id", sprint_id)),
                board_id,
                sprint_info.get("name", ""),
                sprint_info.get("state", "unknown"),
                sprint_info.get("startDate"),
                sprint_info.get("endDate"),
                now,
            ),
        )

        await db.execute(
            "DELETE FROM sprint_issues WHERE sprint_id = ?",
            (str(sprint_info.get("id", sprint_id)),),
        )

        for issue in issues:
            await db.execute(
                """
                INSERT INTO sprint_issues
                    (id, sprint_id, issue_key, summary, status,
                     status_category, issue_type, priority,
                     assignee_name, assignee_email, reporter_name,
                     created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    issue["id"],
                    str(sprint_info.get("id", sprint_id)),
                    issue["issue_key"],
                    issue["summary"],
                    issue["status"],
                    issue["status_category"],
                    issue["issue_type"],
                    issue["priority"],
                    issue["assignee_name"],
                    issue["assignee_email"],
                    issue["reporter_name"],
                    issue["created_at"],
                    issue["updated_at"],
                ),
            )

        await db.commit()

    stats = _compute_stats(issues)

    return SprintSummaryResponse(
        id=str(sprint_info.get("id", sprint_id)),
        board_id=board_id,
        name=sprint_info.get("name", ""),
        state=sprint_info.get("state", "unknown"),
        start_date=sprint_info.get("startDate"),
        end_date=sprint_info.get("endDate"),
        fetched_at=now,
        stats=stats,
    )


@router.get("/{sprint_id}/issues", response_model=SprintIssuesPageResponse)
async def get_sprint_issues(
    sprint_id: str,
    status_category: str | None = Query(None, description="Filter by status category"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=200, description="Items per page"),
) -> SprintIssuesPageResponse:
    """Return paginated cached issues for a sprint."""
    async with get_db() as db:
        # Check sprint exists
        row = await db.execute(
            "SELECT id FROM sprints WHERE id = ?", (sprint_id,)
        )
        if not await row.fetchone():
            raise HTTPException(
                status_code=404,
                detail=f"Sprint {sprint_id} not found. Sync first.",
            )

        # Build query
        where = "WHERE sprint_id = ?"
        params: list[str | int] = [sprint_id]
        if status_category:
            where += " AND status_category = ?"
            params.append(status_category)

        # Count total
        count_row = await db.execute(
            f"SELECT COUNT(*) FROM sprint_issues {where}", params
        )
        total = (await count_row.fetchone())[0]

        # Fetch page
        offset = (page - 1) * per_page
        query_params: list[str | int] = [*params, per_page, offset]
        cursor = await db.execute(
            f"""
            SELECT id, issue_key, summary, status, status_category,
                   issue_type, priority, assignee_name, assignee_email
            FROM sprint_issues
            {where}
            ORDER BY updated_at DESC
            LIMIT ? OFFSET ?
            """,
            query_params,
        )
        rows = await cursor.fetchall()

    items = [
        SprintIssueResponse(
            id=r["id"],
            issue_key=r["issue_key"],
            summary=r["summary"],
            status=r["status"],
            status_category=r["status_category"],
            issue_type=r["issue_type"],
            priority=r["priority"],
            assignee_name=r["assignee_name"],
            assignee_email=r["assignee_email"],
        )
        for r in rows
    ]

    return SprintIssuesPageResponse(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
    )


def _compute_stats(issues: list[dict[str, str | None]]) -> SprintStats:
    """Compute sprint statistics from a list of normalized issues."""
    total = len(issues)
    status_counter = Counter(i["status_category"] for i in issues)
    type_counter = Counter(i["issue_type"] for i in issues)
    done_count = status_counter.get("Done", 0)
    completion_pct = round((done_count / total) * 100, 1) if total > 0 else 0.0

    return SprintStats(
        total=total,
        by_status=dict(status_counter),
        by_type=dict(type_counter),
        completion_pct=completion_pct,
    )
