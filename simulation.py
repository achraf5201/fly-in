"""Turn-by-turn simulation of drones moving across the hub graph."""

from __future__ import annotations

import sys
from typing import Dict, List, Optional, Union

from color import Colors
from drone import Drone
from graph import Graph
from pathfinder import Pathfinder
from parsing import Connection
from parsing import Hub as Zone


class Simulation:
    """Simulates drones moving turn by turn from a graph's start to end."""

    def __init__(self, graph: Graph) -> None:
        """Initialize the simulation for a fully built graph.

        Args:
            graph: The graph to route and move drones through.
        """
        self.graph: Graph = graph
        self.colors_obj: Colors = Colors()
        self.paths: Pathfinder = Pathfinder(graph)
        self.drones: List[Drone] = []

    def setup_drones(self) -> None:
        """Compute routes and create one drone per requested drone slot.

        Each drone is assigned to whichever discovered route currently
        has the lowest cumulative cost, so drones are spread across
        the available routes rather than all taking the cheapest one.
        """
        assert self.graph.start is not None, "graph has no start hub"
        assert self.graph.end is not None, "graph has no end hub"
        start_zone = self.graph.start
        end_zone = self.graph.end

        pathss = self.paths.pathfinding()

        for _ in range(self.graph.nb_drones):
            m_cost_path = self.paths.path_finder.cost_path
            max_index = m_cost_path.index(min(m_cost_path))
            self.paths.path_finder.cost_path[max_index] += 1
            path = pathss[max_index]
            d = Drone(path, start_zone, end_zone)
            self.drones.append(d)
            start_zone.drones.append(d)

    def play_turn(self) -> None:
        """Advance the simulation turn by turn until every drone arrives.

        Prints each turn's moves as they happen and a final turn count.
        """
        traffic: Dict[str, int] = {}
        all_turns: List[str] = []
        while not self.all_finished():
            for c in self.graph.connections:
                traffic[c.name] = len(c.drones)

            moves_in_turn: List[str] = []
            for d in self.drones:
                if d.finished:
                    continue
                current_zone = d.path[d.pos]
                next_zone = d.path[d.pos + 1]
                conn: Optional[Connection] = None
                for connections in self.graph.connections:
                    if (
                        connections.name
                        == f"{current_zone.name}-{next_zone.name}"
                        or connections.name
                        == f"{next_zone.name}-{current_zone.name}"
                    ):
                        conn = connections
                if conn is None:
                    print("connection error")
                    sys.exit(1)

                target: str
                if next_zone.metadata.zone != "restricted":
                    if (
                        len(next_zone.drones) >= next_zone.metadata.max_drones
                    ) or (traffic[conn.name] >= conn.max_link_capacity):
                        continue
                    traffic[conn.name] += 1
                    self.move_drone(d, current_zone, next_zone)
                    target = next_zone.name
                elif d.in_transit:
                    if len(next_zone.drones) >= next_zone.metadata.max_drones:
                        continue
                    self.move_drone(d, conn, next_zone)
                    d.in_transit = False
                    traffic[conn.name] -= 1
                    target = next_zone.name
                else:
                    if (
                        len(next_zone.drones) + traffic[conn.name]
                        >= next_zone.metadata.max_drones
                    ) or (traffic[conn.name] >= conn.max_link_capacity):
                        continue
                    traffic[conn.name] += 1
                    self.move_drone(d, current_zone, conn, True)
                    target = conn.name
                    d.in_transit = True
                if d.in_transit:
                    moves_in_turn.append(
                        f"D{d.id}-{self.colors_obj._color_text(target, '')}"
                    )
                    continue
                zone_color = self.graph.all_zones[target].metadata.color
                moves_in_turn.append(
                    f"D{d.id}-{
                        self.colors_obj._color_text(target, zone_color)}"
                )
            if not moves_in_turn:
                break
            all_turns.append(" ".join(moves_in_turn))
        for turn in all_turns:
            print(f"{turn}")

        print("Total Turns", len(all_turns))

    def all_finished(self) -> bool:
        """Whether every drone has reached the graph's end zone."""
        assert self.graph.end is not None, "graph has no end hub"
        return len(self.graph.end.drones) == self.graph.nb_drones

    def is_connection(self, curr: str, nxt: str) -> Optional[Connection]:
        """Find the connection between two zone names, in either direction.

        Args:
            curr: Name of one of the two hubs.
            nxt: Name of the other hub.

        Returns:
            The matching :class:`~parsing.Connection`, or ``None`` if
            no connection links the two hubs.
        """
        for conn in self.graph.connections:
            if conn.zone1 is None or conn.zone2 is None:
                continue
            if (conn.zone1.name == curr and conn.zone2.name == nxt) or (
                conn.zone1.name == nxt and conn.zone2.name == curr
            ):
                return conn
        return None

    def move_drone(
        self,
        d: Drone,
        froom: Union[Zone, Connection],
        to: Union[Zone, Connection],
        to_conn: bool = False,
    ) -> None:
        """Move a drone from one zone/connection to another.

        Args:
            d: The drone to move.
            froom: The zone or connection the drone is leaving.
            to: The zone or connection the drone is entering.
            to_conn: Whether ``to`` is a connection the drone is
                entering transit on, rather than a hub. When ``True``
                the drone's path position is not advanced yet, since
                it hasn't reached the next hub.
        """
        if not to_conn:
            d.pos += 1

        d.current_zone = to
        if d in froom.drones:
            froom.drones.remove(d)
        to.drones.append(d)

    def run(self) -> None:
        """Set up drones and run the simulation to completion."""
        try:
            self.setup_drones()
            self.play_turn()
        except AssertionError as e:
            print(e)
            sys.exit()
