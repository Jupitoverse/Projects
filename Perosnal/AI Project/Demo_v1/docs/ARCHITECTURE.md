# Data Annotation Platform — Demo v1 Architecture

This document describes the high-level architecture of the Demo v1 application: request flow, authentication, queue/claim behavior, and data model. Use it for onboarding and as a reference when drafting a new proposal based on this demo.

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CLIENT (Browser)                                │
│  React (Vite) — SPA with dark theme; Dashboard, Rater Queue, Review Queue│
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTP / JSON (JWT in Authorization)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        BACKEND (FastAPI)                                 │
│  CORS │ Auth (JWT) │ Routers: /auth, /workspaces, /projects, /batches,   │
│       /tasks, /queue │ OpenAPI at /docs                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ SQLAlchemy ORM
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     DATABASE (SQLite for demo)                           │
│  users, workspaces, projects, batches, tasks, annotations                │
└─────────────────────────────────────────────────────────────────────────┘
```

- **Frontend:** React 18 + Vite. Single-page app with client-side routing; API calls go to the backend (dev: Vite proxy to `http://127.0.0.1:8000`; prod: same origin, FastAPI serves built `frontend/dist`).
- **Backend:** FastAPI. REST-style JSON APIs; JWT for authentication; role-based access (admin, ops, rater, reviewer).
- **Database:** SQLite (demo). Schema is ORM-driven; production would typically use PostgreSQL.

---

## 2. Request Flow

1. **Login:** Client POSTs `{ "email", "password" }` to `/auth/login`. Backend validates credentials, returns JWT and user (including `role`). Frontend stores token in `localStorage` and uses it in `Authorization: Bearer <token>` for all subsequent requests.
2. **Authenticated requests:** Each API call (except login) sends the JWT. Backend decodes it and attaches `current_user`; routers use dependencies like `require_ops`, `require_rater`, `require_reviewer` where needed.
3. **401 handling:** If the backend returns 401, the frontend clears the token and redirects to login (page reload).

---

## 3. Authentication & Authorization

| Concept | Implementation |
|--------|----------------|
| **Identity** | Email + password; password hashed with bcrypt. |
| **Token** | JWT (e.g. HS256); payload includes user id and role; expiry configurable. |
| **Roles** | `admin`, `ops`, `rater`, `reviewer`. Stored on `User.role`. |
| **Guards** | `get_current_user` (valid JWT → user). `require_ops`, `require_rater`, `require_reviewer` restrict endpoints by role. |
| **Login API** | `POST /auth/login` (JSON body). `GET /auth/me` returns current user. |

---

## 4. Queue & Claim Flow

- **FIFO:** Tasks are ordered by creation time when fetching “next” task.
- **Claim:** `GET /queue/next?batch_id=...` returns the next unclaimed task in the batch, sets `task.claimed_by_id` and `task.claimed_at`, and returns the task. Only one user can hold a claim on a task at a time.
- **Rater flow:** Rater calls “Get next task” → receives task → annotates (e.g. sentiment + notes) → `POST /queue/tasks/{id}/submit` with response. Task moves to “Review” stage and is no longer claimed by the rater.
- **Reviewer flow:** Reviewer sees tasks in “Review” via `GET /queue/review`. For each task they can approve or submit with edits via `POST /queue/review/{id}/approve` or `POST /queue/review/{id}/submit`. Task can then move to “Done” or back to L1 as per business logic.
- **My tasks:** `GET /queue/my-tasks` returns tasks currently claimed by the current user (so they can resume or cancel).

---

## 5. Data Model

Hierarchy and main fields:

```
User
  id, email, hashed_password, full_name, role, created_at

Workspace
  id, name, description, created_at
  └── Project (workspace_id)
        id, workspace_id, name, description, pipeline_stages (JSON), response_schema (JSON), created_at
        └── Batch (project_id)
              id, project_id, name, created_at
              └── Task (batch_id)
                    id, batch_id, status, pipeline_stage, content (JSON), claimed_by_id, claimed_at, created_at
                    └── Annotation (task_id, user_id)
                          id, task_id, user_id, response (JSON), pipeline_stage, created_at
```

- **Workspace → Project → Batch → Task:** Standard containment; used for listing and filtering (e.g. tasks by batch).
- **Task:** `content` holds the item to annotate (e.g. `{ "text": "..." }`). `status` and `pipeline_stage` drive queue and review behavior. `claimed_by_id` / `claimed_at` implement claim locking.
- **Annotation:** One annotation per (task, user, pipeline_stage) in this demo; `response` is JSON (e.g. sentiment + notes). L1 rater creates L1 annotation; reviewer can create/update review-level annotation.

---

## 6. API Overview

| Area | Endpoints | Notes |
|------|-----------|--------|
| **Auth** | `POST /auth/login`, `GET /auth/me` | JSON login; JWT required for `/me`. |
| **Workspaces** | CRUD under `/workspaces` | List, create, get, update, delete. |
| **Projects** | CRUD under `/projects` | Scoped by workspace. |
| **Batches** | CRUD under `/batches` | Scoped by project. |
| **Tasks** | List/create/bulk under `/tasks`; `PATCH /tasks/{id}` for stage | Filter by batch_id, status; sort. |
| **Queue** | `GET /queue/next`, `GET /queue/my-tasks`, `POST /queue/tasks/{id}/submit`, `GET /queue/review`, `POST /queue/review/{id}/approve`, `POST /queue/review/{id}/submit` | Claim, submit, review. |

OpenAPI spec is available at `/docs` (Swagger UI) and `/openapi.json`.

---

## 7. Frontend Structure

- **Entry:** `index.html` → `main.jsx` → `App.jsx`. Global dark theme in `index.css` (CSS variables for colors, fonts).
- **Auth state:** Token and user stored after login; `App.jsx` shows either `Login` or `Layout` (sidebar + main content). View state: `dashboard` | `rater` | `reviewer`; visibility of “My Queue” and “Review Queue” is role-based.
- **API client:** `api.js` — `api(path, options)` adds `Authorization` header and handles 401 (logout + reload).
- **Screens:** Dashboard (workspaces, projects, batches, task counts), Rater Queue (get next, my tasks, annotate form), Reviewer Queue (tasks in review, approve/submit with edits).

---

## 8. Deployment Notes (for proposal)

- **Development:** Run backend (`uvicorn app.main:app --reload` from `backend`) and frontend (`npm run dev` from `frontend`); frontend proxy forwards `/auth`, `/workspaces`, etc., to backend.
- **Production-style:** Build frontend (`npm run build`), then run FastAPI; app serves `frontend/dist` at `/` and `/assets/*`, and exposes API under same origin. No separate static server required for the SPA.
- **Database:** Replace SQLite with PostgreSQL (or another DB) by changing `database_url` in config and ensuring driver; schema can remain as-is or be migrated with Alembic.
- **Secrets:** JWT secret and DB URL should come from environment variables in production; no secrets in repo.

This architecture aligns with the PRD’s Workspace → Project → Batch → Task → Annotation model, FIFO queue, claim locking, and distinct Rater/Reviewer/Ops roles, and can be extended in a full proposal (e.g. workflows, consensus, benchmarks, SSO, blob storage) as per Phase 2/3 of the Implementation Plan.
