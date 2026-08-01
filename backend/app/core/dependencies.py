from fastapi import Request

from app.core.app_state import AppState


def get_app_state(request: Request) -> AppState:
    """
    FastAPI dependency: retrieves the shared AppState for the current
    request. Route handlers use this via Depends(get_app_state) to
    access services without creating new instances themselves.

    Lives in its own module (not main.py) specifically so route files
    (documents.py, auth.py, etc.) can import it without triggering a
    circular import back through main.py.
    """
    return request.app.state.services