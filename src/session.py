from abc import ABC, abstractmethod
from time import time
from src.core import Agent, Env
from src.utils.config import SessionConfig, LogConfig
from src.utils.log import CollisionError

import logging

logger = logging.getLogger('session')

class Session(ABC):

    @abstractmethod
    def setup(self, config: SessionConfig):
        """Setup Session"""
        pass

    @abstractmethod
    def run(self):
        """Run session"""
        pass


class CleaningSession(Session):

    def __init__(self):
        self.status = "NOT_STARTED"
        self.start_t = None
        self.end_t = None
        self.actions_count = 0
        self.cleaned_list = []

    def setup_logger(self, c: LogConfig):
        pass

    def setup(self, c: SessionConfig) -> None:
        # setup variables
        self.env = c.env
        self.agent = c.agent
        self.plan = c.plan
        self.start_xy = c.start_xy

        # setup logger
        self.setup_logger(c.log_config)

    def run(self): 
        logger.debug('-------- Session started --------')
        self.status = "RUNNING"
        self.start_t = time()

        try: 
            self.action_perception_loop()
            self.end_t = time()

        except Exception as e:
            self.end_t = time()
            self.status = "ERROR"
            m = f' -------- Session ended, status: {self.status} -------- \n {e}'
            logger.error(m)
            return self.status

        self.status = "COMPLETED"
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
        return {
            "status": self.status,
            "start_time": self.start_t,
            "duration": self.end_t - self.start_t,
            "cleaned_list": self.cleaned_list,
            "actions_count": self.actions_count,
            "cleaned_count": len(self.cleaned_list),
        }


    