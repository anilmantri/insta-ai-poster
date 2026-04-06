from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import uvicorn

from app.routers import posts, scheduler
from app.core.config import settings
from app.core.scheduler import post_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if settings.SCHEDULER_ENABLED:
        post_scheduler.start()
    yield
    # Shutdown
    if post_scheduler.running:
        post_scheduler.shutdown()


app = FastAPI(
    title="Instagram AI Poster",
    description="AI-powered Instagram post generator with preview, approval, and scheduling",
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

app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(scheduler.router, prefix="/api/scheduler", tags=["scheduler"])


@app.get("/", response_class=HTMLResponse)
async def root():
    with open("app/templates/index.html", "r") as f:
        return f.read()


@app.get("/health")
async def health():
    return {"status": "ok", "scheduler_running": post_scheduler.running}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
