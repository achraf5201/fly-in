import heapq
from typing import Dict, List, Any, Tuple
from collections import defaultdict


class Dijkstra_MP:
    """Finds up to k distinct simple paths from start to end by running
    Dijkstra once, then re-running it with each used path's edges removed
    one at a time, so drones aren't stuck funneling through one route."""

    def _shortest_path(self, adj_graph, start, end, blocked_edges):
        dist = {start: 0}
        prev = {}
        heap = [(0, start)]
        seen = set()

        while heap:
            d, node = heapq.heappop(heap)
            if node in seen:
                continue
            seen.add(node)
            if node == end:
                break

            for neighbor, weight in adj_graph.get(node, []):
                if (node, neighbor) in blocked_edges:
                    continue
                nd = d + weight
                if neighbor not in dist or nd < dist[neighbor]:
                    dist[neighbor] = nd
                    prev[neighbor] = node
                    heapq.heappush(heap, (nd, neighbor))

        if end not in dist:
            return None

        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        return path

    def dijkstra(self, adj_graph: Dict[str, List[Tuple[str, float]]], start: str, end: str, k: int = 1) -> List[List[str]]:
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

        return paths


class Pathfinder:
    def __init__(self, graph_adapter):
        self.graph = graph_adapter
        self.dijkstra_mp = Dijkstra_MP()

    def pathfinding(self) -> Dict[int, List[List[Any]]]:
        adj_graph: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        for c in self.graph.connections:
            adj_graph[c.zone1.name].append((c.zone2.name, 1))
            adj_graph[c.zone2.name].append((c.zone1.name, 1))

        raw_paths = self.dijkstra_mp.dijkstra(adj_graph, self.graph.start.name, self.graph.end.name, k=5)

        object_paths = [
            [self.graph.all_zones[name] for name in path_names]
            for path_names in raw_paths
        ]

        return {0: object_paths}
