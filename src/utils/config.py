from __future__ import annotations
from dataclasses import dataclass
from src.core import Action, Agent, Env


@dataclass
class SessionConfig:
    env: Env
    agent: Agent  
    plan: list[Action]
    start_xy: tuple[int, int]
    log_config: LogConfig


@dataclass
class LogConfig:
    log_dir: str
    log_level: str  # options: "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
