from fastapi import APIRouter, Depends, HTTPException

from app.api.auth import get_current_user_id
from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.llm_service import LLMServiceError

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("/{document_id}/mindmap")
async def get_mindmap(
    document_id: str,
    state: AppState = Depends(get_app_state),
    user_id: str = Depends(get_current_user_id),
):
    try:
        mindmap = state.mindmap.generate_mindmap(document_id)
    except LLMServiceError as e:
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable: {e}")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    return {"document_id": document_id, **mindmap}