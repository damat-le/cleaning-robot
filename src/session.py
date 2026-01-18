import logging
from time import time
from enum import Enum
from datetime import datetime
from dataclasses import dataclass
from src.utils.config import SessionConfig, LogConfig
from src.utils.log import setup_logger

logger = logging.getLogger('session')

class SessionStatus(Enum):
    NOT_STARTED = "NOT_STARTED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"

class SessionError(Exception):
    """Custom exception for session-related errors."""
    pass

class CollisionError(SessionError):
    """Raised when the agent tries to move on a non-walkable tile (obstacle or out of bounds)."""
    pass

class CleaningSession:

    def __init__(self):
        self.status = SessionStatus.NOT_STARTED
        self.start_t = None
        self.end_t = None
        self.actions_count = 0
        self.cleaned_list = []

    def setup(self, c: SessionConfig) -> None:
        #NOTE: consider moving this to __init__ (dependency injection pattern)
        #NOTE: consider moving logging setup outside of this class

        # setup variables
        self.env = c.env
        self.agent = c.agent
        self.plan = c.plan
        self.start_xy = c.start_xy

        setup_logger(c.log_config)

    def run(self) -> SessionStatus: 
        logger.debug('-------- Session started --------')
        self.status = SessionStatus.RUNNING
        self.start_t = time()

        try: 
            self.action_perception_loop()
            self.end_t = time()

        except CollisionError as e:
            self.end_t = time()
            self.status = SessionStatus.ERROR
            logger.error(f' -------- Session ended, status: {self.status} -------- ')
            logger.error(f'CollisionError: {e}')
            return self.status
        
        except Exception as e:
            self.end_t = time()
            self.status = SessionStatus.ERROR
            logger.error(f' -------- Session ended, status: {self.status} -------- ')
            logger.error(f'SystemFailure: {e}')
            return self.status

        self.status = SessionStatus.COMPLETED
        m = f'-------- Session ended, status: {self.status} --------'
        logger.debug(m)
        return self.status

    def action_perception_loop(self):
        """Implements the action-perception loop."""

        # initialize environment
        obs = self.env.reset(self.start_xy)
        r = self.agent.act(obs)
        self.handle_response(obs.xy, r)

        # action-perception loop
        for action in self.plan:
            for _ in range(action.reps):
                obs = self.env.step(action.ID)
                r = self.agent.act(obs)
                self.handle_response(obs.xy, r)

    def handle_response(self, current_xy: tuple[int, int], response: bool) -> None:
        self.actions_count += 1
        if response:
            self.cleaned_list.append(current_xy)

    def get_report(self) -> dict:
        """Constructs the report required by the API and DB."""
        return SessionRecord(
            status=self.status,
            start_time=self.start_t,
            duration=self.end_t - self.start_t,
            cleaned_list=self.cleaned_list,
            actions_count=self.actions_count,
            cleaned_count=len(self.cleaned_list),
        )


@dataclass
class SessionRecord:
    status: str
    start_time: float
    duration: float
    cleaned_list: list[tuple[int, int]]
    actions_count: int
    cleaned_count: int

    def __post_init__(self):
        self.start_time = self.format_start_time()
        self.duration = self.format_duration()

    def format_start_time(self) -> str:
        """Convert start_time to datetime timestamp"""
        return datetime.fromtimestamp(self.start_time).strftime('%Y-%m-%d %H:%M:%S')
    
    def format_duration(self) -> float:
        """Round duration (s) to the 4 decimal places"""
        return round(self.duration, 4)
    