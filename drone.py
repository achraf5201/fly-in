"""Drone entity that travels along a precomputed path in the simulation."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, List, Union

if TYPE_CHECKING:
    from parsing import Connection, Hub


class ZoneType(Enum):
    """Enumeration of the zone types a hub can be tagged with."""

    NORMAL = "normal"
    PRIORITY = "priority"
    RESTRICTED = "restricted"
    BLOCKED = "blocked"


class Drone:
    """A drone traveling turn by turn along a precomputed path.

    Attributes:
        id: Unique, auto-incrementing identifier for this drone.
        path: Ordered sequence of hubs from the start zone to the end
            zone.
        start_zone: The hub the drone begins its journey at.
        end_zone: The hub the drone is trying to reach.
        current_zone: The hub or connection the drone currently
            occupies (a connection while it is mid-transit through a
            restricted zone).
        pos: Index into ``path`` of the drone's current hub.
        in_transit: Whether the drone is currently traveling across a
            connection into a restricted zone rather than sitting in
            a hub.
    """

    _id_counter: int = 1

    def __init__(
            self, path: List["Hub"],
            start_zone: "Hub", end_zone: "Hub") -> None:
        """Initialize a drone with its route and start/end hubs.

        Args:
            path: Ordered list of hubs from start to end.
            start_zone: The hub the drone begins at.
            end_zone: The hub the drone must reach.
        """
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
        """Whether the drone has reached its destination hub."""
        return self.current_zone == self.end_zone
