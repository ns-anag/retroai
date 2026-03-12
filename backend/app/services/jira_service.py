"""JIRA service — fetches sprint data via JIRA REST API or Atlassian MCP.

Supports two data source modes:
1. JIRA REST API (when JIRA_USERNAME and JIRA_API_TOKEN are set)
2. MCP response format (when data is fed from the Atlassian MCP server)

The normalize functions handle both response formats.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def _jira_auth() -> tuple[str, str]:
    """Return basic auth tuple for JIRA API."""
    return (settings.jira_username, settings.jira_api_token)


def _jira_base_url() -> str:
    return settings.jira_url.rstrip("/")


def has_jira_credentials() -> bool:
    """Check if direct JIRA REST API credentials are available."""
    return bool(settings.jira_username and settings.jira_api_token)


async def fetch_sprint_info(sprint_id: str) -> dict[str, Any]:
    """Fetch sprint metadata from JIRA agile API."""
    url = f"{_jira_base_url()}/rest/agile/1.0/sprint/{sprint_id}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(url, auth=_jira_auth())
        resp.raise_for_status()
        return resp.json()


async def fetch_sprint_issues(
    sprint_id: str, board_id: str
) -> list[dict[str, Any]]:
    """Fetch all issues in a sprint, paginating through all results."""
    all_issues: list[dict[str, Any]] = []
    start_at = 0
    max_results = 50

    async with httpx.AsyncClient(timeout=60.0) as client:
        while True:
            url = (
                f"{_jira_base_url()}/rest/agile/1.0/board/{board_id}"
                f"/sprint/{sprint_id}/issue"
            )
            params = {
                "startAt": start_at,
                "maxResults": max_results,
                "fields": (
                    "summary,status,issuetype,priority,"
                    "assignee,reporter,created,updated"
                ),
            }
            resp = await client.get(url, auth=_jira_auth(), params=params)
            resp.raise_for_status()
            data = resp.json()

            issues = data.get("issues", [])
            all_issues.extend(issues)

            total = data.get("total", 0)
            start_at += len(issues)

            logger.info(
                "Fetched %d/%d issues for sprint %s",
                len(all_issues),
                total,
                sprint_id,
            )

            if start_at >= total or not issues:
                break

    return all_issues


def normalize_issue(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize a JIRA issue into our DB schema shape.

    Handles both REST API format and MCP response format:
    - REST API: fields.status.statusCategory.name, fields.issuetype, assignee.displayName
    - MCP: status.category.name, issue_type, assignee.display_name
    """
    # Detect format: MCP returns flat fields, REST API nests under "fields"
    if "fields" in raw:
        return _normalize_rest_api_issue(raw)
    return _normalize_mcp_issue(raw)


def _normalize_rest_api_issue(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize a JIRA REST API issue response."""
    fields = raw["fields"]
    status = fields.get("status", {})
    issue_type = fields.get("issuetype", {})
    priority = fields.get("priority")
    assignee = fields.get("assignee")
    reporter = fields.get("reporter")

    return {
        "id": str(raw["id"]),
        "issue_key": raw["key"],
        "summary": fields.get("summary", ""),
        "status": status.get("name", "Unknown"),
        "status_category": status.get("statusCategory", {}).get(
            "name", "Unknown"
        ),
        "issue_type": issue_type.get("name", "Unknown"),
        "priority": priority.get("name") if priority else None,
        "assignee_name": assignee.get("displayName") if assignee else None,
        "assignee_email": (
            assignee.get("emailAddress") if assignee else None
        ),
        "reporter_name": reporter.get("displayName") if reporter else None,
        "created_at": fields.get("created"),
        "updated_at": fields.get("updated"),
    }


def _normalize_mcp_issue(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize an Atlassian MCP issue response."""
    status = raw.get("status", {})
    category = status.get("category", {})
    issue_type = raw.get("issue_type", {})
    priority = raw.get("priority")
    assignee = raw.get("assignee")
    reporter = raw.get("reporter")

    return {
        "id": str(raw["id"]),
        "issue_key": raw["key"],
        "summary": raw.get("summary", ""),
        "status": status.get("name", "Unknown"),
        "status_category": category.get("name", "Unknown"),
        "issue_type": issue_type.get("name", "Unknown") if issue_type else "Unknown",
        "priority": priority.get("name") if priority else None,
        "assignee_name": (
            assignee.get("display_name") if assignee else None
        ),
        "assignee_email": assignee.get("email") if assignee else None,
        "reporter_name": (
            reporter.get("display_name") if reporter else None
        ),
        "created_at": raw.get("created"),
        "updated_at": raw.get("updated"),
    }
