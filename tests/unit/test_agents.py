import pytest
from src.agent import BasicAgent, PremiumAgent
from src.core import Obs, Action, CleanAction, MoveAction, CollisionError

@pytest.fixture
def mock_obs():
    return Obs(xy=(0,0), is_free=True, info={'is_dirty': True})

def test_basic_agent_behavior(mock_obs):
    # Plan: South -> Stop
    plan = [MoveAction.SOUTH]
    agent = BasicAgent(plan)
    
    # 1. First Action
    action = agent.act(mock_obs)
    assert action.clean == CleanAction.CLEAN
    assert action.move == MoveAction.SOUTH
    
    # 2. Second Action (The implicit STAY added by Agent.__init__)
    action = agent.act(mock_obs)
    assert action.move == MoveAction.STAY

def test_basic_agent_collision():
    plan = [MoveAction.SOUTH]
    agent = BasicAgent(plan)
    collision_obs = Obs(xy=(0,2), is_free=False, info={})
    
    with pytest.raises(CollisionError):
        agent.act(collision_obs)

def test_premium_agent_cleans_dirty_tile(mock_obs):
    plan = [MoveAction.SOUTH]
    agent = PremiumAgent(plan)
    
    # Obs says is_dirty=True
    action = agent.act(mock_obs)
    assert action.clean == CleanAction.CLEAN

def test_premium_agent_skips_clean_tile():
    plan = [MoveAction.SOUTH]
    agent = PremiumAgent(plan)
    
    # Obs says is_dirty=False
    clean_obs = Obs(xy=(0,0), is_free=True, info={'is_dirty': False})
    
    action = agent.act(clean_obs)
    assert action.clean == CleanAction.SKIP
    assert action.move == MoveAction.SOUTH