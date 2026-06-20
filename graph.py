import sys
from parsing import Parser
from typing import List


class Graph:
    def __init__(self):
        self.graph: List[List[tuple, tuple]] = []

    def add_edges(self):
        p = Parser()
        p.main()
        connection = p.connection
        for c in connection:
            print(c.src, c.dst)


g = Graph()
g.add_edges()
