import heapq
from typing import Dict, List, Any, Tuple, Optional, Set
from collections import defaultdict


class Dijkstra_MP:
    """Finds up to k distinct simple (loopless) paths from start to end
    using Yen's algorithm.

    Instead of permanently deleting every edge of each path already found
    (which turns this into "edge-disjoint paths" and fails whenever two
    routes are forced to share a bottleneck edge, e.g. a single connection
    into the destination), Yen's algorithm only blocks edges/nodes
    *relative to the specific point where a new path needs to branch off*
    an existing one. This lets multiple distinct paths legitimately share
    a required segment (like a shared tail into the end zone) while still
    being different routes overall.
    """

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
        for path in self.path_with_bottleneck_capacity:
            v = float("inf")
            for p in path:
                if p != start:
                    if v > path[p]:
                        v = path[p]
            self.moyene_drone.append(v)

    def _dijkstra(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        end: str,
        blocked_edges: Set[Tuple[str, str]],
        blocked_nodes: Set[str],
    ) -> Tuple[Optional[List[str]], Optional[Dict[str, float]]]:
        """Plain single-source Dijkstra. Unlike the original version, this
        has no side effects (it doesn't append to self.paths) so it can
        safely be called many times per Yen's-algorithm iteration, most of
        which get thrown away. It also accepts blocked_nodes, needed to
        keep candidate paths loopless.
        """
        if start in blocked_nodes or end in blocked_nodes:
            return None, None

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
                if neighbor in blocked_nodes:
                    continue
                if (node, neighbor) in blocked_edges:
                    continue

                nd = current_dist + edge_weight

                if nd < dist.get(neighbor, float("inf")):
                    dist[neighbor] = nd
                    prev[neighbor] = node
                    heapq.heappush(heap, (nd, neighbor))

        if end != start and end not in prev:
            return None, None

        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        return path, dist

    def dijkstra(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        end: str,
        k: int = 1,
    ) -> List[List[str]]:
        A: List[Tuple[List[str], Dict[str, float]]] = []
        B: List[Tuple[float, int, List[str], Dict[str, float]]] = []
        counter = 0

        first_path, first_dist = self._dijkstra(adj_graph, start, end, set(), set())
        if first_path is None:
            return []
        A.append((first_path, first_dist))

        while len(A) < k:
            prev_path, prev_dist = A[-1]

            for i in range(len(prev_path) - 1):
                spur_node = prev_path[i]
                root_path = prev_path[: i + 1]
                blocked_edges = set()
                for path, _ in A:
                    if len(path) > i and path[: i + 1] == root_path:
                        u, v = path[i], path[i + 1]
                        blocked_edges.add((u, v))
                        blocked_edges.add((v, u))

                blocked_nodes = set(root_path[:-1])

                spur_path, spur_dist = self._dijkstra(
                    adj_graph, spur_node, end, blocked_edges, blocked_nodes
                )
                if spur_path is None:
                    continue

                total_path = root_path[:-1] + spur_path

                if any(total_path == p for p, _ in A):
                    continue
                if any(total_path == p for _, _, p, _ in B):
                    continue

                dist_map = {node: prev_dist[node] for node in root_path}
                base = prev_dist[spur_node]
                for node in spur_path[1:]:
                    dist_map[node] = base + spur_dist[node]

                counter += 1
                heapq.heappush(B, (dist_map[end], counter, total_path, dist_map))

            if not B:
                break

            _, _, best_path, best_dist = heapq.heappop(B)
            A.append((best_path, best_dist))

        for path, dist in A:
            self.paths.append(path)
            self.assign_path_capacity(dist, path)

        return [path for path, _ in A]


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
        print(self.dijkstra_mp.paths)
        self.get_path_with_cost()
        return object_paths

    def get_path_with_cost(self):
        paths = self.dijkstra_mp.paths
        for path in paths:
            for p in path:
                self.path_with_cost[p] = self.graph.all_zones[p].metadata.cost