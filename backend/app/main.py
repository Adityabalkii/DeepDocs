from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.core.app_state import AppState, build_app_state
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs once when the server starts, and once when it shuts down.
    We build all our shared services here (loading the embedding model,
    connecting to ChromaDB, etc.) exactly once, and attach them to
    app.state so every request can access the same instances.
    """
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

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite's default dev server address
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_app_state(request: Request) -> AppState:
    """
    FastAPI dependency: retrieves the shared AppState for the current
    request. Route handlers use this via Depends(get_app_state) to
    access services without creating new instances themselves.
    """
    return request.app.state.services


# Imported here, after get_app_state is defined, since these modules
# import get_app_state from this module.
from app.api import compare, documents, qa, summarize  # noqa: E402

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