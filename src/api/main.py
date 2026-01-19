import logging
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse

from src.core import Action
from src.env import GridEnv
from src.agent import BasicAgent, PremiumAgent
from src.session import CleaningSession, CollisionError
from src.utils.log import setup_logger
from src.utils.map import JsonMapParser, TxtMapParser
from src.utils.config import AppConfig
from src.utils.persistence import SessionRepository
from src.api.app_state import AppState
from src.api.schemas import CleanRequest, CleanResponse

CONFIG_PATH = "configs/app.json"

# Setup application configuration
config = AppConfig.from_json(CONFIG_PATH)
setup_logger(config.logger)
logger = logging.getLogger("api.main")

logger.debug("Initializing application...")

# Initialize global application state
state = AppState()
state.db = SessionRepository(config.db.path)

# Initialize FastAPI app
app = FastAPI(
    title="ArtiCleaning Robot API",
    description="REST API to control ArtiCleaning household robots",
    version="1.0.0",
)

logger.debug("Initialization done.")

@app.post(
    "/set-map",
    summary="Upload Environment Map",
    response_description="Confirmation of map loaded.",
    status_code=200,
    responses={
        400: {"description": "Invalid file format or malformed map data."},
        500: {"description": "Server error processing the file."}
    }
)
def set_map(file: UploadFile = File(...)):
    """
    Uploads and parses an input file to set the current environment map.

    **Supported Formats:**
    - **JSON**: must contain `rows`, `cols`, and a list of `tiles`.
    - **TXT**: a grid of characters where `o` is a walkable tile and `x` is an obstacle.

    Example of a 3x5 map in TXT format:
    ```
    oooox
    oxxoo
    ooooo
    ``` 

    Example of a 1x3 map in JSON format:
    ```json
    // note that x corresponds to rows and y to colums
    {
        "rows": 1,
        "cols": 3,
        "tiles": [
            {"x": 0, "y": 0, "walkable": true},
            {"x": 0, "y": 1, "walkable": true},
            {"x": 0, "y": 2, "walkable": false}
        ]
    }
    ```
 
    Raises:
        HTTPException(400): If the file extension is not supported or parsing fails.
    """

    suffix = Path(file.filename).suffix.lower()

    try:
        if suffix == ".json":
            parser = JsonMapParser.load_from_stream(file.file)
        elif suffix == ".txt":
            parser = TxtMapParser.load_from_stream(file.file)
        else:
            raise HTTPException(status_code=400, detail="Unsupported map format")
        
        parsed_map = parser.parse()

    except ValueError as e:
        # Catch logic errors (bad json, uneven rows)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Catch unexpected errors
        raise HTTPException(status_code=400, detail="Failed to process map file")

    state.current_map = parsed_map

    logger.debug(f"Map set from file {file.filename}.")

    return {
        "rows": parsed_map.shape[0],
        "cols": parsed_map.shape[1],
        "message": "Map successfully loaded",
    }


@app.post(
    "/clean",
    response_model=CleanResponse,
    summary="Execute Cleaning Session",
    response_description="A report of the cleaning run.",
    responses={
        400: {"description": "Map not set or invalid session parameters."},
        422: {"description": "Validation error in request body."}
    }
)
def clean(req: CleanRequest):
    """
    Execute a cleaning session.

    The robot attempts to move according to the 
    `plan`. If a collision occurs (moving to a non-walkable tile), the session 
    terminates immediately, and the status is returned as 'ERROR'.

    Additionally, the session details are saved to a SQLite database for future reference.
    """
    if state.current_map is None:
        raise HTTPException(
            status_code=400, 
            detail="Map not set. Please upload a map via /set-map first."
        )

    env = GridEnv(state.current_map)
    
    if req.robot_type == "basic":
        agent = BasicAgent()
    elif req.robot_type == "premium":
        agent = PremiumAgent()

    plan = [
        Action(ID=a.direction, reps=a.steps)
        for a in req.plan
    ]

    session = CleaningSession(
        env=env,
        agent=agent,
        plan=plan,
        start_xy=req.start_pos,
    )

    session.run()

    report = session.get_report()
    state.db.save_session(report)

    return CleanResponse(
        status=report.status,
        cleaned_tiles=report.cleaned_list,
    )


@app.get(
    "/history",
    summary="Download Session History",
    response_class=StreamingResponse,
    responses={
        200: {
            "description": "A CSV file containing all past session records.",
            "content": {"text/csv": {}}
        }
    }
)
def history():
    """
    Streams the full database of cleaning sessions as a CSV file download.
    
    **Columns included:**
    - `id`: session ID 
    - `status`: session final status
    - `start_time`: timestamp when session started
    - `duration`: total session duration in seconds
    - `num_actions`: number of movement instructions executed during the session
    - `num_cleaned_tiles`: total number of tiles cleaned during the session
    """
    csv_stream = state.db.get_history_stream()

    logger.debug("Session history CSV generated.")
    
    return StreamingResponse(
        csv_stream,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=history.csv"
        }
    )
