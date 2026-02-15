# Client Call Prep — Data Annotation Platform (Node.js, React, Express, AWS)

**Use this for your client call:** architecture, tech stack, team, scalability, AWS infra, and how you will deliver in the agreed timeline. All aligned with docs and proposal under `AI Project`.

---

## 1. Refined Introduction (Lead: Tanmay)

**Suggested script — keep it natural; adjust wording to your style.**

---

**Tanmay (opening):**

> "Thank you for the opportunity. We’ve been working with Anil for over two-and-a-half years and have delivered projects together in the past. We’re a group of freelancers who have worked end-to-end on similar engagements, so coordination and handoffs are something we’re used to.
>
> We’re flexible across the development lifecycle, but we’ve aligned ownership by expertise so delivery stays clear and on time. All of us have hands-on experience in AI-related work: I focus on ML, data science, and data engineering; Ashok and Abhishek have strong hands-on experience in Gen AI and ML as well.
>
> On this project, I’ll own client communication and internal coordination so that we deliver on time and with clear visibility for you.
>
> Ashok will lead architecture and end-to-end delivery—he has 8+ years of experience in full lifecycle development and system design. Abhishek will own full-stack implementation: backend, frontend, and database. Both have delivered similar orchestration projects with workflows, projects, and approval flows.
>
> We also have two more people on standby to join for DevOps and for frontend/database as we scale. So we’re set up to cover architecture, backend, frontend, and infra without bottlenecks."

---

**If asked “Why us?” or “Why this team?”:**

> "We’ve already delivered with Anil, we understand the domain, and we’re proposing the same stack and patterns you expect: Node.js, React, Express, and AWS. Our timeline and milestones are aligned with your 8-week target, and we’ve planned for the user and traffic scale we discussed."

---

## 2. Tech Stack & Versions (What We Will Build With)

Aligned with **Node.js, React, Express, AWS** as requested.

| Layer | Technology | Version / Notes |
|-------|------------|------------------|
| **Frontend** | React | 18.x (current LTS) |
| **Frontend styling** | Tailwind CSS | 3.x |
| **Frontend build** | Vite | 5.x (fast HMR, production bundles) |
| **Backend runtime** | Node.js | 20.x LTS |
| **Backend API** | Express.js | 4.x (REST, middleware, OpenAPI-ready) |
| **API deployment** | Option A: Express on **AWS ECS/Fargate** (containerized); Option B: **AWS Lambda** + serverless-express (serverless) | Same Express app; deploy target differs by infra choice |
| **Auth** | Okta (OIDC) + JWT | Industry standard; internal vs external separation |
| **Queue** | AWS SQS | FIFO queues for task ordering and no double-claim |
| **Transactional DB** | PostgreSQL | 15.x (RDS or Aurora); JSONB for flexible response schemas |
| **Document store** | MongoDB (optional) | For flexible annotation payloads if needed; else PostgreSQL JSONB only |
| **File storage** | AWS S3 | Private buckets; pre-signed URLs for secure asset access |
| **API gateway** | AWS API Gateway (REST) or ALB in front of ECS | Throttling, CORS, request validation |
| **CDN / edge** | AWS CloudFront | Static assets and optional API caching |
| **Security** | AWS WAF, Secrets Manager | WAF for rate limit/bot protection; secrets for DB and API keys |
| **CI/CD** | GitHub Actions | Build, test, deploy to staging/prod |
| **IaC** | AWS CDK or Terraform | Reproducible infra (VPC, ECS/Lambda, RDS, S3, queues) |

**One-liner for the call:**  
"We will build the backend in **Node.js 20 with Express.js**, the frontend in **React 18 with Tailwind**, and run everything on **AWS**—using **PostgreSQL** for core data, **SQS** for queueing, and **S3** for assets, with **Okta** for identity."

---

## 3. Architecture (High Level)

- **Users (browsers)** → **CloudFront** (HTTPS, caching) → **API Gateway / ALB** → **Node.js (Express)** on ECS or Lambda.
- **Express** handles REST routes: `/auth`, `/workspaces`, `/projects`, `/batches`, `/tasks`, `/queue` (claim, submit, list).
- **Queue:** Task “next” claim is backed by **SQS FIFO** (or DB-backed FIFO with **PostgreSQL** `SELECT ... FOR UPDATE SKIP LOCKED`) so only one rater gets a task.
- **Data:** **PostgreSQL** for users, workspaces, projects, batches, tasks, claim state; **S3** for task assets; signed URLs only, no public bucket.
- **Security:** Internal vs external separation (Okta groups/claims); WAF in front; secrets in Secrets Manager; no DB exposed to internet.

This matches the **Smart Factory** proposal: traffic controller (queue), deterministic locking, dual storage (Postgres + S3).

---

## 4. Scalability

| Concern | How we handle it |
|--------|-------------------|
| **Concurrent users** | Stateless Express; scale ECS tasks or Lambda concurrency; SQS buffers claim requests. Designed for **5,000–10,000+** concurrent users with same architecture. |
| **Queue throughput** | SQS FIFO supports 300 msg/s per queue; we can shard by batch/project (multiple queues) to scale. |
| **DB** | PostgreSQL connection pooling (e.g. PgBouncer or RDS Proxy); read replicas for reporting if needed. |
| **Assets** | S3 + CloudFront; no API in the hot path for file serving. |
| **Cost at rest** | If we use Lambda: pay-per-request, ~$0 when idle. If ECS: scale in at night/weekends to reduce cost. |

**For the call:**  
"We’ve designed for high concurrency: queue-based task distribution, stateless API, and DB connection pooling. The same architecture supports from hundreds to thousands of users without a re-architect."

---

## 5. Users & Traffic (From Your Docs)

- **Dummy data / testing:** 50 Indian users with hierarchy (Admin, Ops Lead, Ops, Manager, Reviewer, Rater) — see `Dummy_Data_50_Indian_Users.md`.
- **Production design:** Supports **internal (Ops, Admin)** and **external (Raters, Reviewers)**; data visibility: Admin sees all; others see only their assigned/claimable tasks.
- **Traffic:** Proposal and architecture support **5k user sim** (Week 7) and **10k+** with SQS and horizontal scaling.

**For the call:**  
"We’ve defined roles and hierarchy (including 50-user test data) and designed queues and visibility so it scales to your expected user and traffic numbers."

---

## 6. AWS Infrastructure (Summary)

| Component | AWS service | Purpose |
|----------|-------------|---------|
| Compute | ECS (Fargate) and/or Lambda | Run Node.js/Express API and queue consumers |
| API / Load | API Gateway or ALB | REST API, TLS, throttling |
| Queue | SQS (FIFO) | Task queue; no double-claim; order preserved |
| DB | RDS PostgreSQL (or Aurora) | Users, workspaces, projects, batches, tasks, annotations |
| Storage | S3 | Task assets; private; pre-signed URLs only |
| CDN | CloudFront | Frontend static + optional API cache |
| Security | WAF, Secrets Manager, IAM | WAF rules; DB/API secrets; least-privilege roles |
| CI/CD | GitHub Actions + (e.g.) ECR, ECS deploy | Build, test, deploy; infra via CDK/Terraform |

**For the call:**  
"We’ll run the app on AWS: ECS or Lambda for the API, RDS for PostgreSQL, SQS for the queue, S3 for files, and CloudFront and WAF at the edge. Infra will be defined as code (CDK or Terraform) and deployed via CI/CD."

---

## 7. How We Will Deliver in the Agreed Time (8 Weeks)

From the **Smart Factory** proposal and **Implementation_Plan** — same timeline and team size.

| Week | Focus | Outcomes |
|------|--------|----------|
| **1–2** | Infrastructure + Auth | AWS env (Staging); Node + Express app skeleton; Okta integration; DB (PostgreSQL) and S3; basic login and RBAC (internal vs external). |
| **3–6** | Queue + Task UI | SQS (or DB-backed) FIFO queue; claim API with deterministic locking; React Ops portal (project/batch list); React Rater portal (Next Task, annotate, submit); React Reviewer portal (review queue, approve/edit). Schema-driven task UI (text, image, single/multi-select, free-text). |
| **7** | E2E testing + Ops tools | End-to-end tests; 5k user sim (load test); Ops tools: batch upload, export (JSON/CSV + signed URLs), hold/pause. |
| **8** | UAT + handoff | Bug fixes from UAT; runbooks and dev setup doc; handoff and demo. |

**For the call:**  
"We’ll deliver in 8 weeks: Weeks 1–2 infra and auth, Weeks 3–6 the queue and all three portals (Ops, Rater, Reviewer) in React with Node/Express and AWS, Week 7 E2E and load test plus Ops tools, Week 8 UAT and handoff. We’ve already broken this down in our implementation plan and proposal."

---

## 8. Team (Quick Reference)

| Name | Role | Responsibility |
|------|------|----------------|
| **Tanmay** | Client lead & coordination | Client communication, prioritization, timely delivery, ML/DS/Data Engineering input |
| **Ashok** | Solution architect / E2E delivery | 8+ years; architecture, system design, end-to-end project delivery |
| **Abhishek** | Full-stack | Backend (Node/Express), frontend (React), database (PostgreSQL, S3) |
| **+2 standby** | DevOps, Frontend/DB | Join for DevOps and frontend/database scaling when needed |

All three have worked on **workflow/orchestration-style** projects (workflows, projects, approvals). Two additional resources on standby for DevOps and frontend/database.

---

## 9. React & Node.js — Why This Stack

- **React 18:** Component-based UI, good fit for Ops/Rater/Reviewer portals and schema-driven task forms; large talent pool and ecosystem.
- **Node.js + Express:** Single language (JavaScript/TypeScript) for frontend and backend; same team can own both; Express is well-known and REST/OpenAPI-friendly.
- **AWS:** Matches your existing cloud; serverless (Lambda) or containers (ECS) both work with Node; SQS, RDS, S3 are standard and scalable.

**For the call:**  
"We’re using React and Node/Express so we can move fast with one language across frontend and backend, and we’re building on AWS so the system scales and fits your existing cloud and security practices."

---

## 10. One-Page Cheat Sheet (Glance During Call)

| Topic | Key point |
|-------|-----------|
| **Stack** | Node.js 20, Express 4, React 18, Tailwind, PostgreSQL 15, SQS, S3, Okta, AWS (ECS/Lambda, RDS, CloudFront, WAF) |
| **Architecture** | Browser → CloudFront → API Gateway/ALB → Express (ECS/Lambda) → PostgreSQL + SQS + S3 |
| **Queue / locking** | SQS FIFO (or DB) + deterministic claim (no double-claim) |
| **Scale** | 5k–10k+ users; stateless API; queue-based; connection pooling |
| **Timeline** | 8 weeks: 1–2 infra/auth, 3–6 queue + 3 portals, 7 E2E + Ops tools, 8 UAT/handoff |
| **Team** | Tanmay (client/coordination), Ashok (architecture/E2E), Abhishek (full-stack), +2 standby (DevOps, frontend/DB) |
| **Delivery** | Same scope and timeline as proposal; phased milestones; we’ve delivered with Anil before |

---

*Source: AI Project docs (DEVELOPER_USER_GUIDE, PRD_Validation_Checklist, Tech_Stack, Team_Structure, Implementation_Plan, Dummy_Data), Smart Factory proposal (final PPT + Mermaid), and your intro notes.*
