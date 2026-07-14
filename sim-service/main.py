"""
SIM Card Credentials Service — entry point

Run with:
    uvicorn main:app --port 8001 --reload
"""

from fastapi import FastAPI

from config import settings
from routes.sim import router as sim_router
from services.credentials_store import load_credentials

app = FastAPI(
    title=settings.service_name,
    description="Internal service for retrieving SIM card PIN and PUK credentials.",
    version="1.0.0",
)

app.include_router(sim_router)


@app.on_event("startup")
def startup_event():
    """Initialize resources on startup."""
    load_credentials()  # Load SIM credentials into memory


@app.get("/health", tags=["Health"])
def health_check():
    """Returns 200 if the service is running."""
    return {"status": "ok"}
