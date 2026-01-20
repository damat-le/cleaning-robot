import pytest
import numpy as np
import tempfile
import os
from pathlib import Path
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.dependencies import get_db, get_app_state
from src.utils.persistence import SessionRepository
from src.api.app_state import AppState

@pytest.fixture
def temp_db_path():
    fd, path = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    yield Path(path)
    os.remove(path)

@pytest.fixture
def mock_repo(temp_db_path):
    return SessionRepository(temp_db_path)

@pytest.fixture
def test_app_state(mock_repo):
    return AppState(db=mock_repo)

@pytest.fixture
def client(test_app_state, mock_repo):
    app.dependency_overrides[get_app_state] = lambda: test_app_state
    app.dependency_overrides[get_db] = lambda: mock_repo
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def sample_json_map():
    return b"""{
      "rows": 3,
      "cols": 3,
      "tiles": [
        { "x": 0, "y": 0, "walkable": true },
        { "x": 0, "y": 1, "walkable": true },
        { "x": 0, "y": 2, "walkable": false },
        { "x": 1, "y": 0, "walkable": true },
        { "x": 1, "y": 1, "walkable": true },
        { "x": 1, "y": 2, "walkable": true },
        { "x": 2, "y": 0, "walkable": false },
        { "x": 2, "y": 1, "walkable": true },
        { "x": 2, "y": 2, "walkable": true }
      ]
    }"""

@pytest.fixture
def sample_txt_map():
    return b"""
    ooox
    oooo
    xooo
    """

@pytest.fixture
def numpy_map():
    # 0=Free, 1=Obstacle. (0,2) and (2,0) are walls.
    arr = np.zeros((3, 3), dtype=int)
    arr[0, 2] = 1
    arr[2, 0] = 1
    return arr