"""
Chatbot Backend — entry point

Run with:
    uvicorn main:app --port 8000 --reload
"""

from fastapi import FastAPI

from config import settings
from routes.chat import router as chat_router
from services.embeddings import init_retrieval

app = FastAPI(
    title=settings.service_name,
    description="Support Assistant: An AI-powered chatbot for \
                customer support and information retrieval.",
    version="1.0.0",
)

app.include_router(chat_router)


@app.on_event("startup")
def startup_event():
    """Initialize resources on startup."""
    init_retrieval()  # Load articles and their embeddings into memory for fast retrieval


@app.get("/health", tags=["Health"])
def health_check():
    """Returns 200 if the service is running."""
    return {"status": "ok"}
