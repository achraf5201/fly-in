import sys
from parsing import Parser
from typing import List
from collections import defaultdict


class Graph:
    def __init__(self):
        self.graph: List[List[tuple, tuple]] = []
        self.hubs_conneciotns = {}

    def add_edges(self):
        p = Parser()
        p.main()
        for h in p.start_hub:
            for c in p.connection:
                if h.name in c.src:
                    self.hubs_conneciotns[h.name] = [
                        (h.x, h.y,),
                        h.metadata.color,
                        h.metadata.zone,
                        h.metadata.max_drones,
                        c.src,
                        c.dst,
                        c.max_link_capacity,
                    ]
        for h in p.hub:
            for c in p.connection:
                if h.name in c.src:
                    self.hubs_conneciotns[h.name] = [
                        (h.x, h.y,),
                        h.metadata.color,
                        h.metadata.zone,
                        h.metadata.max_drones,
                        c.src,
                        c.dst,
                        c.max_link_capacity,
                    ]
        for h in p.end_hub:
            for c in p.connection:
                if h.name in c.src:
                    self.hubs_conneciotns[h.name] = [
                        (h.x, h.y,),
                        h.metadata.color,
                        h.metadata.zone,
                        h.metadata.max_drones,
                        c.src,
                        c.dst,
                        c.max_link_capacity,
                    ]
        print(self.hubs_conneciotns)

g = Graph()
g.add_edges()
