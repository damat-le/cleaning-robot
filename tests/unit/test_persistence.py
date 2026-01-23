import pytest
import csv
from src.utils.persistence import SessionRecord, MapRecord
from src.session import SessionStatus

def test_save_and_retrieve_session(mock_repo):
    record = SessionRecord(
        session_id="123",
        map_id="map-1",
        status=SessionStatus.COMPLETED.value,
        start_time=1700000000.0,
        duration=10.5,
        cleaned_list=[(0,0), (0,1)],
        actions_count=5,
        cleaned_count=2
    )
    
    mock_repo.save_session(record)
    
    stream = mock_repo.get_history_stream()
    reader = csv.DictReader(stream)
    rows = list(reader)
    
    assert len(rows) == 1
    assert rows[0]['session_id'] == "123"

def test_save_and_retrieve_map(mock_repo, numpy_map):
    map_record = MapRecord(
        map_id="map-1",
        map_np=numpy_map
    )
    mock_repo.save_map(map_record)
    retrieved_map = mock_repo.get_map("map-1")

    assert retrieved_map.map_id == map_record.map_id
    assert (retrieved_map.map_np == map_record.map_np).all()