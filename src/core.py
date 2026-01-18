from __future__ import annotations
from dataclasses import dataclass
from abc import ABC, abstractmethod


class SessionError(Exception):
    """Custom exception for session-related errors."""
    pass


class CollisionError(SessionError):
    """Raised when the agent tries to move on a non-walkable tile (obstacle or out of bounds)."""
    pass


@dataclass(frozen=True)
class Obs: 
    """
    Definition of observation. 

    Parameters
    ----------
    xy : tuple[int, int]
        The coordinates of the current tile.
    is_free : bool
        Whether the current tile is free (walkable) or not.
    info : dict
        Additional information about the environment (e.g., time step).
    """
    xy: tuple[int, int]
    is_free: bool 
    info: dict


@dataclass(frozen=True)
class Action:
    """
    Definition of an action.

    Parameters
    ----------
    ID : str
        The identifier of the action to take.
    reps : int
        The number of repetitions of the action.
    """
    ID: str
    reps: int = 1

    def __post_init__(self):
        if self.reps <= 0:
            raise ValueError("Action repetitions must be > 0.")


class Agent(ABC):
    """ Definition of the agent"""

    def collision(self, obs: Obs) -> bool:
        """Check for collision"""
        return not obs.is_free

    @abstractmethod
    def act(self, obs: Obs) -> bool:
        """Execute an action based on the observation."""
        pass


class Env(ABC):
    """ Definition of the environment"""

    @property
    def action_space(self) -> set[str]:
        """Return the action space of the environment."""
        pass

    @abstractmethod
    def reset(self, start_xy: tuple[int, int], **kwargs) -> Obs:
        """Reset the environment."""
        pass

    @abstractmethod
    def step(self, action: str) -> Obs:
        """Take a step in the environment."""
        pass
