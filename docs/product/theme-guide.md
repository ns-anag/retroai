# RetroAI Galactic War Theme Guide

> **Owner:** Head of Product
> **Status:** Active
> **Version:** 1.0
> **Last updated:** 2026-03-12

This document defines all themed naming conventions, copy, tone, and UX language for RetroAI. Every screen, AI output, and notification must follow this guide. Engineers and designers should reference this as the single source of truth for product copy.

---

## Core Metaphor

| Real Concept | Themed Name | Notes |
|---|---|---|
| Sprint | **Mission** | Each sprint is a discrete mission with objectives |
| Retrospective | **Debrief** | Post-mission debrief where the crew reviews what happened |
| Retro session (active) | **Debrief in Progress** | While the session is live |
| Sprint backlog | **Mission Orders** | The work planned for the mission |
| Completed tickets | **Victories** | Objectives achieved |
| Incomplete/carried-over tickets | **Unfinished Objectives** | Work that didn't get done |
| Blockers | **Hostiles** | Forces that prevented progress |
| Bugs | **System Malfunctions** | Things that broke |
| Team | **Crew** | The people doing the work |
| Team member | **Operative** | Individual contributor |
| Facilitator | **Commander** | Person running the debrief |
| Scrum Master / PM | **Mission Control** | Supporting role |
| Manager (leadership dashboard) | **Fleet Admiral** | Oversees multiple crews |
| Organization | **Fleet** | The entire org |
| Action item | **Standing Order** | A directive that must be carried out |
| JIRA board | **War Table** | Where missions are planned |
| Project | **Campaign** | A collection of related missions |

---

## Retro Card Categories

These replace the traditional "went well / to improve / action items" columns:

| Traditional | Themed Name | Icon Suggestion | Description (shown as helper text) |
|---|---|---|---|
| What went well | **Victories** | Shield / Medal | What we conquered this mission. Celebrate the wins. |
| What didn't go well | **Casualties** | Skull / Explosion | Where we took damage. What went wrong or hurt us. |
| What to improve | **Reconnaissance** | Radar / Telescope | Intel for the next mission. What should we do differently. |

**Why these three:**
- **Victories** keeps the positive energy and recognition.
- **Casualties** is direct and visceral — it makes problems feel real without corporate softening like "areas for improvement."
- **Reconnaissance** frames improvement as intelligence-gathering, forward-looking and strategic rather than blame-oriented.

Action items are not a card category. They are generated (by AI or manually) from voted cards and become **Standing Orders**.

---

## Session States

| State | Themed Name | UI Label |
|---|---|---|
| Not started | **Mission Briefing** | Preparing Debrief |
| Accepting cards | **Transmissions Open** | Submit Your Intel |
| Voting phase | **Tactical Review** | Vote on Priority Targets |
| AI analysis | **Intelligence Processing** | Analyzing Field Data... |
| Review & edit action items | **Orders Draft** | Review Standing Orders |
| Finalized | **Debrief Complete** | Mission Debrief Filed |

---

## AI Voice & Tone

The AI speaks as the ship's **Intelligence Officer** — analytical, concise, slightly formal but not robotic. Think military intelligence briefing, not chatbot.

### Principles
1. **Direct** — No hedging. "Three hostiles were flagged" not "It seems like there might have been some blockers."
2. **Data-driven** — Always cite the sprint data. "4 of 12 objectives completed" not "the mission had mixed results."
3. **Forward-looking** — End with actionable intel, not just summaries.
4. **Respectful** — The AI respects the crew. No condescension. No blame assignment to individuals.

### Example AI Outputs

**Sprint summary (opening the debrief):**
> Mission R137-1 Complete. 8 of 14 objectives achieved. 2 hostiles identified: deployment pipeline failure (3 days lost) and unclear acceptance criteria on ENG-4521. 4 objectives carried to next mission. Morale assessment: mixed signals — victories in API integration offset by repeated environment issues.

**Action item generation:**
> Standing Order #1: Establish deployment pipeline health check before each mission launch.
> *Source: 4 crew members flagged deployment failures under Casualties. Hostile recurrence: 2nd consecutive mission.*
>
> Standing Order #2: Require acceptance criteria sign-off before objective enters active mission.
> *Source: 3 votes on reconnaissance card "stories lack clear done criteria."*

**Empty state (no cards submitted yet):**
> Transmissions quiet. No field reports received yet. Commander, your crew awaits the signal.

---

## UI Copy Reference

### Navigation & Headers

| Element | Copy |
|---|---|
| App title | **RetroAI** (no theme override — brand stays clean) |
| Main nav: retro list | **Debriefs** |
| Main nav: dashboard | **Fleet Command** |
| Main nav: settings | **Ship Systems** |
| Session header | **Mission Debrief: [Sprint Name]** |
| Card submission header | **File Your Report** |
| Voting header | **Tactical Review** |
| Action items header | **Standing Orders** |

### Sprint Selection Page

| Element | Copy |
|---|---|
| Page title | **Select Mission** |
| Sprint card label | **Mission [Sprint Name]** |
| Sprint dates | **Mission Window: [start] - [end]** |
| Sprint goal | **Primary Objective** |
| Completed count | **Victories: X of Y** |
| No sprints found | **No missions detected. Check your War Table connection.** |

### Card Submission Form

| Element | Copy |
|---|---|
| Placeholder text (Victories) | What did we conquer this mission? |
| Placeholder text (Casualties) | Where did we take damage? |
| Placeholder text (Reconnaissance) | What intel do we need for next mission? |
| Submit button | **Transmit** |
| Anonymous toggle label | **Encrypt Sender** |
| Character limit hint | **[X] characters remaining in transmission** |

### Voting Phase

| Element | Copy |
|---|---|
| Instruction text | **Review incoming transmissions. Mark priority targets for the briefing.** |
| Vote button | **Flag** (verb, as in flagging for priority) |
| Votes remaining | **[X] flags remaining** |
| No votes used | **No flags deployed yet.** |

### Action Items / Standing Orders

| Element | Copy |
|---|---|
| Section header | **Standing Orders** |
| AI-generated label | **Intel-Generated** |
| Manual label | **Commander-Issued** |
| Create JIRA ticket button | **Deploy to War Table** |
| Ticket created confirmation | **Order deployed. Tracking on the War Table.** |
| Assignee label | **Assigned Operative** |
| Due date label | **Deadline** |

### Onboarding / JIRA Connection

| Element | Copy |
|---|---|
| Page title | **Connect to the War Table** |
| Subtitle | **Link your Atlassian instance to pull mission data.** |
| JIRA URL field label | **War Table URL** |
| API token field label | **Access Code** |
| Test connection button | **Establish Uplink** |
| Connection success | **Uplink established. War Table online.** |
| Connection failure | **Uplink failed. Verify your access code and try again.** |

### Error States & Empty States

| Scenario | Copy |
|---|---|
| Generic error | **System malfunction. Our engineers have been notified.** |
| 404 / not found | **Sector empty. Nothing at these coordinates.** |
| No retros yet | **No debriefs on record. Start your first mission debrief.** |
| No action items | **No standing orders issued. The crew is awaiting directives.** |
| No team members | **No crew detected. Invite operatives to join the mission.** |
| Session expired | **Transmission window closed. This debrief has been filed.** |
| Loading state | **Scanning...** |
| AI processing | **Intelligence Officer analyzing field data...** |

---

## Achievement / Milestone Names (Future — Phase 2+)

| Achievement | Themed Name | Trigger |
|---|---|---|
| First retro completed | **First Contact** | Complete your first debrief |
| All action items closed | **Mission Accomplished** | All standing orders from a debrief resolved |
| 5 retros completed | **Veteran Crew** | 5 debriefs filed |
| Zero casualties reported | **Flawless Victory** | A debrief with no Casualties cards |
| Recurring blocker resolved | **Hostile Neutralized** | A blocker flagged 3+ sprints is finally resolved |

---

## Leadership Dashboard Copy

| Element | Copy |
|---|---|
| Dashboard title | **Fleet Command** |
| Team overview card | **Crew Status: [Team Name]** |
| Action item closure rate | **Order Completion Rate** |
| Morale trend | **Crew Morale Index** |
| Recurring blocker alert | **Persistent Hostile Detected** |
| Drill-down link | **View Crew Debrief** |
| Org-wide summary | **Fleet-Wide Situation Report** |
| No data available | **Insufficient field data. More debriefs required for analysis.** |

---

## What NOT to Theme

Some things should stay clear and functional:

- **Login / signup** — Standard auth flow. No theme.
- **Account settings** — Email, password, billing. Keep it plain.
- **Legal / privacy** — No theme in legal text.
- **Accessibility labels** — Screen reader text should be descriptive and literal, not themed.
- **API error codes / technical logs** — Keep technical for debugging.
- **RetroAI brand name** — Always "RetroAI", never themed.

---

## Tone Spectrum

The theme should feel like a **fun military briefing**, not a grim war simulation.

| Too Serious | Just Right | Too Silly |
|---|---|---|
| "Casualties sustained in sector 7" | "Where did we take damage?" | "Oopsie woopsie, the code went boom!" |
| "DEFCON 1: Critical failure detected" | "Hostile detected: deployment pipeline" | "Uh oh, looks like a boo-boo!" |
| "Operatives are ordered to comply" | "Review standing orders for next mission" | "Time to do the thingy!" |

**Target tone: Confident, slightly wry, never grim.** Think Top Gun briefing room, not Saving Private Ryan.

---

## Usage Rules for Engineers

1. **Always check this guide** before writing UI copy. Do not invent new themed terms.
2. **Use the themed term consistently** — don't mix "sprint" and "mission" in the same view.
3. **Helper text can be more casual** — tooltips and placeholders can lean lighter.
4. **AI outputs follow the Intelligence Officer voice** — see the AI Voice section above.
5. **When in doubt, ask the Head of Product** before adding new themed terminology.
6. **Accessibility first** — `aria-label` and `title` attributes should use clear, non-themed language (e.g., `aria-label="Submit retrospective card"` not `aria-label="Transmit field report"`).
