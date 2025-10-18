"""FastAPI application for Cheapy backend services."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import clicks, offers
from .db import init_db

app = FastAPI(title="Cheapy API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


app.include_router(offers.router)
app.include_router(clicks.router)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
