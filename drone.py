from enum import Enum
from typing import List, Any


class ZoneType(Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Drone:
    """Refactored to match what Simulation.setup_drones() expects."""

    _id_counter = 1

    def __init__(self, path: List[Any], start_zone: Any, end_zone: Any):
        self.id = Drone._id_counter
        Drone._id_counter += 1
        self.path = path
        self.start_zone = start_zone
        self.end_zone = end_zone
        self.current_zone = start_zone
        self.pos = 0
        self.in_transit = False

    @property
    def finished(self) -> bool:
        return self.current_zone == self.end_zone
