# JobVarse – Product Vision & Feature Map

**JobVarse by Indian AI Spectrum** – A complete career and job platform to replace Naukri/LinkedIn for job change, plus a learning hub, company data, abroad guides, and visa services.

---

## User Types

### End Users (Job Seekers)
| Type | Description |
|------|-------------|
| **Student** | Freshers, interns, campus placement prep |
| **Working Professional** | Employed, exploring options |
| **Job Seeker** | Actively looking or planning a job change |

**Capabilities:** Profile, apply to jobs, save jobs, track interviews, follow companies/people, get notifications, use resources (roadmaps, courses, abroad guides), request referrals, engage with visa agencies on country pages.

### Job Hirers
| Type | Description |
|------|-------------|
| **Corporate** | Company HR/recruiters. Post jobs, see applicants, shortlist, show interest in candidates |
| **Agency** | Recruitment agencies. Post jobs on behalf of clients, see applicants, show interest in people |

**Capabilities:** Post jobs, view applicants, "show interest" in candidates, manage job listings, (optional) view analytics.

### Content & Service Providers
| Type | Description |
|------|-------------|
| **Course Seller** | Add courses/learning content to the **Resources** page. Monetise or free listings |
| **Resource Contributor** | Contribute Git repos, roadmaps, articles to the resource hub |
| **Visa Agency** | Offer visa services per country. Listed on each **country page**; users can engage from there |

**Capabilities:** Add/edit own content, (course sellers) manage listings, (visa agencies) appear on country pages and receive enquiries.

### Platform
| Role | Description |
|------|-------------|
| **Admin** | Moderation, user management, content approval, basic monitoring |
| **Super Admin** | Full access, config, all monitoring and user info |

---

## Core Features (Launch Scope)

### 1. Auth & Verification
- [x] Email signup with **OTP verification**
- [ ] Mobile signup/login with OTP (SMS)
- [x] Login: Google, LinkedIn, GitHub, Email/Password
- [x] Roles: User, Student, Working Professional, Job Seeker, Corporate, Agency, Course Seller, Resource Contributor, Visa Agency, Admin, Super Admin

### 2. Profiles & Social
- [ ] **Public profiles** – everyone can view others' profiles (with privacy controls)
- [ ] **Follow** – follow users/companies; activity feed
- [ ] **Notifications** – in-app + (optional) email for applications, interest, new jobs, follows, etc.
- [ ] **"Show interest"** – recruiters/corporates/agencies can mark interest in a candidate; candidate gets notified

### 3. Jobs
- [ ] **Job posting** – Corporate & Agency can post jobs
- [ ] **Applicants list** – hirers see who applied; shortlist/contact
- [ ] **Apply** – end users apply; track status
- [ ] **Saved jobs** – bookmark jobs

### 4. Resources Hub
- [ ] **Learning** – courses, roadmaps, projects (existing roadmaps/data)
- [ ] **Course sellers** – add/manage their courses on Resources
- [ ] **Contributors** – add Git repos, articles, guides
- [ ] Company data, job-hunting guides, interview prep (existing content)

### 5. Abroad & Visa
- [ ] **Country pages** – guides (existing), jobs, cost of living, etc.
- [ ] **Visa agencies** – per-country listing; users can "contact" or "show interest" from country page
- [ ] Engagement (enquiries, follow-up) from platform

### 6. Admin Panel
- [ ] **Dashboard** – counts (users, jobs, applications, resources, companies)
- [ ] **Users** – list, filter by role/type, edit role, suspend, view profile
- [ ] **Jobs** – list, approve/take down, mark featured
- [ ] **Companies & Agencies** – list, verify, manage
- [ ] **Resources** – approve contributor/course content
- [ ] **Visa agencies** – approve, assign to countries
- [ ] **Reports** – signups, applications, engagement (basic)
- [ ] **Content moderation** – community posts, reviews, flags

### 7. Notifications
- [ ] **Notification centre** – bell icon; list of activities
- [ ] Types: new application (for hirers), interest shown (for candidates), new job match, follow, referral request, etc.

---

## DB / Models (Current & To Add)

- **Users** – role (enum: student, working_professional, job_seeker, corporate, agency, course_seller, resource_contributor, visa_agency, admin, super_admin), profile, verification
- **VerificationOtp** – email/phone, OTP, purpose, expiry
- **Follows** – follower_id, following_id (user or company)
- **Notifications** – user_id, type, payload, read_at
- **Interest** – recruiter_id, candidate_id, job_id (optional), status
- **Jobs** – already present; add posted_by_type (corporate/agency), posted_by_id
- **Applications** – already present or to add; link job + user + status
- **Resources** – existing; add submitted_by (course_seller/contributor), status (pending/approved)
- **VisaAgency** – user_id, countries[], description, contact; link to country page

---

## Launch Checklist (Summary)

1. **Auth** – OTP signup ✅, Google/LinkedIn/GitHub ✅, role selection on signup
2. **Admin panel** – dashboard, users, roles, jobs, resources, monitoring
3. **User types** – enforce role-based access for post job, add resource, show interest
4. **Jobs** – post (corporate/agency), list applicants, show interest
5. **Profiles** – public profile page, follow, notifications
6. **Resources** – course seller/contributor flow, approval in admin
7. **Country pages** – visa agency listing and contact/interest
8. **Notifications** – backend events + API + bell UI

This document is the single source of truth for "everything that should be added" and how JobVarse replaces Naukri/LinkedIn while being a resource hub and connecting visa agencies.
