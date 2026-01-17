from __future__ import annotations
import numpy as np

from src.core import Env, Obs

class GridEnv(Env):
    """
    Grid Environment

    The environment is a grid with obstacles (walls) and an agent. The agent can move in one of the four cardinal directions. If it tries to move over an obstacle or out of the grid bounds, it stops and throws an error. The environment is episodic, i.e. the episode ends when the agents completes the execution of its plan or an error occurs.

    To initialise the grid, the user must decide where to put the obstacles on the grid. This can be done by passing a custom map. The map must be passed as numpy array, where each element denotes a tile of the grid; each element is either 0 (free) or 1 (obstacle). An example of a 4x4 map is the following:
    np.array([
     "0000", 
     "0101", 
     "0001", 
     "1000"
    ])
     
    The user can also decide the starting position of the agent. This can be done by through the `options` dictionary in the `reset` method.
    """

    MOVES: dict[str,tuple] = {
        'N': (-1, 0), #NORTH
        'S': (1, 0),  #SOUTH
        'W': (0, -1), #WEST
        'E': (0, 1)   #EAST
    }

    def __init__(self,     
        in_map: np.ndarray,
        FREE: int = 0,
        OBSTACLE: int = 1,
    ):
        """
        Initialise the environment.

        Parameters
        ----------
        in_map: np.ndarray
            Map of the environment. The map is a numpy ndarray where 0 denotes a free cell (walkable) and 1 denotes a wall cell (non-walkable). 
        """
        self.FREE = FREE
        self.OBSTACLE = OBSTACLE

        # Env confinguration
        self.obstacles = in_map
        self.nrow, self.ncol = self.obstacles.shape

    @property
    def action_space(self) -> set[str]:
        """Return the action space of the environment."""
        return set(self.MOVES.keys())

    def reset(
            self, 
            start_xy: tuple[int, int],
        ) -> tuple:
        """
        Reset the environment.

        Parameters
        ----------
        start_xy: tuple[int, int]
            The coordinates of the start position.
        """

        # parse options
        self.start_xy = start_xy
        # initialise internal vars
        self.current_xy = self.start_xy
        self.current_action = None
        self.n_iter = 0

        # Check sanity
        self.sanity_checks()

        return self.get_obs()
    
    def step(self, action: str) -> Obs:
        """
        Take a step in the environment.
        
        Parameters
        ----------
        action: str
            ID of the action to take.
        """

        # Validate action
        self.validate_action(action)

        # Get the current position of the agent
        row, col = self.current_xy
        dx, dy = self.MOVES[action]

        # Compute the target position of the agent
        target_row = row + dx
        target_col = col + dy
        
        self.current_xy = (target_row, target_col)

        self.n_iter += 1

        return self.get_obs()
    
    def validate_action(self, action: str) -> None:
        """Validate action"""
        if action not in self.action_space:
            raise ValueError(f"Action {action} not in action space. Available actions: {self.action_space}.")
    
    def sanity_checks(self) -> None:
        if not self.is_free(*self.start_xy):
            raise ValueError(f"Start position {self.start_xy} overlaps with an obstacle.")
        if not self.is_in_bounds(*self.start_xy):
            raise ValueError(f"Start position {self.start_xy} is out of bounds.")

    def is_free(self, row: int, col: int) -> bool:
        """
        Check if a tile is free.
        """
        return self.obstacles[row, col] == self.FREE
    
    def is_in_bounds(self, row: int, col: int) -> bool:
        """
        Check if a tile is in the grid bounds.
        """
        return 0 <= row < self.nrow and 0 <= col < self.ncol
    
    def get_info(self) -> dict:
        """Get additional info about the environment."""
        return {
            'time_step': self.n_iter,
        }
    
    def get_obs(self) -> Obs:
        """Get the current observation."""
        return Obs(
            xy=self.current_xy,
            is_free= self.is_in_bounds(*self.current_xy) and self.is_free(*self.current_xy),
            info=self.get_info()
        )



    