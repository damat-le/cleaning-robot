from __future__ import annotations
import json
from pathlib import Path
from pydantic import BaseModel, Field


class DBConfig(BaseModel):
    path: Path = Field(
        ..., 
        description="Path to the SQLite database file"
    )


class LoggerConfig(BaseModel):
    path2file: Path | None = Field(
        None, description="Optional path to the log file"
    )
    level: str = Field(
        ..., 
        description="Logging level (DEBUG, INFO, ...)"
    )
    format: str = Field(
        ..., 
        description="Log message format string"
    )


class AppConfig(BaseModel):
    db: DBConfig
    logger: LoggerConfig

    @classmethod
    def from_json(cls, path: str | Path) -> AppConfig:
        with open(path, "r") as f:
            data = json.load(f)
        return cls.model_validate(data)