from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, List, Union

if TYPE_CHECKING:
    from parsing import Connection, Hub


class ZoneType(Enum):
    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Drone:
    _id_counter: int = 1

    def __init__(
            self, path: List["Hub"],
            start_zone: "Hub", end_zone: "Hub") -> None:
        self.id: int = Drone._id_counter
        Drone._id_counter += 1
        self.path: List["Hub"] = path
        self.start_zone: "Hub" = start_zone
        self.end_zone: "Hub" = end_zone
        self.current_zone: Union["Hub", "Connection"] = start_zone
        self.pos: int = 0
        self.in_transit: bool = False

    @property
    def finished(self) -> bool:
        return self.current_zone == self.end_zone
