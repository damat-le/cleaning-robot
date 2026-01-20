import json
import codecs
import numpy as np
from typing import IO
from pathlib import Path
from abc import ABC, abstractmethod

class MapParser(ABC):
    """
    Abstract Base Class for Map Parsing.
    
    Design:
    1. Factory methods (load_*) create an instance of the class holding raw data.
    2. The parse() method transforms that raw data into the standardized numpy grid.
    """

    FREE: int = 0
    OBSTACLE: int = 1
    
    def __init__(self, raw_data):
        self.raw_data = raw_data

    @classmethod
    @abstractmethod
    def load_from_stream(cls, stream: IO) -> 'MapParser':
        """Factory: create instance from a file-like object (stream)."""
        pass

    @classmethod
    def load_from_disk(cls, path: Path) -> 'MapParser':
        """Factory: create instance from a file on disk."""
        with open(path, 'rb') as f:
            return cls.load_from_stream(f)

    @abstractmethod
    def parse(self) -> np.ndarray:
        """Transform internal raw_data into a numpy grid."""
        pass


class JsonMapParser(MapParser):

    @classmethod
    def load_from_stream(cls, stream: IO) -> 'JsonMapParser':
        """
        Loads JSON from a binary stream.
        We use codecs to wrap the binary stream into a text reader for json.load.
        """
        reader = codecs.getreader("utf-8")(stream)
        try:
            raw_data = json.load(reader)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {e}")
        return cls(raw_data)
    
    def parse(self) -> np.ndarray:
        """
        @NOTE: Assume that x and y coordinates in the input json are 0-indexed and correspond to row and column indices respectively.
        """
        self.validate_raw_data()
        nrows = self.raw_data['rows']
        ncols = self.raw_data['cols']
        tiles = self.raw_data['tiles'] # list of dicts with x,y,walkable keys
        out_map = np.zeros((nrows, ncols), dtype=int)
        for tile in tiles:
            x = tile['x']
            y = tile['y']
            walkable = tile['walkable']
            out_map[x, y] = self.FREE if walkable else self.OBSTACLE
        return out_map

    def validate_raw_data(self) -> None:
        data = self.raw_data
        if 'rows' not in data or 'cols' not in data or 'tiles' not in data:
            raise ValueError("Invalid Input: JSON map missing required keys (rows, cols, tiles).")
        nrows = data['rows']
        ncols = data['cols']
        tiles = data['tiles']
        for tile in tiles:
            if 'x' not in tile or 'y' not in tile or 'walkable' not in tile:
                raise ValueError("Invalid Input: each tile must have x, y, and walkable keys.")
            x = tile['x']
            y = tile['y']
            if not (0 <= x < nrows) or not (0 <= y < ncols):
                raise ValueError(f"Invalid Input: tile coordinates ({x}, {y}) out of bounds.")

class TxtMapParser(MapParser):

    @classmethod
    def load_from_stream(cls, stream: IO) -> 'TxtMapParser':
        """
        Loads lines from a binary stream.
        Decodes bytes to strings and strips whitespace.
        """
        raw_data = []
        for line in stream:
            # Decode binary line to string and strip newline
            line_str = line.decode('utf-8').strip()
            if line_str: # Skip empty lines
                raw_data.append(line_str)
        
        if not raw_data:
            raise ValueError("Empty map file.")
            
        return cls(raw_data)
    
    def parse(self) -> np.ndarray:
        self.validate_raw_data()
        # Convert to numpy array of characters
        map_str = np.asarray(self.raw_data, dtype='c')
        # Convert 'o' to FREE and 'x' to OBSTACLE
        out_map = np.where(map_str == b'o', self.FREE, self.OBSTACLE)
        return out_map.astype(int)
    
    def validate_raw_data(self) -> None:
        row_len = len(self.raw_data[0])
        valid_chars = {'o', 'x'}
        for row in self.raw_data:
            if len(row) != row_len:
                raise ValueError("Invalid Input: inconsistent row lengths in text map.")
            for char in row:
                if char not in valid_chars:
                    raise ValueError(f"Invalid Input: unrecognized character '{char}' in text map.")