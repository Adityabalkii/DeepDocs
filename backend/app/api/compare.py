from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.llm_service import LLMServiceError

router = APIRouter(prefix="/documents", tags=["documents"])


class CompareRequest(BaseModel):
    document_ids: list[str]


@router.post("/compare")
async def compare_documents(
    request: CompareRequest,
    state: AppState = Depends(get_app_state),
):
    """
    Compare two or more previously-uploaded documents, identified by
    their document_ids, highlighting similarities and differences.
    """
    if len(request.document_ids) < 2:
        raise HTTPException(status_code=400, detail="Comparison requires at least 2 document IDs.")

    try:
        comparison = state.comparator.compare_documents(request.document_ids)
    except LLMServiceError as e:
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable: {e}")

    return {"document_ids": request.document_ids, "comparison": comparison}