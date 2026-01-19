import numpy as np
from dataclasses import dataclass, field
from src.utils.persistence import SessionRepository


@dataclass
class AppState:
    """
    Global application state.

    This object is intentionally minimal and stores only:
    - the current environment map
    - the persistence layer
    """
    # NOTE: here we do not set an empty dict as default value directly to avoid mutable default argument issues. In fact, using a signature like `maps: dict[str, np.ndarray] = {}` would lead to all instances of AppState sharing the same dictionary (the empty dictionary is created once at function definition time and is not recreated by each new instance). Using `field(default_factory=dict)` ensures that a new dictionary is created for each instance of AppState. Lesson Learned: always avoid mutable default arguments in Python function signatures!
    maps: dict[str, np.ndarray] = field(default_factory=dict)
    db: None | SessionRepository = None
