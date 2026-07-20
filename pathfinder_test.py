import heapq
from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple


class YensKShortestPaths:
    def __init__(self):
        self.paths: List[List[str]] = []
        self.path_node_distances: List[Dict[str, float]] = []
        self.cost_path = []

    def record_path(self, dist: Dict[str, float], path: List[str]) -> None:
        self.path_node_distances.append({node: dist[node] for node in path})

    def get_cost_path(self, graph) -> None:
        for dist in self.path_node_distances:
            self.cost_path.append(dist[graph.end.name])

    def dijkstra(self, adj_graph, start, end, blocked_edges, blocked_nodes):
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

            for neighbor, cost_to in adj_graph.get(node, []):
                if (
                    neighbor in blocked_nodes
                    or (node, neighbor) in blocked_edges
                ):
                    continue

                new_dist = current_dist + cost_to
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

    def blocked_edges_for_root(self, found, root_path, i):
        blocked_edges = set()
        for path, _ in found:
            if len(path) > i and path[: i + 1] == root_path:
                u, v = path[i], path[i + 1]
                blocked_edges.add((u, v))
                blocked_edges.add((v, u))
        return blocked_edges

    def find_k_shortest_paths(self, adj_graph, start, end, k):
        found = []
        candidates = []
        counter = 0

        fist_path, fist_dist = self.dijkstra(
            adj_graph, start, end, set(), set()
        )
        if fist_path is None:
            return []
        found.append((fist_path, fist_dist))

        while len(found) < k:
            prev_path, prev_dist = found[-1]

            for i in range(len(prev_path) - 1):
                spur_node = prev_path[i]
                root_path = prev_path[: i + 1]
                blocked_edges = self.blocked_edges_for_root(
                    found, root_path, i
                )
                blocked_nodes = set(root_path[:-1])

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
                heapq.heappush(
                    candidates, (dist_map[end], counter, total_path, dist_map)
                )

            if not candidates:
                break

            _, _, best_path, best_dest = heapq.heappop(candidates)
            found.append((best_path, best_dest))
        for path, dist in found:
            self.paths.append(path)
            self.record_path(dist, path)

        return [path for path, _ in found]


class Pathfinder:
    def __init__(self, graph_adapter):
        self.graph = graph_adapter
        self.path_finder = YensKShortestPaths()

    def pathfinding(self, k: int = 4) -> Dict[int, List[List[Any]]]:
        adj_graph = self._build_adjacency()

        self.path_finder.find_k_shortest_paths(
            adj_graph, self.graph.start.name, self.graph.end.name, k=k
        )

        object_paths = [
            [self.graph.all_zones[name] for name in path_names]
            for path_names in self.path_finder.path_node_distances
        ]
        self.path_finder.get_cost_path(self.graph)
        return object_paths

    def _build_adjacency(self) -> Dict[str, List[Tuple[str, float]]]:
        adj_graph: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        for c in self.graph.connections:
            adj_graph[c.zone1.name].append((c.zone2.name, self.graph.all_zones[c.zone2.name].metadata.cost))
            adj_graph[c.zone2.name].append((c.zone1.name, self.graph.all_zones[c.zone1.name].metadata.cost))
        return adj_graph
