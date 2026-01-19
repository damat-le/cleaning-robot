import numpy as np
from dataclasses import dataclass
from src.utils.persistence import SessionRepository


@dataclass
class AppState:
    """
    Global application state.

    This object is intentionally minimal and stores only:
    - the current environment map
    - the persistence layer
    """
    current_map:  None | np.ndarray = None
    db: None | SessionRepository = None