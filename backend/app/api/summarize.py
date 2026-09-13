from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.auth import get_current_user_id
from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.llm_service import LLMServiceError

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{document_id}/summarize")
async def summarize_document(
    document_id: str,
    mode: Literal["tldr", "notes", "deep_dive"] = Query("tldr"),
    state: AppState = Depends(get_app_state),
    user_id: str = Depends(get_current_user_id),
):
    """
    Generate (or retrieve a cached) summary of a document in one of
    three modes: tldr, notes, or deep_dive. Defaults to tldr if no
    mode is specified.
    """
    try:
        summary = state.summarizer.summarize_document(document_id, mode=mode)
    except LLMServiceError as e:
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable: {e}")

    return {"document_id": document_id, "mode": mode, "summary": summary}