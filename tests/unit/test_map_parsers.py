import pytest
import io
import numpy as np
from src.utils.map import JsonMapParser, TxtMapParser

class TestJsonMapParser:
    def test_valid_parsing(self, sample_json_map):
        stream = io.BytesIO(sample_json_map)
        parser = JsonMapParser.load_from_stream(stream)
        grid = parser.parse()
        
        assert grid.shape == (3, 3)
        assert grid[0, 0] == 0  # Walkable
        assert grid[0, 2] == 1  # Obstacle

    def test_invalid_json_structure(self):
        # Missing "rows"
        data = b'{"cols": 10, "tiles": []}'
        stream = io.BytesIO(data)
        parser = JsonMapParser.load_from_stream(stream)
        with pytest.raises(ValueError, match="missing required keys"):
            parser.parse()

    def test_out_of_bounds_coords(self):
        data = b"""{
            "rows": 2, "cols": 2,
            "tiles": [{"x": 5, "y": 0, "walkable": true}]
        }"""
        stream = io.BytesIO(data)
        parser = JsonMapParser.load_from_stream(stream)
        with pytest.raises(ValueError, match="out of bounds"):
            parser.parse()

class TestTxtMapParser:
    def test_valid_parsing(self):
        data = b"ox\noo"
        stream = io.BytesIO(data)
        parser = TxtMapParser.load_from_stream(stream)
        grid = parser.parse()
        
        expected = np.array([[0, 1], [0, 0]])
        np.testing.assert_array_equal(grid, expected)

    def test_uneven_rows(self):
        data = b"oo\nooo"
        stream = io.BytesIO(data)
        parser = TxtMapParser.load_from_stream(stream)
        with pytest.raises(ValueError, match="inconsistent row lengths"):
            parser.parse()

    def test_invalid_chars(self):
        data = b"oz" # z is invalid
        stream = io.BytesIO(data)
        parser = TxtMapParser.load_from_stream(stream)
        with pytest.raises(ValueError, match="unrecognized character"):
            parser.parse()