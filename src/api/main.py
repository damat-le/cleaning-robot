import uuid
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse

from src.core import Action
from src.env import DirtyGridEnv
from src.agent import BasicAgent, PremiumAgent
from src.session import CleaningSession
from src.utils.log import setup_logger
from src.utils.map import JsonMapParser, TxtMapParser
from src.api.plan_parser import parse_plan
from src.utils.config import AppConfig
from src.utils.persistence import SessionRepository, SessionRecord
from src.api.app_state import AppState
from src.api.dependencies import get_app_state, get_db
from src.api.schemas import CleanRequest, CleanResponse, SetMapResponse

#------------------------------------------------
# App Initialization
#------------------------------------------------
logger = logging.getLogger(__name__)

# Define the Lifespan Context Manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup Logic 

    # Load configuration and initialize resources 
    CONFIG_PATH = "configs/app.json"
    config = AppConfig.from_json(CONFIG_PATH)
    
    # Setup logging
    setup_logger(config.logger)

    # Attach resources to app.state so dependencies can access them 
    logger.debug("Initializing application...")
    app.state.app_state = AppState(
        db=SessionRepository(config.db.path),
    )
    logger.debug("Initialization done.")

    yield 

    # Shutdown Logic
    pass

# Initialize FastAPI app
app = FastAPI(
    title="ArtiCleaning Robot API",
    description="REST API to control ArtiCleaning household robots",
    version="1.0.0",
    lifespan=lifespan,
)


#------------------------------------------------
# set-map endpoint
#------------------------------------------------

@app.post(
    "/set-map",
    response_model=SetMapResponse,
    summary="Upload Environment Map",
    response_description="Confirmation of map loaded.",
    status_code=200,
    responses={
        400: {"description": "Invalid file format or malformed map data."},
        500: {"description": "Server error processing the file."}
    }
)
def set_map(
    file: UploadFile = File(...),
    state: AppState = Depends(get_app_state)
    ) -> SetMapResponse:
    """
    Uploads and parses an input file to set the current environment map.

    **Important**: 
    A unique `map_id` is returned for each successfully uploaded map. This ID must be used in subsequent `/clean` requests to specify which map the robot must operate on. (This avoids that different users overwrite each other's maps in a multi-user scenario.)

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
    map_id = str(uuid.uuid4())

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

    state.maps[map_id] = parsed_map

    logger.debug(f"Map set from file {file.filename}.")

    return SetMapResponse(
        map_id=map_id,
        rows=parsed_map.shape[0],
        cols=parsed_map.shape[1],
        message="Map successfully loaded"
    )


#------------------------------------------------
# clean endpoint
#------------------------------------------------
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
def clean(
    req: CleanRequest,
    state: AppState = Depends(get_app_state)
    ):
    """
    Execute a cleaning session.

    The robot attempts to move according to the 
    `plan`. If a collision occurs (moving to a non-walkable tile), the session 
    terminates immediately, and the status is returned as 'ERROR'.

    Additionally, the session details are saved to a SQLite database for future reference.
    """
    try:
        env_map = state.maps[req.map_id]
    except KeyError:
        raise HTTPException(
            status_code=400, 
            detail=f"Map ID {req.map_id} not found. Please provide a valid map_id or upload a map via /set-map first."
        )

    env = DirtyGridEnv(env_map)
    
    motion_plan = parse_plan(req.plan)
    
    if req.robot_type == "basic":
        agent = BasicAgent(motion_plan)
    elif req.robot_type == "premium":
        agent = PremiumAgent(motion_plan)

    session = CleaningSession(
        env=env,
        agent=agent,
        motion_plan=motion_plan,
        start_xy=req.start_pos,
    )

    session.run()

    # Create a session record and save to DB
    session_id = str(uuid.uuid4())
    report = session.get_result()
    report = SessionRecord(
        session_id=session_id,
        map_id=req.map_id,
        **report
    )
    state.db.save_session(report)

    return CleanResponse(
        session_id=report.session_id,
        status=report.status,
        cleaned_tiles=report.cleaned_list,
    )


#------------------------------------------------
# history endpoint
#------------------------------------------------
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
def history(db: SessionRepository = Depends(get_db)):
    """
    Streams the full database of cleaning sessions as a CSV file download.
    
    **Columns included:**
    - `id`: internal DB ID
    - `session_id`: session ID 
    - `status`: session final status
    - `start_time`: timestamp when session started
    - `duration`: total session duration in seconds
    - `num_actions`: number of movement instructions executed during the session
    - `num_cleaned_tiles`: total number of tiles cleaned during the session
    - `map_id`: ID of the map used during the session
    """
    csv_stream = db.get_history_stream()

    logger.debug("Session history CSV generated.")
    
    return StreamingResponse(
        csv_stream,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=history.csv"
        }
    )
