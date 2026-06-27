from typing import List, Any
from parsing import Parser
from collections import defaultdict
import sys


class Graph:
    def __init__(self):
        self.visual_graph: List[Any] = []
        self.graph: List[List[Any]] = defaultdict(list)

    def connecte_hubs(self, all_hubs, connections):
        graph_dict = {}
        for c in connections:
            if c.src not in all_hubs or c.dst not in all_hubs:
                continue
            src_obj = all_hubs[c.src]
            dst_obj = all_hubs[c.dst]

            zone = dst_obj.metadata.zone.lower()
            if zone in ["normal", "priority"]:
                cost = 1
            elif zone == "restricted":
                cost = 2
            else:
                cost = sys.maxsize

            dst_info = {
                "name": c.dst,
                "cordonite": (dst_obj.x, dst_obj.y),
                "cost": cost,
            }
            if c.src not in graph_dict:
                graph_dict[c.src] = {
                    "name": c.src,
                    "src": {
                        "cordonite": (src_obj.x, src_obj.y),
                        "color": src_obj.metadata.color,
                        "zone": src_obj.metadata.zone,
                        "max_drone": src_obj.metadata.max_drones,
                        "dst": [],
                        "max_link_capacity": c.max_link_capacity,
                    },
                }
            self.graph[src_obj.name].append((dst_obj.name, cost))
            self.graph[dst_obj.name].append((src_obj.name, cost))
            graph_dict[c.src]["src"]["dst"].append(dst_info)
        self.visual_graph = list(graph_dict.values())

    def structured_data(self):
        p = Parser()
        p.main()

        all_hubs = {}
        all_hubs.update(p.start_hub)
        all_hubs.update(p.hub)
        all_hubs.update(p.end_hub)
        self.connecte_hubs(all_hubs, p.connection)
        for key, _ in p.end_hub.items():
            self.graph[key].append((None, None))

    def calculate_turn(self):
        



g = Graph()
g.structured_data()
# print(dict(g.graph))
# print("\n\n")
print(g.visual_graph)
