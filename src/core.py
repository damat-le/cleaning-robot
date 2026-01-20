from dataclasses import dataclass
from abc import ABC, abstractmethod
from enum import Enum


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


class MoveAction(Enum):
    """Enumeration of possible movement actions."""
    NORTH = 'N'
    SOUTH = 'S'
    EAST = 'E'
    WEST = 'W'
    STAY = 'none'

class CleanAction(Enum):
    """Enumeration of possible cleaning actions."""
    CLEAN = "CLEAN"
    SKIP = "SKIP"


@dataclass(frozen=True)
class Action:
    """
    Definition of an action.

    It is a combination of a cleaning action and a movement action.

    Parameters
    ----------
    clean : CleanAction
        The cleaning action to perform.
    move : MoveAction
        The movement action to perform.
    """
    clean: CleanAction
    move: MoveAction


class Agent(ABC):
    """ Definition of the agent"""

    def __init__(self, motion_plan: list[MoveAction]):
        # The last move is always STAY
        self.motion_plan = motion_plan.copy() + [MoveAction.STAY]  

    def collision(self, obs: Obs) -> bool:
        """Check for collision"""
        return not obs.is_free

    def policy(self, obs: Obs) -> CleanAction:
        """Cleaning policy"""
        pass

    @abstractmethod
    def act(self, obs: Obs) -> Action:
        """Execute an action (clean+move) based on the observation."""
        pass


class Env(ABC):
    """ Definition of the environment"""

    @property
    def move_action_space(self) -> set[str]:
        """Return the action space of the environment."""
        pass

    @abstractmethod
    def reset(self, start_xy: tuple[int, int], **kwargs) -> Obs:
        """Reset the environment."""
        pass

    @abstractmethod
    def step(self, action) -> Obs:
        """Given an action, take a step in the environment."""
        pass
