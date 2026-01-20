import random
import logging
from src.core import Obs, Agent, CollisionError, Action, CleanAction, MoveAction

logger = logging.getLogger(__name__)


class BasicAgent(Agent):
    """A basic agent that always cleans the current tile."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def policy(self, obs: Obs) -> CleanAction:
        """Always clean the tile, regardless of observation."""
        logger.debug(f"Cleaning...")
        return CleanAction.CLEAN

    def act(self, obs: Obs) -> Action:    
        """
        Execute an action based on the observation.

        When the agent moves to a tile, it cleans it unless there is a collision.

        Parameters
        ----------
        obs : Obs
            The current observation.

        Returns
        -------
        Action
            The action to be executed (cleaning and movement).
        """

        # Moved to (x,y)
        logger.debug(f'Moved to tile {obs.xy}')
        
        # Check if collision
        if self.collision(obs):
            m = 'Collision detected! Robot broken.'
            raise CollisionError(m)
        
        clean_action = self.policy(obs)
        move_action = self.motion_plan.pop(0)

        return Action(clean=clean_action, move=move_action)


class PremiumAgent(Agent):
    """A premium agent that, before cleaning, checks if the current tile is already clean (to save energy), thanks to special sensors."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def is_dirty(self, obs: Obs) -> bool:
        """Check is the current tile is already clean."""
        return obs.info['is_dirty']
    
    def policy(self, obs: Obs) -> CleanAction:
        """Cleaning policy: clean only if the tile is dirty."""
        if self.is_dirty(obs):
            logger.debug(f"Tile {obs.xy} is dirty. Cleaning...")
            return CleanAction.CLEAN
        else:
            logger.debug(f"Tile {obs.xy} is already clean. Skipping...")
            return CleanAction.SKIP

    def act(self, obs: Obs) -> Action:
        """
        Execute an action based on the observation.

        When the agent moves to a tile, it first checks if it's already clean. If not, it cleans the tile.

        Parameters
        ----------
        obs : Obs
            The current observation.

        Returns
        -------
        bool
            True if the tile was cleaned, False otherwise.
        """

        # Moved to (x,y)
        logger.debug(f'Moved to tile {obs.xy}')
        
        # Check if collision
        if self.collision(obs):
            m = 'Collision detected! Robot broken.'
            raise CollisionError(m)
        
        clean_action = self.policy(obs)
        move_action = self.motion_plan.pop(0)

        return Action(clean=clean_action, move=move_action)