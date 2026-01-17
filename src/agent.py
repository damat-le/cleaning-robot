import random
from src.core import Obs, Agent
from src.utils.log import CollisionError


class BasicAgent(Agent):
    """A basic agent that always cleans the current tile."""

    def act(self, obs: Obs) -> int:    
        # Moved to (x,y)
        # Check collision
        if self.collision(obs):
            # Log
            # Stop
            raise CollisionError("Collision detected! Robot broken.")
        else:
            # Clean
            # Increase counter
            print(f"Tile at {obs.xy} cleaned.")
            self.counter += 1


class PremiumAgent(Agent):
    """A premium agent that, before cleaning, checks if the current tile is already clean (to save energy)."""

    def __init__(self):
        super().__init__()
        random.seed(42)  # For reproducibility

    def is_clean(self, obs: Obs) -> bool:
        """Simulate checking if the tile is already clean."""
        # 30% chance the tile is already clean
        return random.random() < 0.3  

    def act(self, obs: Obs) -> int:
        # Moved to (x,y)
        
        # Check collision
        if self.collision(obs):
            # Log
            # Stop
            raise CollisionError("Collision detected! Robot broken.")
        else:
            if self.is_clean(obs):
                # Skip cleaning
                pass
            else:
                # Clean
                # Increase counter
                self.counter += 1