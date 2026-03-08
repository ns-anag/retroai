# RetroAI

> AI-powered retrospective dashboard for agile teams — galactic war themed.

---

## What is RetroAI?

RetroAI turns sprint retrospectives from a chore into a **post-mission debrief**. The sprint was a battle. Now it's time to debrief.

It solves three problems common in engineering teams:

1. **Low engagement** — retros feel pointless. RetroAI's galactic war theme makes them feel like a war room debrief.
2. **No context** — retro tools are disconnected from where work lives. RetroAI pulls your JIRA sprint data directly into the session.
3. **Action items die** — good intentions, no follow-through. RetroAI generates JIRA tickets from retro outcomes and tracks whether they actually get resolved.

---

## Features

- 🚀 **Galactic war theme** — sprint = battle, retro = post-mission debrief, blockers = enemies, victories = completed tickets
- 🔗 **JIRA integration** — sprint data, slow tickets, dropped items surfaced automatically via Atlassian MCP
- 🗳️ **Voting system** — team upvotes cards they feel strongly about
- 🤖 **AI action items** — Claude converts top-voted cards into outcome-driven JIRA tickets
- 📊 **Leadership dashboard** — rolled-up view of team health, action item closure rate, recurring blockers, morale trends

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | Python 3.12, FastAPI |
| Database | SQLite3 (MVP) → MongoDB |
| AI | Anthropic Claude API |
| JIRA | Atlassian MCP (Docker) |
| Infrastructure | Docker Compose |

---

## Project Structure

```
retroai/
├── CLAUDE.md          # Project context for AI agents
├── agents/            # Agent instruction files (org chart)
├── frontend/          # React app
├── backend/           # Python/FastAPI app
└── docs/              # Architecture docs, product specs
```

---

## The Org

RetroAI is built by an autonomous agent company running on [Paperclip](https://github.com/paperclipai/paperclip).

```
CEO
├── CTO
│   ├── Senior Backend / AI Lead
│   │   └── Junior Backend Engineer
│   └── Senior Frontend Lead
│       └── Junior Frontend Engineer
└── Head of Product
    └── Product Owner
```

---

## Status

🚧 **In development** — First milestone: end-to-end JIRA sprint data in a retro session via Atlassian MCP.
