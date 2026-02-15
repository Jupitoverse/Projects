# 🎯 Indian AI Spectrum - Jobverse (Job Hunt Portal)

## Project Vision
A comprehensive job hunting ecosystem for Indian IT/AI/STEM professionals - the ultimate one-stop destination for career growth, job search, and international opportunities.

---

## 📋 PROJECT PHASES

### Phase 1: Foundation & Data Architecture (Week 1-2)
- [ ] Project setup & folder structure
- [ ] Database schema design (PostgreSQL/SQLite)
- [ ] Core data models
- [ ] Basic Flask/FastAPI backend
- [ ] Admin panel for data management

### Phase 2: Data Collection & Scraping (Week 3-5)
- [ ] Company data scraper (Google Maps, LinkedIn, Glassdoor)
- [ ] Job portals integration (Naukri, LinkedIn, Indeed)
- [ ] Remote job websites scraper
- [ ] Agency listings collection
- [ ] Roadmap & resources curation

### Phase 3: Core Features (Week 6-8)
- [ ] User authentication & profiles
- [ ] Company database with search/filter
- [ ] Job listings aggregator
- [ ] Roadmap pages for each role
- [ ] Resource library

### Phase 4: Advanced Features (Week 9-11)
- [ ] Referral system
- [ ] Country migration guides
- [ ] Interview Q&A database
- [ ] Review & rating system
- [ ] AI-powered recommendations

### Phase 5: Polish & Launch (Week 12)
- [ ] Dark theme UI refinement
- [ ] Performance optimization
- [ ] SEO implementation
- [ ] Analytics integration
- [ ] Beta testing & launch

---

## 🏗️ ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                      FRONTEND (React/Next.js)                │
│  Dark Theme • Responsive • SEO Optimized • PWA Ready        │
├─────────────────────────────────────────────────────────────┤
│                      API LAYER (FastAPI)                     │
│  REST APIs • Authentication • Rate Limiting • Caching       │
├─────────────────────────────────────────────────────────────┤
│                    BUSINESS LOGIC LAYER                      │
│  Recommendations • Matching • Search • Analytics            │
├─────────────────────────────────────────────────────────────┤
│                      DATA LAYER                              │
│  PostgreSQL • Redis Cache • Elasticsearch • S3 Storage      │
├─────────────────────────────────────────────────────────────┤
│                    SCRAPING SERVICES                         │
│  Scheduled Jobs • Proxy Rotation • Rate Limiting            │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 DATABASE SCHEMA OVERVIEW

### Core Entities:
1. **Users** - Profiles, preferences, saved items
2. **Companies** - Master company data with all metadata
3. **Jobs** - Job listings from all sources
4. **Roadmaps** - Career paths with skills & resources
5. **Resources** - Courses, tutorials, channels
6. **Countries** - Migration info, visa details
7. **Agencies** - Recruitment & immigration agencies
8. **Reviews** - User reviews for companies
9. **Referrals** - Referral requests & connections
10. **Interviews** - Q&A database by company/role

---

## 📁 FOLDER STRUCTURE (Jobverse)

```
Jobverse/
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── models/
│   │   └── main.py
│   ├── data/seeds/
│   ├── scrapers/
│   └── requirements.txt
├── frontend/
│   ├── css/
│   ├── js/
│   └── *.html
├── docs/                    # All documentation
│   ├── AUTH_SETUP.md
│   ├── DATABASE_SETUP.md
│   ├── PRODUCT_VISION.md
│   └── PROJECT_PLAN.md
├── scripts/                 # One-time scripts
│   └── run_create_admin.bat
├── firsttimesetup.bat       # First-time setup on new machine
├── start.bat                # Start backend + frontend
└── README.md
```

---

## 🚀 RUNNING THE PROJECT

- **First time:** Run `firsttimesetup.bat` from project root (installs deps, inits DB, creates super admin).
- **Every time:** Run `start.bat` to start backend (port 8000) and frontend server (e.g. port 5500).
- **Super admin:** Email `abhi@indianaispectrum.com`, password `Abhi@2906`. Create/update via `scripts/run_create_admin.bat`.

---

*Let's build the ultimate job hunting platform for Indian professionals!* 🇮🇳
