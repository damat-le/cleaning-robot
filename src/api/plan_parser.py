from src.core import MoveAction
from src.api.schemas import ActionSchema

def parse_plan(raw_plan: list[ActionSchema]) -> list[MoveAction]:
    """
    Parse a raw plan into a list of MoveAction.

    Parameters
    ----------
    raw_plan : list[ActionSchema]
        A list of ActionSchema objects representing the raw plan. Each ActionSchema describes an action of the plan with a direction and number of steps in that direction.

    Returns
    -------
    list[MoveAction]
        A list of MoveAction representing the parsed plan. Each MoveAction (direction of motion) appears in the list as many times as specified by the number of steps in the ActionSchema.
    """
    plan = []
    for raw_action in raw_plan:
        direction = raw_action.direction
        steps = raw_action.steps
        # here we do not validate data since Pydantic handles that at the API layer
        move_action = MoveAction(direction)
        plan.extend([move_action] * steps)
    return plan
