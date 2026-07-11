from typing import List, Any
from parsing import Parser
from collections import defaultdict
import sys


class Graph:
    def __init__(self):
        self.visual_graph: List[Any] = []
        self.graph: List[List[Any]] = defaultdict(list)
        self.all_hubs = {}

    def connecte_hubs(self, connections):
        graph_dict = {}
        for c in connections:
            if c.src not in self.all_hubs or c.dst not in self.all_hubs:
                continue
            src_obj = self.all_hubs[c.src]
            dst_obj = self.all_hubs[c.dst]

            zone = dst_obj.metadata.zone.lower()
            if zone == "normal":
                cost = 1
            elif zone == "restricted":
                cost = 2
            elif zone == "priority":
                cost = 0.9
            else:
                cost = sys.maxsize

            dst_info = {
                "name": c.dst,
                "cordonite": (dst_obj.x, dst_obj.y),
                "cost": cost,
                "max_link_capacity": c.max_link_capacity,
                "max_drones": dst_obj.metadata.max_drones
            }
            if c.src not in graph_dict:
                graph_dict[c.src] = {
                    "name": c.src,
                    "src": {
                        "cordonite": (src_obj.x, src_obj.y),
                        "color": src_obj.metadata.color,
                        "zone": src_obj.metadata.zone,
                        "max_drones": src_obj.metadata.max_drones,
                    },
                    "dst": []
                }
            self.graph[src_obj.name].append((dst_obj.name, cost))
            self.graph[dst_obj.name].append((src_obj.name, cost))
            graph_dict[c.src]["dst"].append(dst_info)
        self.visual_graph = list(graph_dict.values())

    def put_cost(self):
        for zone in self.all_hubs:
            if self.all_hubs[zone].metadata.zone == "normal":
                self.all_hubs[zone].metadata.cost = 1
            elif self.all_hubs[zone].metadata.zone == "restricted":
                self.all_hubs[zone].metadata.cost = 2
            elif self.all_hubs[zone].metadata.zone == "priority":
                self.all_hubs[zone].metadata.cost = 0.9
            else:
                self.all_hubs[zone].metadata.cost = sys.maxsize

            

    def structured_data(self):
        p = Parser()
        p.main()

        self.all_hubs.update(p.start_hub)
        self.all_hubs.update(p.hub)
        self.all_hubs.update(p.end_hub)
        self.connecte_hubs(p.connection)
        for key, _ in p.end_hub.items():
            self.graph[key].append((None, None))
        self.put_cost()



if __name__ == "__main__":
    g = Graph()
    g.structured_data()
    for e in g.all_hubs:
        print(e)
        print(g.all_hubs[e].metadata.zone)
        print(g.all_hubs[e].metadata.cost)
        print("\n")
