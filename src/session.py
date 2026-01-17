from abc import ABC, abstractmethod
from src.core import Agent, Env
from src.utils.config import SessionConfig, LogConfig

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
        pass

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

        # initialize environment
        obs = self.env.reset(self.start_xy)
        self.agent.act(obs)

        # action-perception loop
        for action in self.plan:
            for _ in range(action.reps):

                obs = self.env.step(action.ID)
                self.agent.act(obs)





    