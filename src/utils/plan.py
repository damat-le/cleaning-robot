from src.core import MoveAction

def parse_plan(raw_plan: list[tuple[str, int]]) -> list[MoveAction]:
    """
    Parse a raw plan into a list of MoveAction.

    Parameters
    ----------
    raw_plan : list[tuple[str, int]]
        A list of tuples where each tuple contains a direction (str) and the number of steps (int) to take in that direction.

    Returns
    -------
    list[MoveAction]
        A list of MoveAction representing the parsed plan. Each MoveAction appears in the list as many times as specified by the number of steps.
    """
    plan = []
    for raw_action in raw_plan:
        direction = raw_action.direction
        steps = raw_action.steps

        try:
            move_action = MoveAction(direction)
        except ValueError:
            raise ValueError(f"Invalid direction '{direction}' in plan. Valid directions are: {[action.value for action in MoveAction]}")
        
        if steps < 1:
            raise ValueError(f"Number of steps must be at least 1 for direction '{direction}', got {steps}.")
        
        plan.extend([move_action] * steps)
    return plan
