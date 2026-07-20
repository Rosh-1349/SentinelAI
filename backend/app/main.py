"""
SentinelAI - Agentic Cyber Resilience Platform for Critical National
Infrastructure. FastAPI application entrypoint.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.utils.logger import get_logger

from app.routers import (
    anomaly, threats, vulnerability, incident_response,
    digital_twin, threat_intel, mitre, risk, dashboard,
)

log = get_logger("main")

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Agentic Cyber Resilience Platform for Critical National Infrastructure",
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(anomaly.router)
app.include_router(threats.router)
app.include_router(vulnerability.router)
app.include_router(incident_response.router)
app.include_router(digital_twin.router)
app.include_router(threat_intel.router)
app.include_router(mitre.router)
app.include_router(risk.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.on_event("startup")
def startup_event():
    log.info(f"{settings.APP_NAME} v{settings.APP_VERSION} starting up")