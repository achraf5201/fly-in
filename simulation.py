from typing import Dict, List, Optional, Union, Any

from algo import Pathfinder
from drone import Drone, ZoneType
from graph import Graph
from parsing import Parser, Connection, Hub as Zone

try:
    from colors import colorize, zone_color
except ImportError:
    def colorize(text, color): return text
    def zone_color(zone): return ""



class Simulation:
    """simulates drones moving turn by turn from a graph's start to end."""

    def __init__(self, graph: Graph) -> None:
        self.graph = graph
        self.paths = Pathfinder(graph)
        self.used_conn: Dict[str, int] = {}
        self.pathss: List[List[Zone]] = []
        self.drones: List[Drone] = []
        self.u_conn: Dict[str, int] = {}

    def _init_conn(self) -> None:
        """reset the per-connection usage counters to zero."""
        for conn in self.graph.connections:
            self.u_conn[conn.name] = 0

    # def setup_drones(self) -> None:
    #     assert self.graph.start is not None and self.graph.end is not None
    #     # paths_by_cost = self.paths.pathfinding()
    #     self.pathss = self.paths.pathfinding()

    #     for i in range(self.graph.nb_drones):
    #         path = self.pathss[i % len(self.pathss)]
    #         start_zone = self.graph.start
    #         end_zone = self.graph.end
    #         d = Drone(path, start_zone, end_zone)
    #         self.drones.append(d)
    #         start_zone.drones.append(d)

    def setup_drones(self) -> None:
        assert self.graph.start is not None and self.graph.end is not None
        self.pathss = self.paths.pathfinding()

        for i in range(self.graph.nb_drones):
            m_cost_path = self.paths.path_finder.path_bottlenecks
            max_index = m_cost_path.index(max(m_cost_path))
            self.paths.path_finder.path_bottlenecks[max_index] -= 1
            path = self.pathss[max_index]
            start_zone = self.graph.start
            end_zone = self.graph.end
            d = Drone(path, start_zone, end_zone)
            self.drones.append(d)
            start_zone.drones.append(d)

    # def _play_turn(self):
    #     while not self.all_delivered():
    #         for d in self.drones:




    def play_turn(self) -> None:
        """ running the turn on all drones"""
        all_turns: List[str] = []
        n_p = [ZoneType.NORMAL, ZoneType.PRIORITY]

        while not self.all_delivered():
            turn_moves: List[str] = []
            for c in self.graph.connections:
                self.u_conn[c.name] = len(c.drones)

            for d in self.drones:
                if d.delivered:
                    continue

                curr = d.path[d.pos]
                nxt = d.path[d.pos + 1]
                conn = self.linked_connection(curr.name, nxt.name)
                assert conn is not None

                if nxt.zone_type in n_p:
                    if len(nxt.drones) == nxt.max_drones:
                        continue

                    if self.u_conn[conn.name] == conn.max_link_capacity:
                        continue

                    self.u_conn[conn.name] += 1
                    self._move_drone(d, curr, nxt)
                    label = colorize(nxt.name, zone_color(nxt))
                    turn_moves.append(f"D{d.id}-{label}")

                elif nxt.zone_type == ZoneType.RESTRICTED:
                    if d.in_transit:
                        if len(nxt.drones) >= nxt.max_drones:
                            continue
                        self._move_drone(d, conn, nxt)
                        d.in_transit = False
                        self.u_conn[conn.name] -= 1
                        label = colorize(nxt.name, zone_color(nxt))
                        turn_moves.append(f"D{d.id}-{label}")

                    else:
                        reserved = len(nxt.drones) + len(conn.drones)
                        if reserved >= nxt.max_drones:
                            continue

                        if len(conn.drones) >= conn.max_link_capacity:
                            continue

                        self.u_conn[conn.name] += 1
                        self._move_drone(d, curr, conn, True)
                        d.in_transit = True
                        label = colorize(conn.name, zone_color(nxt))
                        turn_moves.append(f"D{d.id}-{label}")

            if turn_moves:
                all_turns.append(" ".join(turn_moves))
            else:
                break

        for turn_num, turn in enumerate(all_turns, start=1):
            print(f"Turn {turn_num}: {turn}")

        print("Total Turns", len(all_turns))

    def all_delivered(self) -> bool:
        """Whether every drone has reached the graph's end zone."""
        assert self.graph.end is not None
        return len(self.graph.end.drones) == self.graph.nb_drones

    def linked_connection(self, curr: str, nxt: str) -> Optional[Connection]:
        """Find the connection between two zone names, in either direction."""
        for conn in self.graph.connections:
            if (conn.zone1.name == curr and conn.zone2.name == nxt) or (
                    conn.zone1.name == nxt and conn.zone2.name == curr):
                return conn
        return None

    def _move_drone(
            self,
            d: Drone,
            froom: Union[Zone, Connection],
            to: Union[Zone, Connection],
            to_conn: bool = False) -> None:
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
    # 1. Parse the text data
    parser = Parser()
    parser.main() 
    
    # 2. Adapt the graph
    sim_graph = Graph(parser)
    
    # 3. Inject it into the simulation
    sim = Simulation(sim_graph)
    
    # Overwrite the default pathfinder with our adapted one
    sim.paths = Pathfinder(sim_graph) 
    
    # 4. Run to completion
    sim.run()