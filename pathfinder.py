import heapq
import sys
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set, Tuple


class YensKShortestPaths:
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
        self.paths: List[List[str]] = []
        self.path_node_distances: List[Dict[str, float]] = []
        self.cost_path = []

    def record_path(self, dist: Dict[str, float], path: List[str]) -> None:
        self.path_node_distances.append({node: dist[node] for node in path})
    
    def get_cost_path(self, graph) -> None:
        for dist in self.path_node_distances:
            self.cost_path.append(dist[graph.end.name])

    def dijkstra(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        end: str,
        blocked_edges: Set[Tuple[str, str]],
        blocked_nodes: Set[str],
    ) -> Tuple[Optional[List[str]], Optional[Dict[str, float]]]:
        """Plain single-source Dijkstra with no side effects, so it can be
        called many times per Yen's-algorithm iteration (most of which get
        thrown away). Accepts blocked_nodes/blocked_edges to keep candidate
        paths loopless and distinct from previously found ones."""
        # if start in blocked_nodes or end in blocked_nodes:
        #     return None, None

        dist = {start: 0}
        prev = {}
        heap = [(0, start)]
        visited = set()

        while heap:
            current_dist, node = heapq.heappop(heap)
            if node in visited:
                continue
            visited.add(node)

            if node == end:
                break

            for neighbor, edge_weight in adj_graph.get(node, []):
                if neighbor in blocked_nodes or (node, neighbor) in blocked_edges:
                    continue

                new_dist = current_dist + edge_weight
                if new_dist < dist.get(neighbor, float("inf")):
                    dist[neighbor] = new_dist
                    prev[neighbor] = node
                    heapq.heappush(heap, (new_dist, neighbor))
        
        if end != start and end not in prev:
            return None, None
        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        return path, dist

    def blocked_edges_for_root(
        self, found: List[Tuple[List[str], Dict[str, float]]], root_path: List[str], i: int
    ) -> Set[Tuple[str, str]]:
        """Edges already used to leave `root_path` by any path found so far,
        so a new spur doesn't just rediscover an existing path."""
        blocked_edges = set()
        for path, _ in found:
            if len(path) > i and path[: i + 1] == root_path:
                u, v = path[i], path[i + 1]
                blocked_edges.add((u, v))
                blocked_edges.add((v, u))
        return blocked_edges

    def find_k_shortest_paths(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        end: str,
        k: int = 1,
    ) -> List[List[str]]:
        found: List[Tuple[List[str], Dict[str, float]]] = []
        candidates: List[Tuple[float, int, List[str], Dict[str, float]]] = []
        counter = 0

        first_path, first_dist = self.dijkstra(adj_graph, start, end, set(), set())
        if first_path is None:
            return []
        found.append((first_path, first_dist))

        while len(found) < k:
            prev_path, prev_dist = found[-1]

            for i in range(len(prev_path) - 1):
                spur_node = prev_path[i]
                root_path = prev_path[: i + 1]
                blocked_edges = self.blocked_edges_for_root(found, root_path, i)
                blocked_nodes = set(root_path[:-1])
                # print(blocked_nodes, blocked_edges)

                spur_path, spur_dist = self.dijkstra(
                    adj_graph, spur_node, end, blocked_edges, blocked_nodes
                )
                if spur_path is None:
                    continue

                total_path = root_path[:-1] + spur_path
                if any(total_path == p for p, _ in found):
                    continue
                if any(total_path == p for _, _, p, _ in candidates):
                    continue

                dist_map = {node: prev_dist[node] for node in root_path}
                base_dist = prev_dist[spur_node]
                for node in spur_path[1:]:
                    dist_map[node] = base_dist + spur_dist[node]

                counter += 1
                heapq.heappush(candidates, (dist_map[end], counter, total_path, dist_map))

            if not candidates:
                break

            _, _, best_path, best_dist = heapq.heappop(candidates)
            found.append((best_path, best_dist))

        for path, dist in found:
            self.paths.append(path)
            self.record_path(dist, path)

        return [path for path, _ in found]


class Pathfinder:
    def __init__(self, graph_adapter):
        self.graph = graph_adapter
        self.path_finder = YensKShortestPaths()
        self.path_with_cost: Dict[str, Any] = {}

    def is_disconnected(self, adj_graph, start):
        visited = set()
        q = deque([start])
        while q:
            node = q.popleft()
            if node in visited:
                continue
            visited.add(node)

            for neighbor, _ in adj_graph.get(node, []):
                q.append(neighbor)
        return len(visited) == len(adj_graph)

    def pathfinding(self, k: int = 4) -> Dict[int, List[List[Any]]]:
        adj_graph = self._build_adjacency()

        self.path_finder.find_k_shortest_paths(
            adj_graph, self.graph.start.name, self.graph.end.name, k=k
        )

        object_paths = [
            [self.graph.all_zones[name] for name in path_names]
            for path_names in self.path_finder.path_node_distances
        ]
        try:
            if not self.is_disconnected(adj_graph, self.graph.start.name):
                raise ValueError("Error: disconnected graph")
            if len(object_paths) < 1:
                raise ValueError("no path in this graph")
        except ValueError as e:
            print(e)
            sys.exit()
        self._compute_path_costs()
        self.path_finder.get_cost_path(self.graph)
        return object_paths

    def _build_adjacency(self) -> Dict[str, List[Tuple[str, float]]]:
        adj_graph: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        for c in self.graph.connections:
            adj_graph[c.zone1.name].append((c.zone2.name, self.graph.all_zones[c.zone2.name].metadata.cost))
            adj_graph[c.zone2.name].append((c.zone1.name, self.graph.all_zones[c.zone1.name].metadata.cost))
        return adj_graph

    def _compute_path_costs(self) -> None:
        for path in self.path_finder.paths:
            for zone_name in path:
                self.path_with_cost[zone_name] = self.graph.all_zones[zone_name].metadata.cost
