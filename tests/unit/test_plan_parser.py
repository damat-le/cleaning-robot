import pytest
from collections import namedtuple
from src.utils.plan import parse_plan
from src.core import MoveAction

# Create a simple mock object to simulate the Pydantic schema input
# The function expects objects with .direction and .steps attributes
MockAction = namedtuple("MockAction", ["direction", "steps"])

def test_parse_valid_plan():
    """Test that steps are correctly expanded into a flat list of actions."""
    raw_plan = [
        MockAction(direction="N", steps=2),
        MockAction(direction="E", steps=1),
        MockAction(direction="S", steps=3)
    ]
    
    result = parse_plan(raw_plan)
    
    expected = [
        MoveAction.NORTH, MoveAction.NORTH,
        MoveAction.EAST,
        MoveAction.SOUTH, MoveAction.SOUTH, MoveAction.SOUTH
    ]
    
    assert len(result) == 6
    assert result == expected

def test_parse_empty_plan():
    """Test that an empty input returns an empty list."""
    assert parse_plan([]) == []

def test_invalid_direction():
    """Test that invalid direction strings raise ValueError."""
    # Although Pydantic usually filters this at the API layer, 
    # the utility function has its own check.
    raw_plan = [MockAction(direction="UP", steps=1)]
    
    with pytest.raises(ValueError, match="Invalid direction"):
        parse_plan(raw_plan)

def test_invalid_steps():
    """Test that steps < 1 raise ValueError."""
    raw_plan = [MockAction(direction="N", steps=0)]
    
    with pytest.raises(ValueError, match="Number of steps must be at least 1"):
        parse_plan(raw_plan)

def test_negative_steps():
    """Test that negative steps raise ValueError."""
    raw_plan = [MockAction(direction="W", steps=-5)]
    
    with pytest.raises(ValueError, match="Number of steps must be at least 1"):
        parse_plan(raw_plan)