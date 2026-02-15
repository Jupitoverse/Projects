from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .database import engine, Base, SessionLocal
from .models import User, Workspace, Project, Batch, Task
from .auth import get_password_hash
from .routers import auth_router, workspaces_router, projects_router, batches_router, tasks_router, queue_router


def seed_db():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@demo.com").first()
        if not admin:
            admin = User(
                email="admin@demo.com",
                hashed_password=get_password_hash("admin123"),
                full_name="Admin",
                role="admin",
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
        else:
            admin.hashed_password = get_password_hash("admin123")
            admin.role = "admin"
            db.commit()

        if db.query(User).count() > 1:
            return
        for u in [
            User(email="ops@demo.com", hashed_password=get_password_hash("demo"), full_name="Ops User", role="ops"),
            User(email="rater@demo.com", hashed_password=get_password_hash("demo"), full_name="Rater One", role="rater"),
            User(email="reviewer@demo.com", hashed_password=get_password_hash("demo"), full_name="Reviewer One", role="reviewer"),
        ]:
            db.add(u)
        db.commit()
        ws = Workspace(name="Demo Workspace", description="Data Annotation Demo")
        db.add(ws)
        db.commit()
        db.refresh(ws)
        proj = Project(
            workspace_id=ws.id,
            name="Sentiment Labeling",
            description="Label sentiment of messages",
            pipeline_stages=["L1", "Review", "Done"],
            response_schema={"sentiment": "single_select", "notes": "free_text"},
        )
        db.add(proj)
        db.commit()
        db.refresh(proj)
        batch = Batch(project_id=proj.id, name="Batch 1")
        db.add(batch)
        db.commit()
        db.refresh(batch)
        for i in range(1, 6):
            db.add(Task(
                batch_id=batch.id,
                content={"text": f"Sample message {i}: The product arrived on time and quality was great."},
            ))
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_db()
    yield


app = FastAPI(
    title="Data Annotation Platform — Demo v1",
    description="PRD-aligned annotation platform: Workspace → Project → Batch → Task → Annotation. FIFO queue, claim locking, Ops/Rater/Reviewer.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(workspaces_router.router)
app.include_router(projects_router.router)
app.include_router(batches_router.router)
app.include_router(tasks_router.router)
app.include_router(queue_router.router)

frontend_path = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"


@app.get("/")
def serve_app():
    index = frontend_path / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "Data Annotation Platform Demo v1 API", "docs": "/docs"}


if frontend_path.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_path / "assets")), name="assets")
