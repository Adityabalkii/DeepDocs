from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title="AI Document Intelligence Agent",
    description="A modular RAG-based system for document understanding, retrieval, and Q&A.",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    """
    Simple health-check endpoint.
    Confirms the server is running and settings loaded correctly.
    """
    return {
        "status": "ok",
        "model_configured": settings.model_name,
    }