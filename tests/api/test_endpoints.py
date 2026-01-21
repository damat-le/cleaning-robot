import pytest

# ----------------------------------------------------------------
# Map Upload Tests
# ----------------------------------------------------------------

def test_set_map_json(client, sample_json_map):
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    response = client.post("/set-map", files=files)
    assert response.status_code == 200
    data = response.json()
    assert "map_id" in data
    assert data["rows"] == 3
    assert data["cols"] == 3

def test_set_map_txt(client, sample_txt_map):
    """Test the TXT parser integration."""
    files = {'file': ('map.txt', sample_txt_map, 'text/plain')}
    response = client.post("/set-map", files=files)
    
    assert response.status_code == 200
    data = response.json()
    assert data["rows"] == 3
    assert data["cols"] == 4 # The sample txt map is 3x4

def test_set_map_invalid_format(client):
    """Test uploading an unsupported file extension."""
    files = {'file': ('map.png', b'fake-image', 'image/png')}
    response = client.post("/set-map", files=files)
    assert response.status_code == 400

# ----------------------------------------------------------------
# Cleaning Tests
# ----------------------------------------------------------------

def test_clean_basic_success(client, sample_json_map):
    """Test a standard successful run with Basic robot."""
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    map_id = client.post("/set-map", files=files).json()["map_id"]

    # Plan: Start (0,0) -> South (1,0) -> East (1,1)
    payload = {
        "map_id": map_id,
        "start_pos": [0, 0],
        "robot_type": "basic",
        "plan": [
            {"direction": "S", "steps": 1},
            {"direction": "E", "steps": 1}
        ]
    }
    
    response = client.post("/clean", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "COMPLETED"
    # Basic robot cleans every tile it lands on.
    # Path: (0,0) -> (1,0) -> (1,1). Total 3 tiles.
    assert len(data["cleaned_tiles"]) == 3 

def test_clean_premium_efficiency(client, sample_json_map):
    """
    Test that Premium robot skips already clean tiles.
    Path: (0,0) -> (1,0) -> (0,0)
    """
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    map_id = client.post("/set-map", files=files).json()["map_id"]

    payload = {
        "map_id": map_id,
        "start_pos": [0, 0],
        "robot_type": "premium",
        "plan": [
            {"direction": "S", "steps": 1},
            {"direction": "N", "steps": 1} 
        ]
    }
    
    response = client.post("/clean", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "COMPLETED"
    # It visits (0,0) twice. 
    # 1st visit: Dirty -> Cleaned.
    # 2nd visit: Clean -> Skipped.
    # Unique cleaned tiles should be (0,0) and (1,0).
    assert len(data["cleaned_tiles"]) == 2

def test_clean_collision_flow(client, sample_json_map):
    """Test that collisions return 200 OK but with status=ERROR in the body."""
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    map_id = client.post("/set-map", files=files).json()["map_id"]

    # (0,0) -> East (0,1) -> East (0,2) [WALL]
    payload = {
        "map_id": map_id,
        "start_pos": [0, 0],
        "robot_type": "basic",
        "plan": [
            {"direction": "E", "steps": 2}
        ]
    }
    
    response = client.post("/clean", json=payload)
    assert response.status_code == 200 # The API call succeeded, the robot failed
    data = response.json()
    
    assert data["status"] == "ERROR"
    # Should have cleaned (0,0) and (0,1) before crashing.
    assert len(data["cleaned_tiles"]) == 2

def test_clean_invalid_map_id(client):
    """Test 400 error when map_id doesn't exist."""
    payload = {
        "map_id": "non-existent-id",
        "start_pos": [0, 0],
        "robot_type": "basic",
        "plan": [{"direction": "N", "steps": 1}]
    }
    response = client.post("/clean", json=payload)
    assert response.status_code == 400

def test_clean_invalid_plan(client, sample_json_map):
    """Test 422 validation error for bad input schema."""
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    map_id = client.post("/set-map", files=files).json()["map_id"]

    payload = {
        "map_id": map_id,
        "start_pos": [0, 0],
        "robot_type": "basic",
        "plan": [
            {"direction": "UP", "steps": 1} # Invalid Enum
        ]
    }
    response = client.post("/clean", json=payload)
    assert response.status_code == 422

# ----------------------------------------------------------------
# History Tests
# ----------------------------------------------------------------

def test_history_endpoint(client, sample_json_map):
    # 1. Generate data
    files = {'file': ('map.json', sample_json_map, 'application/json')}
    map_id = client.post("/set-map", files=files).json()["map_id"]
    
    client.post("/clean", json={
        "map_id": map_id,
        "start_pos": [0, 0],
        "robot_type": "basic",
        "plan": [{"direction": "S", "steps": 1}]
    })

    # 2. Download history
    response = client.get("/history")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "session_id" in response.text