from parsing import Parser
from drone import Drones
from graph import Graph
from algo import Dijkstra_MP # Keeping your import as provided
from typing import List, Any, Union, Dict, Tuple
from collections import Counter
import sys
import copy


class Path:
    def __init__(
        self,
        path_id: int,
        nodes: List[Any],
        cost: Union[float, int],
        zones: List[Any],
        min_cost: Union[float, int],
        current_traffic: int,
    ):
        self.id = path_id
        self.nodes = nodes
        self.cost = cost
        self.zones = zones
        self.min_cost = min_cost
        self.current_traffic = current_traffic


class Simulation:
    def __init__(self, parser: Parser, graph: Graph, path_data):
        self.parser = parser
        self.graph = graph
        self.zones = graph.all_hubs

        self.connection_dict = {}
        for conn in parser.connection:
            self.connection_dict[(conn.src, conn.dst)] = conn
            self.connection_dict[(conn.dst, conn.src)] = conn

        self.paths: List[List[str]] = path_data
        self.bottleneck_capacity: List[Union[float, int]] = []
        d = Drones()
        d.create_drones(4, "start")
        
        # Safely extract Drone objects if they are wrapped in dictionaries
        self.drones = []
        for drone_item in d.drones:
            if isinstance(drone_item, dict):
                self.drones.append(list(drone_item.values())[0])
            else:
                self.drones.append(drone_item)
                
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

    def assign_path_to_drone(self):
        for i in range(len(self.paths)):
            paths = []
            for zone in self.paths[i]:
                if zone in self.zones:
                    paths.append(self.zones[zone])
            obj = Path(
                i,
                paths,
                self.assign_cost_to_path(self.paths[i]),
                self.paths[i],
                self.bottleneck_capacity[i],
                0,
            )
            self.path_objs.append(obj)

        for d in self.drones:
            best_cost = float("inf")
            best_path = None
            for path in self.path_objs:
                bottleneck_capacity = self.bottleneck_capacity[path.id]
                if bottleneck_capacity <= 0:
                    continue
                score = (
                    path.cost + path.current_traffic
                ) / bottleneck_capacity
                if score <= best_cost:
                    best_cost = score
                    best_path = path
                    
            if best_path:
                best_path.current_traffic += 1
                d.obj_path = best_path
                # Give each drone its own copy of the nodes so .pop(0) is safe
                d.path_nodes = list(best_path.nodes)
                d.cost = 0  # Initialize drone wait timer
            else:
                print(
                    f"Warning: Could not assign a valid path to drone {d.id}"
                )

    def move_drone(self, drone):
        if drone.is_finished or not getattr(drone, 'path_nodes', None):
            return

        # Pop the current location if we are standing on it
        if drone.path_nodes and drone.path_nodes[0].name == drone.current_location:
            drone.path_nodes.pop(0)

        # Move to the next location in the list
        if drone.path_nodes:
            next_zone = drone.path_nodes.pop(0)
            drone.current_location = next_zone.name

            # Determine the wait timer penalty based on zone type
            zone_type = next_zone.metadata.zone.lower()
            if zone_type == "restricted":
                drone.cost = 2
            else:
                drone.cost = 1

            if drone.current_location == "goal":
                drone.is_finished = True

    def run(self):
        finished_drones = set()
        self.assign_path_to_drone()
        step = 0

        # Run until all drones hit the goal
        while len(finished_drones) < len(self.drones):
            step += 1
            print(f"--- Step {step} ---")
            
            for drone in self.drones:
                if not drone.is_finished:
                    src_location = drone.current_location
                    
                    # If the drone has a wait penalty, count it down and wait
                    if getattr(drone, 'cost', 0) > 1:
                        drone.cost -= 1
                        continue
                        
                    # Otherwise, move the drone
                    self.move_drone(drone)
                    
                    if src_location != drone.current_location:
                        print(f"D{drone.id}-{src_location} D{drone.id}-{drone.current_location}")

                    if drone.is_finished:
                        finished_drones.add(drone)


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

    # d = Drones()
    # d.create_drones(nb_drones, start_hub_name)
    # (Handled inside __init__ in your specific setup)

    sim = Simulation(parser, g, paths_data)
    sim.get_min_cost()
    sim.run()