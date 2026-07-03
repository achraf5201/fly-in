from parsing import Parser
from drone import Drones
from graph import Graph
from typing import List
from algo import Dijkstra_MA
import sys
from collections import defaultdict

class Simulation:
    def get_cost(self, graph, paths, extra_cost):
        graph_dict = {node["name"]: node for node in graph}

        for cost, path in paths:

            for i in range(len(path) - 1):
                current_node_name = path[i]
                next_node_name = path[i + 1]

                if current_node_name in graph_dict:
                    current_node = graph_dict[current_node_name]

                    for destination_zone in current_node.get("dst", []):
                        if destination_zone["name"] == next_node_name:

                            nb_drones_passed = min(
                                destination_zone["max_link_capacity"],
                                destination_zone["max_drones"],
                            )

                            destination_zone["nb_drones_passed"] = nb_drones_passed
                            destination_zone["nb_drone_passed_in_one_turn"] = (
                                destination_zone["cost"] * nb_drones_passed
                            )
                            break

        # for g in graph:
        #     print(g, "\n")
        return graph

    def sort_paths(self, nb_drones, paths, graph):
        new_path = []
        
        for cost, path in paths:
            total_turns = 0
            
            for i in range(len(path) - 1):
                current_node_name = path[i]
                next_node_name = path[i + 1]
                
                for zone in graph:
                    if zone["name"] == current_node_name:
                        for node in zone["dst"]:
                            if node.get("name") == next_node_name:
                                drones_passed = node.get("nb_drones_passed", 0)
                                
                                if drones_passed <= 0:
                                    drones_passed = 1 

                                if drones_passed >= nb_drones:
                                    total_turns += 1 * node["cost"]
                                else:
                                    total_turns += (nb_drones / drones_passed) * node["cost"]
                                break 
                        break
                        
            new_path.append((cost, path, total_turns))
            
        new_path.sort(key=lambda x: (x[2], x[0]))
        print(new_path)
        return new_path

    def path_to_drone(self, drones, graph, paths, start_zone, end_zone):
        new_graph = self.get_cost(graph, paths, 0)
        self.sort_paths(4, paths, new_graph)
        # turn = 0
        # print(paths)
        # for _, path in paths:
        #     for zone in path:
        #         nb_dr_pass = 0
        #         for drone in drones:
        #             print(drone)
        #             if zone == drone:I
        #                 continue
        #             if zone == end_zone:
        #                 drone.is_finished = True
        #             for node in new_graph:
        #                 print(node)

        #         turn += 1


g = Graph()
g.structured_data()

A = Dijkstra_MA()
s = Simulation()
d = Drones()
d.create_drones(4, "start")
# print(d.drones)
t = A.dijkstra(g.graph, "start", "goal", 4)
# for ge in g.visual_graph:
#     print(ge, "\n")
s.path_to_drone(d.drones, g.visual_graph, t, "start", "goal")
