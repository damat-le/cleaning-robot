from dataclasses import dataclass
from typing import Optional
import numpy as np

from src.utils.persistence import SessionRepository


@dataclass
class AppState:
    """
    Global application state.

    This object is intentionally minimal and stores only:
    - the current environment map
    - the persistence layer
    """
    current_map: Optional[np.ndarray] = None
    session_repo: Optional[SessionRepository] = None
