# MVP Architecture Design Document — End-to-End Atlassian MCP Flow

## Status: Approved

## Problem Statement

RetroAI's first milestone requires an end-to-end flow: connect to JIRA via the Atlassian MCP server, pull sprint data for a given board/sprint, and surface that data in a retro session UI. Today the repo is greenfield — no backend, frontend, or infrastructure exists.

This ADD defines the architecture for the entire MVP: data flow, API contracts, database schema, Docker topology, and implementation breakdown.

## Non-Goals

- **User authentication / multi-tenancy** — MVP is single-team, single-user. Auth comes later.
- **AI-powered analysis** — Claude integration for generating action items is a follow-on milestone.
- **Action item creation in JIRA** — write-back to JIRA is out of scope for this milestone.
- **Leadership dashboard** — aggregated views across teams come after the core retro flow works.
- **MongoDB migration** — SQLite3 is sufficient for MVP.
- **Confluence integration** — JIRA only for now.
- **Real-time collaboration** — no WebSocket/SSE for multi-user retro sessions yet.

## Proposed Design

### High-Level Architecture

```
┌──────────────┐      ┌──────────────┐      ┌───────────────────┐
│   Frontend   │ HTTP  │   Backend    │ MCP  │  Atlassian MCP    │
│  React/Vite  │◄────►│  FastAPI     │◄────►│  Server (Docker)  │
│  :5173       │      │  :8000       │      │                   │
└──────────────┘      └──────┬───────┘      └───────────────────┘
                             │
                       ┌─────▼─────┐
                       │  SQLite3  │
                       │  (volume) │
                       └───────────┘
```

**Data flow:**
1. User opens the app → frontend requests sprint data from backend API
2. Backend calls Atlassian MCP to fetch sprint issues from JIRA
3. Backend normalizes the JIRA response, caches it in SQLite, and returns it to frontend
4. Frontend renders the sprint context (ticket summary, status breakdown, assignees) in the retro session view

### Components & Responsibilities

#### Backend (FastAPI — Python 3.12+)

| Module | Responsibility |
|--------|---------------|
| `app/main.py` | FastAPI app factory, CORS, lifespan (DB init) |
| `app/config.py` | `pydantic-settings` config: DB path, MCP connection, JIRA defaults |
| `app/database.py` | `aiosqlite` connection manager, schema init on startup |
| `app/models/` | SQLAlchemy-free — raw SQL + Pydantic models for domain objects |
| `app/schemas/sprint.py` | Pydantic v2 schemas for sprint/issue API I/O |
| `app/schemas/retro.py` | Pydantic v2 schemas for retro session, cards, votes |
| `app/routers/sprints.py` | `/api/sprints` endpoints — fetch & cache sprint data |
| `app/routers/retros.py` | `/api/retros` endpoints — CRUD retro sessions, cards, votes |
| `app/services/jira_service.py` | Atlassian MCP client — calls MCP tools, normalizes responses |
| `app/services/retro_service.py` | Business logic for retro sessions |

#### Frontend (React 18 + TypeScript)

| Module | Responsibility |
|--------|---------------|
| `src/main.tsx` | App entry, React Router, TanStack Query provider |
| `src/pages/RetroSessionPage.tsx` | Main retro session view — sprint context + card board |
| `src/pages/SprintSelectPage.tsx` | Pick board/sprint before starting a retro |
| `src/components/sprint/SprintSummary.tsx` | Sprint stats: total tickets, status breakdown, completion % |
| `src/components/sprint/TicketList.tsx` | Scrollable list of sprint tickets with status badges |
| `src/components/retro/CardBoard.tsx` | Three-column retro board (went well / improve / action) |
| `src/components/retro/CardForm.tsx` | Submit new retro card (React Hook Form + Zod) |
| `src/components/retro/VoteButton.tsx` | Upvote button on cards |
| `src/components/ui/` | Reusable design system: Button, Card, Badge, Input, etc. |
| `src/api/sprints.ts` | TanStack Query hooks for sprint endpoints |
| `src/api/retros.ts` | TanStack Query hooks for retro endpoints |
| `src/types/` | Shared TypeScript types mirroring backend schemas |

### Data Model (SQLite3)

```sql
-- Cached sprint data from JIRA (refreshed on demand)
CREATE TABLE sprints (
    id TEXT PRIMARY KEY,                -- JIRA sprint ID (e.g. "57582")
    board_id TEXT NOT NULL,             -- JIRA board ID (e.g. "14955")
    name TEXT NOT NULL,                 -- e.g. "R137 - RBI Sprint 137/1"
    state TEXT NOT NULL,                -- "active", "closed", "future"
    start_date TEXT,                    -- ISO 8601
    end_date TEXT,                      -- ISO 8601
    fetched_at TEXT NOT NULL            -- When we last pulled from JIRA
);

-- Cached issues from JIRA sprint
CREATE TABLE sprint_issues (
    id TEXT PRIMARY KEY,                -- JIRA issue ID
    sprint_id TEXT NOT NULL REFERENCES sprints(id),
    issue_key TEXT NOT NULL,            -- e.g. "ENG-873901"
    summary TEXT NOT NULL,
    status TEXT NOT NULL,               -- e.g. "Open", "In Progress", "Done"
    status_category TEXT NOT NULL,      -- "To Do", "In Progress", "Done"
    issue_type TEXT NOT NULL,           -- "Task", "Bug", "Story", etc.
    priority TEXT,                      -- "Highest", "High", "Medium", "Low", "Lowest"
    assignee_name TEXT,
    assignee_email TEXT,
    reporter_name TEXT,
    created_at TEXT,
    updated_at TEXT
);

CREATE INDEX idx_sprint_issues_sprint ON sprint_issues(sprint_id);
CREATE INDEX idx_sprint_issues_status ON sprint_issues(status_category);

-- Retro sessions
CREATE TABLE retro_sessions (
    id TEXT PRIMARY KEY,                -- UUID
    sprint_id TEXT NOT NULL REFERENCES sprints(id),
    name TEXT NOT NULL,                 -- e.g. "Sprint 137/1 Debrief"
    status TEXT NOT NULL DEFAULT 'draft', -- draft, active, completed
    created_at TEXT NOT NULL,
    completed_at TEXT
);

-- Retro cards submitted by participants
CREATE TABLE retro_cards (
    id TEXT PRIMARY KEY,                -- UUID
    retro_id TEXT NOT NULL REFERENCES retro_sessions(id),
    category TEXT NOT NULL,             -- "went_well", "to_improve", "action_item"
    content TEXT NOT NULL,
    author_name TEXT,                   -- Free text for MVP (no user accounts)
    votes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE INDEX idx_retro_cards_retro ON retro_cards(retro_id);

-- Vote tracking (simple dedup by author for MVP)
CREATE TABLE card_votes (
    id TEXT PRIMARY KEY,                -- UUID
    card_id TEXT NOT NULL REFERENCES retro_cards(id),
    voter_name TEXT NOT NULL,           -- Free text for MVP
    created_at TEXT NOT NULL,
    UNIQUE(card_id, voter_name)
);
```

### API Contract

#### Sprint Endpoints

```
GET /api/sprints/sync?board_id={boardId}&sprint_id={sprintId}
```
Triggers a fetch from Atlassian MCP, caches results in SQLite. Returns the sprint summary.

**Response 200:**
```json
{
  "id": "57582",
  "board_id": "14955",
  "name": "R137 - RBI Sprint 137/1",
  "state": "active",
  "start_date": "2026-03-04T00:00:00Z",
  "end_date": "2026-03-17T00:00:00Z",
  "fetched_at": "2026-03-12T18:00:00Z",
  "stats": {
    "total": 385,
    "by_status": { "To Do": 120, "In Progress": 95, "Done": 170 },
    "by_type": { "Task": 200, "Bug": 80, "Story": 105 },
    "completion_pct": 44.2
  }
}
```

```
GET /api/sprints/{sprintId}/issues?status_category={category}&page={n}&per_page={n}
```
Returns paginated cached issues for a sprint.

**Response 200:**
```json
{
  "items": [
    {
      "id": "4623995",
      "issue_key": "ENG-873901",
      "summary": "Stabilize-MSSway-Add Test Case Cleanup code",
      "status": "Open",
      "status_category": "To Do",
      "issue_type": "Task",
      "priority": "Lowest",
      "assignee_name": "Derek Johnson",
      "assignee_email": "djohnson@netskope.com"
    }
  ],
  "total": 385,
  "page": 1,
  "per_page": 50
}
```

#### Retro Session Endpoints

```
POST /api/retros
```
Create a new retro session linked to a sprint.

**Request:**
```json
{
  "sprint_id": "57582",
  "name": "Sprint 137/1 Debrief"
}
```

**Response 201:** Full retro session object.

```
GET /api/retros/{retroId}
```
Get retro session with sprint context and cards.

```
POST /api/retros/{retroId}/cards
```
Submit a retro card.

**Request:**
```json
{
  "category": "went_well",
  "content": "CI pipeline was green all sprint",
  "author_name": "Alice"
}
```

```
POST /api/retros/{retroId}/cards/{cardId}/vote
```
Vote on a card.

**Request:**
```json
{
  "voter_name": "Bob"
}
```

```
PATCH /api/retros/{retroId}
```
Update retro status (e.g., draft -> active -> completed).

### Atlassian MCP Usage

The backend's `jira_service.py` communicates with the Atlassian MCP server. For the MVP, we use two MCP tools:

| MCP Tool | Purpose | When Called |
|----------|---------|------------|
| `jira_get_sprints_from_board` | List sprints on a board (active/closed/future) | Sprint selection page — let user pick a sprint |
| `jira_get_sprint_issues` | Fetch all issues in a sprint (paginated, up to 50/page) | Sprint sync — pull full issue list, paginate through all pages |

**MCP Communication Pattern:**

The backend does NOT run MCP as a library. The Atlassian MCP server runs as a separate Docker container. The backend communicates with it via **stdio over Docker exec** or via an **HTTP bridge**.

For MVP simplicity, the backend uses **subprocess calls** to invoke the MCP server's Docker container:

```python
# Simplified — jira_service.py
import subprocess, json

async def fetch_sprint_issues(sprint_id: str, start_at: int = 0) -> dict:
    """Call Atlassian MCP to get sprint issues."""
    result = subprocess.run(
        ["docker", "exec", "retroai-atlassian-mcp-1", ...],
        capture_output=True, text=True
    )
    return json.loads(result.stdout)
```

**Alternative (preferred if feasible):** Use the MCP Python SDK (`mcp` package) to connect to the MCP server via stdio transport directly. This is cleaner and avoids shelling out to Docker. The Senior Backend Lead should evaluate this during implementation.

### Sequence Flow — Sprint Sync

1. User navigates to Sprint Select page
2. Frontend calls `GET /api/sprints/sync?board_id=14955&sprint_id=57582`
3. Backend `jira_service` calls Atlassian MCP `jira_get_sprint_issues` with sprint_id=57582
4. MCP returns page 1 (up to 50 issues). Backend loops, fetching all pages (385 total issues)
5. Backend upserts sprint + issues into SQLite
6. Backend computes stats (by_status, by_type, completion_pct) from cached data
7. Backend returns sprint summary with stats to frontend
8. Frontend renders SprintSummary component

### Sequence Flow — Retro Session

1. User creates a retro session linked to a synced sprint
2. Frontend calls `POST /api/retros` with sprint_id
3. Backend creates retro_session row, returns session object
4. User opens the retro session page
5. Frontend loads retro (cards) + sprint context (issues/stats) in parallel
6. Participants submit cards via `POST /api/retros/{id}/cards`
7. Participants vote via `POST /api/retros/{id}/cards/{cardId}/vote`
8. Facilitator completes the retro via `PATCH /api/retros/{id}` status=completed

### Docker Compose Topology

```yaml
services:
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    volumes:
      - ./frontend:/app
      - /app/node_modules
    environment:
      - VITE_API_URL=http://localhost:8000
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - retroai-db:/app/data
    environment:
      - DATABASE_PATH=/app/data/retroai.db
      - JIRA_URL=${JIRA_URL}
      - JIRA_USERNAME=${JIRA_USERNAME}
      - JIRA_API_TOKEN=${JIRA_API_TOKEN}
    depends_on:
      - atlassian-mcp

  atlassian-mcp:
    image: ghcr.io/sooperset/mcp-atlassian:latest
    environment:
      - JIRA_URL=${JIRA_URL}
      - JIRA_USERNAME=${JIRA_USERNAME}
      - JIRA_API_TOKEN=${JIRA_API_TOKEN}
    stdin_open: true

volumes:
  retroai-db:
```

## Alternatives Considered

### 1. Direct Atlassian REST API instead of MCP
**Rejected.** MCP is already decided per project requirements. It provides a standardized tool interface and handles auth/pagination concerns. The MCP server is maintained upstream.

### 2. MongoDB from day one
**Rejected.** SQLite is simpler for local-only MVP. No separate DB container needed. Migration to MongoDB is planned for when we go multi-user / multi-team.

### 3. Server-Sent Events for real-time retro updates
**Deferred.** MVP uses polling via TanStack Query's `refetchInterval`. Real-time is a follow-on feature when multi-user sessions are supported.

### 4. Embedding JIRA data directly (no cache)
**Rejected.** A sprint has 385 issues. Fetching from JIRA every time the page loads would be slow and hit rate limits. Caching in SQLite with a manual sync trigger is the right tradeoff for MVP.

## Open Questions

1. **MCP communication transport:** Should the backend use the MCP Python SDK (stdio transport) or shell out to Docker exec? The Senior Backend Lead should prototype both and pick the simpler path.
2. **Sprint issue pagination limit:** The pilot sprint has 385 issues. Should we cap the UI at showing top N issues (e.g., 50 most recently updated) or show all with virtual scrolling?
3. **Card categories:** The Head of Product owns the final category names (galactic war themed). Using `went_well`, `to_improve`, `action_item` as placeholders. These will be renamed.

## Risks

| Risk | Mitigation |
|------|-----------|
| Atlassian MCP server instability or breaking changes | Pin Docker image version; add error handling and retry logic in jira_service |
| Large sprint (385 issues) causes slow sync | Paginate MCP calls; show progress indicator; cache aggressively |
| SQLite concurrent writes during retro (multiple card submissions) | SQLite WAL mode handles moderate concurrency; sufficient for single-team MVP |
| MCP server Docker networking issues | Docker Compose internal network; test connectivity in CI |

## Implementation Breakdown

### Phase 1: Backend — Sprint Data Pipeline (Senior Backend / AI Lead)
- Project scaffolding: FastAPI app, config, database init
- Implement `jira_service.py` — connect to Atlassian MCP, fetch sprint issues
- Implement sprint router — sync and query endpoints
- SQLite schema + migrations
- Tests with mocked MCP responses
- Dockerfile for backend

### Phase 2: Frontend — Sprint Context UI (Senior Frontend Lead)
- Project scaffolding: Vite + React + TypeScript + Tailwind
- Design system foundation (ui/ components)
- Sprint select page + sprint summary component
- Sprint issue list with filtering
- TanStack Query hooks for sprint API
- Dockerfile for frontend

### Phase 3: Retro Session Flow (Both Leads)
- Backend: retro session CRUD, cards, votes
- Frontend: retro session page, card board, card form, voting
- Integration testing end-to-end

### Phase 4: Docker Compose & Integration
- docker-compose.yml with all three services
- End-to-end smoke test: sync sprint -> create retro -> submit cards -> vote
