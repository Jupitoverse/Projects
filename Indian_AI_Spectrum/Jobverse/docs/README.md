# Jobverse – Documentation

All project documentation lives here. Keep these files up to date when you change setup, auth, or product scope.

| File | Description |
|------|-------------|
| [AUTH_SETUP.md](AUTH_SETUP.md) | Email, Google, LinkedIn login; super admin credentials |
| [DATABASE_SETUP.md](DATABASE_SETUP.md) | DB setup (SQLite/PostgreSQL), schema, seeds |
| [PRODUCT_VISION.md](PRODUCT_VISION.md) | Product vision, user types, feature map |
| [PROJECT_PLAN.md](PROJECT_PLAN.md) | Phases, architecture, folder structure, how to run |

## Running the project

- **First time on a new machine:** From project root run `firsttimesetup.bat`.
- **Every time:** Run `start.bat` (starts backend on :8000 and frontend on :5500).
- **Super admin:** Email `abhi@indianaispectrum.com`, password `Abhi@2906`.

## Periodic GitHub uploads

To push changes to GitHub periodically (e.g. every 10 hours), run `scripts\git_push.bat` on a schedule (e.g. Windows Task Scheduler: create a task that runs every 10 hours and calls `git_push.bat` from the Jobverse folder).
