from __future__ import annotations

from pydantic import BaseModel


class SprintIssueResponse(BaseModel):
    id: str
    issue_key: str
    summary: str
    status: str
    status_category: str
    issue_type: str
    priority: str | None = None
    assignee_name: str | None = None
    assignee_email: str | None = None


class SprintStats(BaseModel):
    total: int
    by_status: dict[str, int]
    by_type: dict[str, int]
    completion_pct: float


class SprintSummaryResponse(BaseModel):
    id: str
    board_id: str
    name: str
    state: str
    start_date: str | None = None
    end_date: str | None = None
    fetched_at: str
    stats: SprintStats


class SprintIssuesPageResponse(BaseModel):
    items: list[SprintIssueResponse]
    total: int
    page: int
    per_page: int
