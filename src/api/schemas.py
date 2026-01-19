from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class ActionSchema(BaseModel):
    """
    Schema describing a single movement instruction.
    """
    direction: Literal["N", "S", "E", "W"] = Field(
        ..., 
        description="The cardinal direction to move towards (North, South, East, West)."
    )
    steps: int = Field(
        ..., 
        gt=0, 
        description="The number of steps to take in the specified direction. Must be positive."
    )
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "direction": "N",
            "steps": 3
        }
    })


class CleanRequest(BaseModel):
    """
    Input required to initiate a cleaning session.
    """
    start_pos: tuple[int, int] = Field(
        ..., 
        description="Starting position on the map. It is a tuple (row, col) with zero-based indexing. The coordinates are not cartesian (x,y)."
    )
    plan: list[ActionSchema] = Field(
        ...,    
        description="Cleaning plan as a sequence of movement instructions."
    )
    robot_type: Literal["basic", "premium"] = Field(
        "basic", 
        description="The specific model of the robot. 'premium' robots skip cleaning already clean tiles to save energy. In contrast, 'basic' robots clean every tile they move to."
    )
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "start_pos": [0, 3],
            "robot_type": "basic",
            "plan": [
                {"direction": "S", "steps": 3},
                {"direction": "W", "steps": 1}
            ]
        }
    })


class CleanResponse(BaseModel):
    """
    The report generated after a cleaning session execution.
    """
    session_id: str = Field(
        ..., 
        description="Unique identifier for the cleaning session."
    )
    status: Literal["COMPLETED", "ERROR"] = Field(
        ..., 
        description="Final status of the session. 'ERROR' implies a collision or system failure."
    )
    cleaned_tiles: list[tuple[int, int]] = Field(
        ..., 
        description="List of (row, col) coordinates of tiles that were successfully cleaned."
    )