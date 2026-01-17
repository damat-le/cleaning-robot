from __future__ import annotations
from dataclasses import dataclass
from abc import ABC, abstractmethod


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

    def __post__init__(self):
        assert self.reps > 0, "Action repetitions must be > 0."


class Agent(ABC):
    """ Definition of the agent"""

    def __init__(self):
        self.counter = 0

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
