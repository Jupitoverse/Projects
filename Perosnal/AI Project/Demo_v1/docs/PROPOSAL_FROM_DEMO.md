# Proposal Narrative Based on Demo v1 — Data Annotation Platform

This document provides a **proposal-oriented narrative** derived from the Demo v1 implementation. It is intended to support a new proposal (e.g. for a client or internal stakeholder) by summarizing what the demo proves, the technology choices, and how it maps to a phased delivery plan. It aligns with the existing **Data Annotation Platform Proposal v4** and the **Implementation Plan** under `AI Project/Planning/`.

---

## 1. Executive Summary

We have built a **working demo (Demo v1)** of a data annotation platform that demonstrates end-to-end flow: **Workspace → Project → Batch → Task → Annotation**, with **role-based access** (Admin, Ops, Rater, Reviewer), **FIFO task queue with claim locking**, and **L1 → Review → Done** pipeline stages. The demo uses a **FastAPI backend** and **React frontend** with a **dark-theme UI**, and is designed so that a full proposal can extend this foundation with additional features (consensus, benchmarks, SSO, blob storage, advanced Ops tooling) in clearly defined phases.

---

## 2. What the Demo Proves

- **Core data model:** Hierarchical structure (Workspace, Project, Batch, Task, Annotation) is implemented and exposed via REST APIs with OpenAPI documentation.
- **Authentication & roles:** Login with email/password, JWT-based auth, and role-based visibility (Dashboard for all; Rater queue for raters; Review queue for reviewers; Ops capabilities can be extended).
- **Queue behavior:** Raters claim the next available task (FIFO); one task per claim; no double-claim. Submissions move tasks to Review; reviewers can approve or submit with edits.
- **Task content & annotations:** Tasks carry JSON content (e.g. text); annotations store structured responses (e.g. sentiment + notes) per pipeline stage, supporting the PRD’s response-schema concept.
- **Production-ready stack:** FastAPI (async, automatic OpenAPI), React (component-based, maintainable), and a single deployment path (FastAPI serving the built SPA) simplify operations and future scaling.

---

## 3. Technology Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| **Backend** | FastAPI (Python 3.10+) | High performance, automatic OpenAPI, type hints, easy to extend with more routers and background jobs. |
| **Frontend** | React 18 + Vite | Fast dev experience, modern React, easy to add schema-driven forms and more portals later. |
| **Database** | SQLite (demo) → PostgreSQL (production) | Same ORM (SQLAlchemy); swap connection string and add migrations (e.g. Alembic) for production. |
| **Auth** | JWT + bcrypt | Stateless, suitable for Phase 1; Okta/SSO can be added in Phase 2 as in the Implementation Plan. |
| **UI** | Dark theme, CSS variables | Consistent look and feel; variables allow future theming or white-labeling. |

---

## 4. Alignment with Proposal v4 and Implementation Plan

- **Phase 1 (MVP):** The demo covers Phase 1 essentials: core data & API (Workspace, Project, Batch, Task, Annotation), pipeline stages (L1, Review, Done), FIFO queue with claim locking, login and roles (Ops, Rater, Reviewer, Admin), and basic Rater and Reviewer portals. Not yet in demo: configurable workflow graphs, blob storage/signed URLs, and full Ops upload/export UI — these are natural Phase 1 extensions in a proposal.
- **Phase 2:** Proposal can explicitly call out: consensus and benchmarks, linters, time tracking, batch upload/export UI, Okta SSO, audit logging, and rater levels/qualifications — all building on the same backend/frontend stack.
- **Phase 3 (Optional):** Drafts/autosave, advanced assignment strategies, Ops dashboards, pre/post-processing hooks — can be listed as optional scope with estimates.

The **Developer User Guide** (workflow nodes, work queues, visibility) describes a more general workflow model; the demo implements a **linear pipeline** subset that matches the PRD and can be extended to full workflows in a later phase.

---

## 5. Scope for a New Proposal

A new proposal can position the demo as **Phase 0 / Proof of Concept** and define:

1. **Phase 1 — MVP (e.g. 4–6 weeks):**  
   - Harden demo: PostgreSQL, env-based config, optional Alembic migrations.  
   - Add: blob storage (e.g. S3/Azure) and signed URLs for task assets; configurable response schema per project; basic Ops UI for project/batch/task list and pipeline controls.  
   - Deliverables: staging environment, OpenAPI, developer setup doc, end-to-end flow with no double-claim and FIFO verified.

2. **Phase 2 — Operational (e.g. 4–6 weeks after Phase 1):**  
   - Consensus (N annotations per task), benchmarks/golden tasks, linter framework, time tracking.  
   - Ops: upload/export UI, reset/archive, tags, rater levels, Okta SSO, audit logging.  
   - Deliverables: P1 requirements in staging, documentation and tests.

3. **Phase 3 — Optional (SOW-dependent):**  
   - Drafts/autosave, advanced assignment, Ops analytics, pre/post-processing, prelabels/LLM assist.

Timeline and team size can be estimated from the Implementation Plan and **Planning/Resources_Needed.md** / **Team_Structure.md**.

---

## 6. Deliverables from This Repo (for Proposal Attachment)

- **Codebase:** `Demo_v1/` (backend + frontend) with README and run instructions.
- **Architecture:** `docs/ARCHITECTURE.md` — high-level design, request flow, auth, queue/claim, data model, API overview.
- **This document:** `docs/PROPOSAL_FROM_DEMO.md` — narrative for proposal, scope, and phase alignment.

These artifacts demonstrate technical feasibility and provide a clear basis for a new proposal (e.g. Word/PDF) that references the demo and the phased plan above.
