import pytest
import numpy as np
from src.env import DirtyGridEnv
from src.core import Action, CleanAction, MoveAction

@pytest.fixture
def dirty_env(numpy_map):
    return DirtyGridEnv(numpy_map)

def test_reset_initializes_dirt(dirty_env):
    obs = dirty_env.reset((0, 0))
    assert obs.xy == (0, 0)
    assert obs.is_free
    # In DirtyGridEnv, reset makes all tiles dirty
    assert obs.info['is_dirty']
    assert dirty_env.is_dirty(0, 0) 

def test_step_clean_action(dirty_env):
    dirty_env.reset((0, 0))
    
    # Action: Clean (0,0) and Move South to (1,0)
    action = Action(clean=CleanAction.CLEAN, move=MoveAction.SOUTH)
    obs = dirty_env.step(action)
    
    # Check if moved
    assert obs.xy == (1, 0)
    
    # Check if previous tile (0,0) is now clean
    assert not dirty_env.is_dirty(0, 0)
    # Check if current tile (1,0) is still dirty
    assert dirty_env.is_dirty(1, 0)

def test_step_skip_clean_action(dirty_env):
    dirty_env.reset((0, 0))
    
    # Action: Skip cleaning (0,0) and Move South
    action = Action(clean=CleanAction.SKIP, move=MoveAction.SOUTH)
    dirty_env.step(action)
    
    # Previous tile should remain dirty
    assert dirty_env.is_dirty(0, 0)

def test_collision_obs(dirty_env):
    dirty_env.reset((0, 1))
    # Move East to (0,2) which is a wall
    action = Action(clean=CleanAction.SKIP, move=MoveAction.EAST)
    obs = dirty_env.step(action)
    
    assert obs.xy == (0, 2)
    assert not obs.is_free

def test_out_of_bounds_obs(dirty_env):
    dirty_env.reset((0, 0))
    # Move North to (-1,0)
    action = Action(clean=CleanAction.SKIP, move=MoveAction.NORTH)
    obs = dirty_env.step(action)
    
    assert obs.xy == (-1, 0)
    assert not obs.is_free