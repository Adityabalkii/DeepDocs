from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.llm_service import LLMServiceError

router = APIRouter(prefix="/qa", tags=["qa"])


class AskRequest(BaseModel):
    question: str
    n_results: int = 5
    doubt_mode: bool = False


@router.post("/ask")
async def ask_question(
    request: AskRequest,
    state: AppState = Depends(get_app_state),
):
    """
    Ask a question about the uploaded documents. Uses hybrid retrieval
    to find relevant chunks, then Gemini to generate a grounded answer
    with source citations.
    """
    try:
                result = state.qa.answer_question(
        request.question, n_results=request.n_results, doubt_mode=request.doubt_mode
        )
    except LLMServiceError as e:
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable: {e}")

    return result