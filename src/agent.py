import random
import logging
from src.core import Obs, Agent
from src.utils.log import CollisionError

logger = logging.getLogger('agent')


class BasicAgent(Agent):
    """A basic agent that always cleans the current tile."""

    def __init__(self):
        super().__init__()
        self.action_count = 0
        self.cleaned_count = 0

    def act(self, obs: Obs) -> bool:    
        """
        Execute an action based on the observation.

        When the agent moves to a tile, it cleans it unless there is a collision.

        Parameters
        ----------
        obs : Obs
            The current observation.

        Returns
        -------
        bool
            True if the tile was cleaned, False otherwise.
        """
        self.action_count += 1
        
        # Moved to (x,y)
        logger.debug(f'Moved to tile {obs.xy}')
        
        # Check if collision
        if self.collision(obs):
            m = 'Collision detected! Robot broken.'
            logger.exception(m)
            raise CollisionError(m)
        
        # Otherwise, clean
        self.cleaned_count += 1
        logger.debug(f"Tile {obs.xy} cleaned.")
        return True


class PremiumAgent(Agent):
    """A premium agent that, before cleaning, checks if the current tile is already clean (to save energy), thanks to special sensors."""

    def __init__(self):
        super().__init__()
        random.seed(42)  # For reproducibility
        self.action_count = 0
        self.cleaned_count = 0

    def is_clean(self, obs: Obs) -> bool:
        """Simulate checking if the tile is already clean."""
        return random.random() < 0.3  # 30% chance the tile is already clean

    def act(self, obs: Obs) -> bool:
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
        self.action_count += 1

        # Moved to (x,y)
        logger.debug(f'Moved to tile {obs.xy}')
        
        # Check if collision
        if self.collision(obs):
            m = 'Collision detected! Robot broken.'
            logger.exception(m)
            raise CollisionError(m)
        
        # Check if clean
        if self.is_clean(obs):
            m = f"Tile {obs.xy} already clean. Skipping..."
            logger.debug(m)
            return False

        #Otherwise, clean
        self.cleaned_count += 1
        logger.debug(f"Tile {obs.xy} cleaned.")
        return True