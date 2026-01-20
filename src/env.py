import numpy as np
from src.core import Env, Obs, Action, MoveAction, CleanAction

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
        MoveAction.NORTH: (-1, 0), #NORTH
        MoveAction.SOUTH: (1, 0),  #SOUTH
        MoveAction.WEST: (0, -1),  #WEST
        MoveAction.EAST: (0, 1),   #EAST
        MoveAction.STAY: (0, 0)    #STAY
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
    def move_action_space(self) -> MoveAction:
        """Return the action space of the environment."""
        return MoveAction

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
    
    def step(self, action: MoveAction) -> Obs:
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
        if action not in self.move_action_space:
            raise ValueError(f"Action {action} not in action space. Available actions: {self.move_action_space}.")
    
    def sanity_checks(self) -> None:
        if not self.is_in_bounds(*self.start_xy):
            raise ValueError(f"Start position {self.start_xy} is out of bounds.")
        if not self.is_free(*self.start_xy):
            raise ValueError(f"Start position {self.start_xy} overlaps with an obstacle.")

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


class DirtyGridEnv(GridEnv):
    """
    Dirty Grid Environment

    Extension of the GridEnv where each tile can be either dirty or clean. The agent can clean the tile it is on.
    """
    DIRTY: int = 1
    CLEAN: int = 0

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
        dirt_map: np.ndarray
            Dirt map of the environment. The map is a numpy ndarray where 1 denotes a dirty cell and 0 denotes a clean cell.
        """
        super().__init__(in_map, FREE, OBSTACLE)
        # Initially, all tiles are dirty
        self.dirt_map = np.ones_like(in_map) * self.DIRTY  

    def is_dirty(self, row: int, col: int) -> bool:
        """
        Check if a tile is dirty.
        """
        return self.dirt_map[row, col] == self.DIRTY
    
    def clean_tile(self, row: int, col: int) -> None:
        """
        Clean a tile.
        """
        self.dirt_map[row, col] = self.CLEAN

    def get_info(self):
        info = super().get_info()
        info.update({
            'is_dirty': self.is_dirty(*self.current_xy)
        })
        return info
    
    def reset(self, start_xy):
        self.dirt_map = np.ones_like(self.obstacles) * self.DIRTY  
        return super().reset(start_xy)
    
    def step(self, action: Action) -> Obs:
        """
        Take a step in the environment.
        
        Parameters
        ----------
        action: Action
            The action to take (cleaning + movement).
        """

        # Clean the current tile if required
        if action.clean == CleanAction.CLEAN:
            self.clean_tile(*self.current_xy)

        # Move the agent
        return super().step(action.move)