class CollisionError(Exception):
    """Raised when the agent tries to move on a non-walkable tile (obstacle or out of bounds)."""
    pass