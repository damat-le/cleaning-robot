import pytest
from src.api.plan_parser import parse_plan
from src.core import MoveAction
from src.api.schemas import ActionSchema


def test_parse_valid_plan():
    """Test that steps are correctly expanded into a flat list of actions."""
    raw_plan = [
        ActionSchema(direction="N", steps=2),
        ActionSchema(direction="E", steps=1),
        ActionSchema(direction="S", steps=3)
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
