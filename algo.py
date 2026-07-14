import heapq
from typing import Dict, List, Any, Tuple
from collections import defaultdict


class Dijkstra_MP:
    """Finds up to k distinct simple paths from start to end by running
    Dijkstra once, then re-running it with each used path's edges removed
    one at a time, so drones aren't stuck funneling through one route."""

    def __init__(self):
        self.path_with_bottleneck_capacity = []
        self.moyene_drone = []
        self.paths = []

    def assign_path_capacity(self, dist, path):
        d = {}
        for p in path:
            d[p] = dist[p]
        self.path_with_bottleneck_capacity.append(d)

    def sort_paths_and_get_4paths(self):
        self.path_with_bottleneck_capacity = sorted(
            self.path_with_bottleneck_capacity,
            key=lambda d: sum(d.values()),
            reverse=True,
        )

    def get_moyene_drone(self, start):
        print(self.path_with_bottleneck_capacity)
        for path in self.path_with_bottleneck_capacity:
            v = float("inf")
            for p in path:
                if p != start:
                    if v > path[p]:
                        v = path[p]
            self.moyene_drone.append(v)

    def _shortest_path(self, adj_graph, start, end, blocked_edges):
        dist = {start: 0}
        prev = {}
        heap = [(0, start)]
        seen = set()

        while heap:
            current_dist, node = heapq.heappop(heap)
            if node in seen:
                continue
            seen.add(node)

            if node == end:
                break

            for neighbor, edge_weight in adj_graph.get(node, []):
                if (node, neighbor) in blocked_edges:
                    continue

                nd = current_dist + edge_weight

                if nd < dist.get(neighbor, float('inf')):
                    dist[neighbor] = nd
                    prev[neighbor] = node
                    heapq.heappush(heap, (nd, neighbor))

        if end not in prev:
            return None

        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        self.assign_path_capacity(dist, path)
        self.paths.append(path)
        return path

    def dijkstra(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        end: str,
        k: int = 1,
    ) -> List[List[str]]:
        paths: List[List[str]] = []
        blocked_edges = set()

        for _ in range(k):
            path = self._shortest_path(adj_graph, start, end, blocked_edges)
            if path is None or path in paths:
                break
            paths.append(path)
            for u, v in zip(path, path[1:]):
                blocked_edges.add((u, v))
                blocked_edges.add((v, u))


class Pathfinder:
    def __init__(self, graph_adapter):
        self.graph = graph_adapter
        self.dijkstra_mp = Dijkstra_MP()
        self.path_with_cost = {}

    def pathfinding(self) -> Dict[int, List[List[Any]]]:
        adj_graph: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        for c in self.graph.connections:
            adj_graph[c.zone1.name].append(
                (c.zone2.name, c.bottleneck_capacity)
            )
            adj_graph[c.zone2.name].append(
                (c.zone1.name, c.bottleneck_capacity)
            )
        self.dijkstra_mp.dijkstra(
            adj_graph, self.graph.start.name, self.graph.end.name, k=4
        )
        self.dijkstra_mp.sort_paths_and_get_4paths()
        self.dijkstra_mp.get_moyene_drone(self.graph.start.name)
        object_paths = [
            [self.graph.all_zones[name] for name in path_names]
            for path_names in self.dijkstra_mp.path_with_bottleneck_capacity
        ]
        self.get_path_with_cost()
        return object_paths

    def get_path_with_cost(self):
        paths = self.dijkstra_mp.paths
        for path in paths:
            for p in path:
                self.path_with_cost[p] = self.graph.all_zones[p].metadata.cost


# class Path:
#     def __init__(self, id, path):
#         self.id = id
#         self.path = []
#         self.drones = []
#         self.exist_drone = 0
#         self.cost = 0
