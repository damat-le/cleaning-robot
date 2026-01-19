import numpy as np
from fastapi import Request
from src.api.app_state import AppState
from src.utils.persistence import SessionRepository

def get_app_state(request: Request) -> AppState:
    """Dependency to retrieve the global application state."""
    return request.app.state.app_state

def get_db(request: Request) -> SessionRepository:
    """Dependency to retrieve the database repository."""
    return request.app.state.app_state.db