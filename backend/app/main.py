from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.app_state import build_app_state
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once when the server starts, and once when it shuts down.
    We build all our shared services here (loading the embedding model,
    connecting to ChromaDB, etc.) exactly once, and attach them to
    app.state so every request can access the same instances.
    """
    init_db()
    print("Starting up: initializing services (this may take a moment)...")
    app.state.services = build_app_state()
    print("Startup complete.")

    yield

    print("Shutting down.")


app = FastAPI(
    title="AI Document Intelligence Agent",
    description="A modular RAG-based system for document understanding, retrieval, and Q&A.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api import auth, compare, documents, qa, summarize  # noqa: E402

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(qa.router)
app.include_router(summarize.router)
app.include_router(compare.router)


@app.get("/health")
def health_check():
    """Simple health-check endpoint — confirms the server is running."""
    return {
        "status": "ok",
        "model_configured": settings.model_name,
    }