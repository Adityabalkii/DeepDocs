from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, EmailStr

from app.core.app_state import AppState
from app.core.dependencies import get_app_state
from app.services.auth_service import AuthError

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/signup")
async def signup(request: SignupRequest, state: AppState = Depends(get_app_state)):
    if len(request.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")
    try:
        token = state.auth.signup(request.email, request.password)
    except AuthError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"token": token}


@router.post("/login")
async def login(request: LoginRequest, state: AppState = Depends(get_app_state)):
    try:
        token = state.auth.login(request.email, request.password)
    except AuthError as e:
        raise HTTPException(status_code=401, detail=str(e))
    return {"token": token}


def get_current_user_id(
    authorization: str = Header(...),
    state: AppState = Depends(get_app_state),
) -> str:
    """
    FastAPI dependency that protects a route. Expects a header:
    Authorization: Bearer <token>
    Raises 401 if missing, malformed, or the token isn't valid.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header.")

    token = authorization.removeprefix("Bearer ").strip()
    user_id = state.auth.get_user_id_for_token(token)

    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired session. Please log in again.")

    return user_id