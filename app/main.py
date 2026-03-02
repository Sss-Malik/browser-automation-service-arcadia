"""
Main entry point for the browser automation service.

Run with:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Browser Automation Service",
    description="Async browser automation via Celery + Playwright",
    version="0.1.0",
)

app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok"}
