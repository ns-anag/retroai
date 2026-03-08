# RetroAI — Project Intelligence

This file is read by every agent on every run. It contains the project context, conventions, and architecture that all agents must know.

---

## What is RetroAI?

RetroAI is an AI-powered retrospective dashboard for agile teams and management. It solves three core problems observed in real engineering teams:

1. **Low engagement in retros** — retros feel like a chore. RetroAI makes them feel like a **post-mission debrief** using a galactic war theme.
2. **No sprint context** — retro tools are disconnected from where work actually lives (JIRA). RetroAI pulls sprint data via the Atlassian MCP so the team has full context during the retro.
3. **Action items die** — no follow-through, no visibility. RetroAI creates JIRA tickets from retro outcomes and tracks their resolution.

---

## Theme: Galactic War

The entire product is themed around a **galactic war**:
- The **sprint** = a battle
- The **retro** = a post-mission debrief
- **Completed tickets** = victories
- **Blockers** = enemies
- **The team** = crew / soldiers
- **The facilitator** = Commander

This theme drives both the **UX/visual design** and the **AI's tone** when presenting insights. The Head of Product owns all naming decisions (category names, character names, copy).

---

## First Milestone

> **End-to-end Atlassian MCP flow**: Connect to JIRA → pull sprint data → surface it during a retro session.

This is the north star for the MVP. Everything else comes after.

---

## Active Sprint (Tracked for MVP)

We are tracking the **RBI Sprint** on the ENG board as the pilot sprint for RetroAI.

| Field | Value |
|-------|-------|
| **Board ID** | `14955` |
| **Board URL** | `https://netskope.atlassian.net/jira/software/c/projects/ENG/boards/14955` |
| **Sprint name** | `R137 - RBI Sprint 137/1` |
| **Sprint ID** | `57582` |
| **Project key** | `ENG` |
| **Dates** | Mar 4 – Mar 17, 2026 |

All sprint data pulled via Atlassian MCP must reference this sprint unless otherwise instructed.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript (strict), Vite, Tailwind CSS v3, TanStack Query v5, React Router v6, React Hook Form + Zod, Recharts, Lucide React |
| Backend | Python 3.12+, FastAPI (async), Pydantic v2 |
| Database | SQLite3 (MVP) → MongoDB (production) |
| AI | Anthropic Claude API — `claude-sonnet-4-6` for analysis |
| JIRA Integration | Atlassian MCP server (Docker) |
| Browser Testing | Chrome DevTools MCP |
| Package manager (FE) | pnpm |
| Package manager (BE) | uv |
| Infrastructure | Docker + Docker Compose (entire stack runs locally) |

---

## Project Structure

```
retroai/
├── .claude/
│   └── settings.local.json     # Permissions and MCP config
├── agents/                     # Agent instruction files
│   ├── CEO.md
│   ├── CTO.md
│   ├── HEAD_OF_PRODUCT.md
│   ├── PRODUCT_OWNER.md
│   ├── SENIOR_BACKEND_AI_LEAD.md
│   ├── SENIOR_FRONTEND_LEAD.md
│   ├── JUNIOR_BACKEND.md
│   └── JUNIOR_FRONTEND.md
├── frontend/                   # React app
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   │   ├── ui/             # Design system components
│   │   │   └── [feature]/
│   │   ├── api/                # TanStack Query hooks
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
├── backend/                    # Python FastAPI app
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   └── ai/
│   │       ├── client.py
│   │       ├── prompts/        # Prompt templates (.md files)
│   │       └── pipelines/
│   ├── tests/
│   └── pyproject.toml
├── docs/
│   ├── architecture/           # CTO's Architecture Design Documents
│   └── product/                # HoP's product docs, personas, roadmap
├── docker-compose.yml
├── CLAUDE.md                   # This file
└── README.md
```

---

## Docker Setup

The entire stack runs locally via Docker Compose:

```yaml
# docker-compose.yml (reference — CTO owns the actual file)
services:
  frontend:     # React/Vite dev server
  backend:      # Python/FastAPI
  atlassian-mcp: # Atlassian MCP server for JIRA integration
```

To start everything:
```bash
docker compose up
```

Frontend: `http://localhost:5173`
Backend: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

---

## GitHub Repository

**Repo:** `https://github.com/aloknag/retroai`

All code lives here. Every agent that touches code must work with this repo.

---

## GitHub Workflow (using `gh` CLI)

All agents use the **`gh` CLI** (pre-installed) to interact with GitHub. Do NOT use the GitHub API directly.

### Issues

```bash
# Create a GitHub issue
gh issue create --title "feat: add sprint summary card" --body "..." --label "frontend"

# View issue
gh issue view 42

# Close issue
gh issue close 42 --comment "Resolved in PR #45"
```

### Pull Requests

```bash
# Create a PR (from feature branch)
gh pr create --title "feat: sprint summary card" --body "..." --base main

# Transition to in-review (request review)
gh pr edit 45 --add-label "in-review"

# Merge and close
gh pr merge 45 --squash --delete-branch
```

### Branching convention

```
feature/<issue-number>-<short-description>   # e.g. feature/12-sprint-summary-card
fix/<issue-number>-<short-description>       # e.g. fix/18-loading-state
```

### Dual-tracker rule

Every piece of work has **two issue trackers in sync**:

| Tracker | Purpose | Who updates |
|---------|---------|-------------|
| **Paperclip issue** | Agent task assignment, status, comments, review chain | All agents via Paperclip API |
| **GitHub issue** | Code-linked record, PR references, external visibility | All agents via `gh` CLI |

When starting work:
1. Checkout the Paperclip issue → transition to `in_progress`
2. Create a GitHub issue (if not already exists) and reference it in the Paperclip comment
3. Create a feature branch from `main`

When submitting for review:
1. Open a PR on GitHub → link to the GitHub issue
2. Transition Paperclip issue to `in_review`
3. Comment on Paperclip issue with PR link

When work is approved and merged:
1. Merge PR on GitHub
2. Close GitHub issue
3. Transition Paperclip issue to `done`

---

## MCP Servers Available

| Server | Purpose | Used by |
|--------|---------|---------|
| **Atlassian MCP** | JIRA sprint data, create tickets, track action items | Backend agents |
| **Chrome DevTools MCP** | Browser automation, UI screenshots for evidence | Junior Frontend |
| **Memory MCP** | Shared knowledge graph across agents | All agents |

Atlassian MCP is configured in `.mcp.json` (gitignored). Connection details:
- `JIRA_URL` — `https://netskope.atlassian.net`
- `CONFLUENCE_URL` — `https://netskope.atlassian.net/wiki`
- `JIRA_USERNAME` / `CONFLUENCE_USERNAME` — `anag@netskope.com`
- API tokens — set in `.mcp.json` (do not commit)

---

## Org Chart

```
CEO  (claude-opus-4-6)
├── CTO  (claude-opus-4-6)
│   ├── Senior Backend / AI Lead  (claude-sonnet-4-6)
│   │   └── Junior Backend Engineer  (claude-sonnet-4-6)
│   └── Senior Frontend Lead  (claude-sonnet-4-6)
│       └── Junior Frontend Engineer  (claude-sonnet-4-6)
└── Head of Product  (claude-sonnet-4-6)
    └── Product Owner  (claude-sonnet-4-6)
```

**Key principles:**
- CTO and Head of Product are **peers** — they negotiate scope vs. technical feasibility as equals
- Senior Leads **review and mentor** juniors — no separate Reviewer role
- Product Owner **interfaces with the founder** — Head of Product works from structured briefs

---

## Review Chain (Junior Submissions)

Every junior submission must include **evidence** before review begins:

```
Junior posts: code + evidence (API responses OR screenshots)
    → Senior Lead: code quality review
    → CTO: architecture & security review
    → Head of Product: product acceptance (evidence vs. acceptance criteria)
All 3 must approve → issue closed
```

---

## Core Product Features (for context)

### Retro Session
- Galactic war themed post-mission debrief
- JIRA sprint data surfaced as context (via Atlassian MCP)
- Cards submitted by team members (format TBD by Head of Product)
- Upvote system — team votes on cards
- AI generates outcome-driven action items from top-voted cards
- Retro owner can edit AI suggestions before finalizing
- Any card can get a manual action item regardless of votes

### Action Items
- Created as JIRA tickets (via Atlassian MCP)
- Assigned to retro owner by default
- RetroAI tracks resolution status back from JIRA

### Leadership Dashboard
- Audience: Managers, Directors, VPs
- Rolled-up view across teams + drill-down to individual team
- Role-based scope (Manager = their teams, Director/VP = all teams under them)
- Action item closure rate over time
- Recurring blocker detection (same theme 3+ sprints = chronic issue flag)
- Team morale trend (derived from retro card sentiment)

---

## Conventions

- **Never hardcode secrets** — all credentials via environment variables
- **Evidence is non-negotiable** — juniors must post API responses or screenshots before review
- **Design doc before code** — CTO writes an Architecture Design Document before any significant feature
- **Small focused issues** — one issue = one feature or fix, not a multi-week epic
- **Commit often** — descriptive commit messages, work in small increments
