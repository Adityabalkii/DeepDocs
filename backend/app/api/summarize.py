from fastapi import APIRouter, Depends, HTTPException

from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.llm_service import LLMServiceError

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/{document_id}/summarize")
async def summarize_document(
    document_id: str,
    state: AppState = Depends(get_app_state),
):
    """
    Generate a summary of a single previously-uploaded document,
    identified by its document_id.
    """
    try:
        summary = state.summarizer.summarize_document(document_id)
    except LLMServiceError as e:
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable: {e}")

    return {"document_id": document_id, "summary": summary}