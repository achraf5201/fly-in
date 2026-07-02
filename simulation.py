from parsing import Parser
from drone import Drones
from graph import Graph
from typing import List
from algo import Dijkstra_MA
import sys


class Simulation:
    def path_to_drone(self, drones, graph, paths):
        pass


g = Graph()
g.structured_data()

A = Dijkstra_MA()
s = Simulation()
d = Drones()
d.create_drones(4, "start")
print(d.drones)
t = A.dijkstra(g.graph, "start", "goal", 4)
s.path_to_drone(d.drones, g.visual_graph, t)
