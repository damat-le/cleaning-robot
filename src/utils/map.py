import json
import numpy as np
from abc import ABC, abstractmethod
from pathlib import Path

class MapParser(ABC):

    """
    The input map can be provided in two formats:

    1. As a txt file:  each row of the file represents a row of the grid; each row is a string of characters; each character in the string is either 'o' (walkable) or 'x' (non-walkable).

    2. As a json: the json contains the list of tiles; each tile is a dictionary; each dictionary contains 'x' and 'y' keys representing the coordinates of the tile, and a boolean flag key ('walkable') indicating whether the cell is walkable (true) or not (false).

    The parsed map is stored as a numpy ndarray, where walkable cells are represented by 0 and non-walkable cells are represented by 1, except if specified otherwise by the FREE and OBSTACLE parameters.
    """

    FREE: int = 0
    OBSTACLE: int = 1

    @abstractmethod
    def load(self, path2map: Path) -> np.ndarray:
        pass
    
    @abstractmethod
    def parse(
            self, 
            in_map, 
        ) -> np.ndarray:
        pass
    
    def get(self, path2map: str) -> np.ndarray:
        """Parsing pipeline"""
        path2map = Path(path2map)
        in_map = self.load(path2map)
        parsed_map = self.parse(in_map)
        return parsed_map


class JsonMapParser(MapParser):

    def load(self, path2map: Path) -> dict:
        """Simply load the JSON file"""
        with open(path2map, 'r') as f:
            in_map = json.load(f)
        return in_map
    
    def parse(self, in_map: dict) -> np.ndarray:
        """
        @NOTE: Assume that x and y coordinates in the input json are 0-indexed and correspond to row and column indices respectively.
        """
        nrows = in_map['rows']
        ncols = in_map['cols']
        tiles = in_map['tiles'] # list of dicts with x,y,walkable keys

        out_map = np.zeros((nrows, ncols), dtype=int)
        for tile in tiles:
            x = tile['x']
            y = tile['y']
            walkable = tile['walkable']
            out_map[x, y] = self.FREE if walkable else self.OBSTACLE

        return out_map


class TxtMapParser(MapParser):

    def load(self, path2map: Path) -> list[str]:
        """Load the txt file as a list of strings (by rows)"""
        with open(path2map, 'r') as f:
            in_map = f.readlines()
        return in_map
    
    def parse(self, in_map: list[str]) -> np.ndarray:
        # Remove newline characters at the end of each line
        in_map = [line.strip() for line in in_map]
        # Convert to numpy array of characters
        map_str = np.asarray(in_map, dtype='c')
        # Convert 'o' to FREE and 'x' to OBSTACLE
        out_map = np.where(map_str == b'o', self.FREE, self.OBSTACLE)
        return out_map.astype(int)