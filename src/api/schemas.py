from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated, Literal


class ActionSchema(BaseModel):
    """
    Schema describing a single movement instruction.
    """
    direction: Annotated[
        Literal["N", "S", "E", "W"],
        Field(description="The cardinal direction to move towards (North, South, East, West).")
    ]
    steps: Annotated[
        int,
        Field(
            gt=0, 
            description="The number of steps to take in the specified direction. Must be positive."
        )
    ]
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
    map_id: Annotated[
        str,
        Field(description="Identifier of the map to be used for the cleaning session.")
    ]
    start_pos: Annotated[
        tuple[int, int],
        Field(description="Starting position on the map. It is a tuple (row, col) with zero-based indexing. The coordinates are not cartesian (x,y).")
    ]
    plan: Annotated[
        list[ActionSchema],
        Field(description="Cleaning plan as a sequence of movement instructions.")
    ]
    robot_type: Annotated[
        Literal["basic", "premium"],
        Field(description="The specific model of the robot. 'premium' robots skip cleaning already clean tiles to save energy. In contrast, 'basic' robots clean every tile they move to.")
    ]
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "map_id": "<paste-your-map-id>",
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
    session_id: Annotated[
        str,
        Field(
            description="Unique identifier for the cleaning session."
        )
    ]
    status: Annotated[
        Literal["COMPLETED", "ERROR"],
        Field(description="Final status of the session. 'ERROR' implies a collision or system failure.")
    ]
    cleaned_tiles: Annotated[
        list[tuple[int, int]],
        Field(description="List of (row, col) coordinates of tiles that were successfully cleaned.")
    ]
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "session_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "COMPLETED",
            "cleaned_tiles": [(0, 3), (1, 3), (2, 3), (3, 3), (3, 2)]
        }
    })

class SetMapResponse(BaseModel):
    """
    Response returned after successfully uploading a map.
    """
    map_id: Annotated[
        str,
        Field(description="The unique identifier for the uploaded map. Use this ID in /clean requests.")
    ]
    rows: Annotated[
        int,
        Field(description="Number of rows in the parsed map.")
    ]
    cols: Annotated[
        int,
        Field(description="Number of columns in the parsed map.")
    ]
    message: Annotated[
        str,
        Field(description="Human-readable success message.")
    ]
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "map_id": "550e8400-e29b-41d4-a716-446655440000",
            "rows": 10,
            "cols": 15,
            "message": "Map successfully loaded"
        }
    })