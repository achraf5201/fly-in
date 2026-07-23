from typing import Dict, List, Optional, Union
import sys

from pathfinder import Pathfinder
from color import Colors
from drone import Drone
from graph import Graph
from parsing import Parser, Connection, Hub as Zone


class Simulation:
    """simulates drones moving turn by turn from a graph's start to end."""

    def __init__(self, graph: Graph) -> None:
        self.graph = graph
        self.colors_obj = Colors()
        self.paths = Pathfinder(graph)
        self.drones: List[Drone] = []

    def _init_conn(self) -> None:
        """reset the per-connection usage counters to zero."""
        for conn in self.graph.connections:
            self.u_conn[conn.name] = 0

    def setup_drones(self) -> None:
        assert self.graph.start is not None and self.graph.end is not None
        pathss = self.paths.pathfinding()

        for i in range(self.graph.nb_drones):
            m_cost_path = self.paths.path_finder.cost_path
            max_index = m_cost_path.index(min(m_cost_path))
            self.paths.path_finder.cost_path[max_index] += 1
            path = pathss[max_index]
            start_zone = self.graph.start
            end_zone = self.graph.end
            d = Drone(path, start_zone, end_zone)
            self.drones.append(d)
            start_zone.drones.append(d)

    def play_turn(self):
        traffic = {}
        all_turns = []
        while not self.all_finished():
            for c in self.graph.connections:
                traffic[c.name] = len(c.drones)

            moves_in_turn = []
            for d in self.drones:
                if d.finished:
                    continue
                current_zone = d.path[d.pos]
                next_zone = d.path[d.pos + 1]
                conn = None
                for connections in self.graph.connections:
                    if (
                        connections.name
                        == f"{current_zone.name}-{next_zone.name}"
                        or connections.name
                        == f"{next_zone.name}-{current_zone.name}"
                    ):
                        conn = connections
                if conn is None:
                    print("ERORR")
                    sys.exit()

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
                        f"D{d.id} {self.colors_obj._color_text(target, '')}"
                    )
                    continue
                moves_in_turn.append(
                    f"D{d.id} {self.colors_obj._color_text(target, self.graph.all_zones[target].metadata.color)}"
                )
            # for zone in self.graph.all_zones.values():
            #     print(
            #         f"Zone {zone.name}: {len(zone.drones)}/{zone.max_drones}"
            #     )
            # print()
            # for connection in self.graph.connections:
            #     print(
            #         f"connection {connection.name}: {len(connection.drones)}/{connection.max_link_capacity}"
            #     )

            # print("--------------------------------------")
            if not moves_in_turn:
                break
            all_turns.append(" ".join(moves_in_turn))
        for turn_num, turn in enumerate(all_turns):
            print(f"Turn {turn_num + 1}: {turn}")

        print("Total Turns", len(all_turns))

    def all_finished(self) -> bool:
        """Whether every drone has reached the graph's end zone."""
        assert self.graph.end is not None
        return len(self.graph.end.drones) == self.graph.nb_drones

    def is_connection(self, curr: str, nxt: str) -> Optional[Connection]:
        """Find the connection between two zone names, in either direction."""
        for conn in self.graph.connections:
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
        """Move a drone from one zone/connection to another."""
        if not to_conn:
            d.pos += 1

        d.current_zone = to
        if d in froom.drones:
            froom.drones.remove(d)
        to.drones.append(d)

    def run(self) -> None:
        """Set up drones and run the simulation to completion."""
        self.setup_drones()
        self.play_turn()


if __name__ == "__main__":
    parser = Parser()
    try:
        filaname = sys.argv[1]
    except IndexError as e:
        print(e)
        sys.exit()
    parser.main(filaname)

    sim_graph = Graph(parser)
    is_disconnected = sim_graph.disconnected_graph()
    if is_disconnected:
        print("disconnected graph")
        sys.exit

    sim = Simulation(sim_graph)

    sim.run()
