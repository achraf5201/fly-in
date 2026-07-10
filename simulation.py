from parsing import Parser
from drone import Drones
from graph import Graph
from algo import Dijkstra_MP
from typing import List, Any, Union, Dict, Tuple
from collections import Counter
import sys


class Path:
    def __init__(
        self,
        path_id: int,
        nodes: List[str],
        cost: Union[float, int],
        min_cost: Union[float, int],
    ):
        self.id = path_id
        self.nodes = nodes
        self.cost = cost
        self.min_cost = min_cost
        self.current_traffic = 0


class Simulation:
    def __init__(self, parser: Parser, graph: Graph, path_data):
        self.parser = parser
        self.graph = graph
        # print("=========", graph.graph)
        self.zones = graph.all_hubs

        self.connection_dict = {}
        for conn in parser.connection:
            self.connection_dict[(conn.src, conn.dst)] = conn
            self.connection_dict[(conn.dst, conn.src)] = conn

        self.paths: List[List[str]] = path_data
        self.bottleneck_capacity: List[Union[float, int]] = []
        self.drones: List[Any] = []
        self.path_objs: List[Path] = []
        self.history: List[Dict[int, str]] = []

    def get_min_cost(self):
        for path in self.paths:
            min_cost = float("inf")
            previous_zone = path[0]
            for zone in path[1:]:
                min_cost = min(
                    self.zones[zone].metadata.max_drones,
                    self.connection_dict[
                        (previous_zone, zone)
                    ].max_link_capacity,
                    min_cost,
                )
                previous_zone = zone
            self.bottleneck_capacity.append(min_cost)
        print(self.bottleneck_capacity)

    def assign_cost_to_path(self, path):
        cost = 0
        for zone in path[1:]:
            if self.zones[zone].metadata.zone.lower() == "normal":
                cost += 1
            elif self.zones[zone].metadata.zone.lower() == "priority":
                cost += 0.9
            elif self.zones[zone].metadata.zone.lower() == "restricted":
                cost += 2
            else:
                cost += sys.maxsize
        return cost

    def assign_cost_to_drone(self):
        self.path_objs = Path(
            (
                i,
                self.paths[i],
                self.assign_cost_to_path(self.paths[i]),
                self.bottleneck_capacity[i],
            )
            for i in range(len(self.paths))
        )
        for d in self.drones:
            best_cost = float("inf")
            best_path = None
            for path in self.path_objs:
                bottleneck_capacity = 0
                if bottleneck_capacity <= 0:
                    continue
                score = (path.cost + path.current_traffic) / bottleneck_capacity
                if score <= best_cost:
                    best_cost = score
                    best_path = path
            if best_path:
                best_path.current_traffic += 1
                d.path = best_path
            else:
                print(f"Warning: Could not assign a valid path to drone {d.id}")
        
    def run(self):
        pass


if __name__ == "__main__":
    parser = Parser()
    parser.read_from_file("01_linear_path.txt")
    parser.check_requirement()

    g = Graph()
    g.structured_data()

    start_hub_name = (
        list(parser.start_hub.keys())[0] if parser.start_hub else "start"
    )
    end_hub_name = list(parser.end_hub.keys())[0] if parser.end_hub else "goal"

    nb_drones = parser.nb_drones if parser.nb_drones > 0 else 4

    algo = Dijkstra_MP()
    paths_data = algo.dijkstra(g.graph, start_hub_name, end_hub_name, k=4)

    d = Drones()
    d.create_drones(nb_drones, start_hub_name)

    sim = Simulation(parser, g, paths_data)
    sim.get_min_cost()
    # sim.run()
