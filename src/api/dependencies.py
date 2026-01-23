from fastapi import Request
from src.utils.persistence import SessionRepository

def get_db(request: Request) -> SessionRepository:
    """Dependency to retrieve the database repository."""
    return request.app.state.db