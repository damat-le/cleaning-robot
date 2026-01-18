import sys
import logging
from pathlib import Path
from src.utils.config import LogConfig

class CollisionError(Exception):
    """Raised when the agent tries to move on a non-walkable tile (obstacle or out of bounds)."""
    pass

def setup_logger(c: LogConfig):
    """
    Configures the logging system.
    """
    
    # Define log format
    # [Timestamp] [Level] [Source Module]: Message
    log_format = logging.Formatter(
        fmt=c.format,
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler (optional: shows logs in the terminal too)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_format)

    # Get logger
    logger = logging.getLogger()
    logger.setLevel(c.level)

    # Clear existing handlers to avoid duplicate logs in some environments
    if logger.hasHandlers():
        logger.handlers.clear()

    logger.addHandler(console_handler)
    
    # if file is not none, log to file
    if c.path2file:
        log_file = Path(c.path2file)
        log_dir = log_file.parent
        log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(log_format)
        logger.addHandler(file_handler)
