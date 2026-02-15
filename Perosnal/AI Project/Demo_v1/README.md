# Data Annotation Platform — Demo v1

A working demo of a **data annotation platform** with Workspace → Project → Batch → Task → Annotation hierarchy, role-based access (Admin, Ops, Rater, Reviewer), FIFO queue with claim locking, and L1 → Review → Done pipeline. Built with **FastAPI** (backend) and **React** (frontend) with a dark-theme UI.

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm (or yarn/pnpm)

---

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API: **http://127.0.0.1:8000**
- OpenAPI docs: **http://127.0.0.1:8000/docs**
- Database: SQLite; schema and seed data are created on first run.

### 2. Frontend (development)

```bash
cd frontend
npm install
npm run dev
```

- App: **http://localhost:5173**
- Vite proxy forwards `/auth`, `/workspaces`, `/projects`, `/batches`, `/tasks`, `/queue`, `/docs`, `/openapi.json` to the backend at `http://127.0.0.1:8000`.

### 3. Login

- **Admin:** `admin@demo.com` / `admin123`
- **Ops / Rater / Reviewer:** `ops@demo.com`, `rater@demo.com`, `reviewer@demo.com` / `demo`

After login you can use Dashboard, **My Queue** (rater: claim and annotate tasks), and **Review Queue** (reviewer: approve or submit with edits).

---

## Production-Style Run (single process)

Build the frontend and serve it from FastAPI:

```bash
cd frontend
npm run build
cd ../backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then open **http://localhost:8000**. The API and the SPA are served from the same origin.

---

## Project Layout

```
Demo_v1/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app, lifespan, static serve
│   │   ├── config.py        # Settings (e.g. database_url)
│   │   ├── database.py      # SQLAlchemy engine, session, Base
│   │   ├── models.py        # User, Workspace, Project, Batch, Task, Annotation
│   │   ├── schemas.py       # Pydantic request/response
│   │   ├── auth.py          # JWT, bcrypt, get_current_user, role deps
│   │   └── routers/         # auth, workspaces, projects, batches, tasks, queue
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Login vs Layout; view state; role-based nav
│   │   ├── api.js           # API client, token, 401 logout
│   │   ├── index.css        # Dark theme variables + global styles
│   │   └── components/      # Login, Layout, Dashboard, RaterQueue, ReviewerQueue
│   ├── index.html
│   ├── package.json
│   └── vite.config.js      # Proxy to backend
├── docs/
│   ├── ARCHITECTURE.md      # High-level design, auth, queue, data model
│   └── PROPOSAL_FROM_DEMO.md # Proposal narrative and phase alignment
└── README.md               # This file
```

---

## Documentation

- **Architecture:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — request flow, authentication, queue/claim, data model, API overview.
- **Proposal narrative:** [docs/PROPOSAL_FROM_DEMO.md](docs/PROPOSAL_FROM_DEMO.md) — what the demo proves, tech stack, and how to use it for a new proposal (Phase 1/2/3).

---

## License

Internal/demo use. Align with your organization’s policy for any external or client use.
