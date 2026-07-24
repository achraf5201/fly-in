"""Path-finding: Yen's k-shortest-paths algorithm over the hub graph."""

from __future__ import annotations

import heapq
import sys
from collections import defaultdict, deque
from typing import Dict, List, Optional, Set, Tuple

from graph import Graph
from parsing import Hub


class YensKShortestPaths:
    """Finds up to k distinct simple (loopless) paths using Yen's algorithm.

    Instead of permanently deleting every edge of each path already found
    (which turns this into "edge-disjoint paths" and fails whenever two
    routes are forced to share a bottleneck edge, e.g. a single connection
    into the destination), Yen's algorithm only blocks edges/nodes
    *relative to the specific point where a new path needs to branch off*
    an existing one. This lets multiple distinct paths legitimately share
    a required segment (like a shared tail into the end zone) while still
    being different routes overall.
    """

    def __init__(self) -> None:
        """Initialize empty result containers."""
        self.paths: List[List[str]] = []
        self.path_node_distances: List[Dict[str, float]] = []
        self.cost_path: List[float] = []

    def path_to_dist(self, dist: Dict[str, float], path: List[str]) -> None:
        """Save the per-node distances along a discovered path.

        Args:
            dist: Shortest distance from the start node to every node
                reached while computing ``path``.
            path: The sequence of node names making up the path.
        """
        self.path_node_distances.append({node: dist[node] for node in path})

    def get_cost_path(self, graph: Graph) -> None:
        """Record the total cost of every discovered path to the end hub.

        Args:
            graph: The graph the paths were computed over.
        """
        assert graph.end is not None, "graph has no end hub"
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
        """Plain single-source Dijkstra with no side effects.

        Can be called many times per Yen's-algorithm iteration (most
        of which get thrown away).

        Args:
            adj_graph: Adjacency list mapping a node name to a list of
                ``(neighbor, edge_weight)`` pairs.
            start: Name of the node to search from.
            end: Name of the node to search for.
            blocked_edges: Directed edges that may not be used, to
                keep candidate paths distinct from previously found
                ones.
            blocked_nodes: Nodes that may not be visited, to keep
                candidate paths loopless.

        Returns:
            A tuple of ``(path, distances)`` where ``path`` is the
            list of node names from ``start`` to ``end`` and
            ``distances`` maps every visited node to its shortest
            distance from ``start``. Returns ``(None, None)`` if
            ``end`` is unreachable.
        """
        dist: Dict[str, float] = {start: 0.0}
        prev: Dict[str, str] = {}
        heap: List[Tuple[float, str]] = [(0.0, start)]
        visited: Set[str] = set()

        while heap:
            current_dist, node = heapq.heappop(heap)
            if node in visited:
                continue
            visited.add(node)

            if node == end:
                break

            for neig, edge_weight in adj_graph.get(node, []):
                if neig in blocked_nodes or (node, neig) in blocked_edges:
                    continue

                new_dist = current_dist + edge_weight
                if new_dist < dist.get(neig, float("inf")):
                    dist[neig] = new_dist
                    prev[neig] = node
                    heapq.heappush(heap, (new_dist, neig))

        if end != start and end not in prev:
            return None, None
        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        return path, dist

    def blocked_edges_for_root(
        self,
        found: List[Tuple[List[str], Dict[str, float]]],
        root_path: List[str],
        i: int,
    ) -> Set[Tuple[str, str]]:
        """Find edges already used to leave `root_path` by paths found so far.

        This keeps a new spur from just rediscovering an existing path.

        Args:
            found: Paths already found, each with its distance map.
            root_path: The shared prefix a new spur will branch off of.
            i: Index of the spur node within ``root_path``.

        Returns:
            The set of directed edges (in both directions) leading
            out of ``root_path[i]`` that must not be reused.
        """
        blocked_edges: Set[Tuple[str, str]] = set()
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
        """Compute up to k distinct shortest paths from start to end.

        Args:
            adj_graph: Adjacency list mapping a node name to a list of
                ``(neighbor, edge_weight)`` pairs.
            start: Name of the start node.
            end: Name of the end node.
            k: Maximum number of distinct paths to find.

        Returns:
            Up to ``k`` distinct paths, each a list of node names from
            ``start`` to ``end``, ordered from cheapest to costliest.
            Empty if ``end`` is unreachable from ``start``.
        """
        found: List[Tuple[List[str], Dict[str, float]]] = []
        candidates: List[Tuple[float, List[str], Dict[str, float]]] = []

        first_path, first_dist = self.dijkstra(
            adj_graph, start, end, set(), set())
        if first_path is None or first_dist is None:
            return []
        found.append((first_path, first_dist))

        while len(found) < k:
            prev_path, prev_dist = found[-1]

            for i in range(len(prev_path) - 1):
                spur_node = prev_path[i]
                root_path = prev_path[: i + 1]
                blocked_edges = self.blocked_edges_for_root(
                    found, root_path, i)
                blocked_nodes = set(root_path[:-1])

                spur_path, spur_dist = self.dijkstra(
                    adj_graph, spur_node, end, blocked_edges, blocked_nodes
                )
                if spur_path is None or spur_dist is None:
                    continue

                total_path = root_path[:-1] + spur_path
                if any(total_path == p for p, _ in found):
                    continue
                if any(total_path == p for _, p, _ in candidates):
                    continue

                dist_map = {node: prev_dist[node] for node in root_path}
                base_dist = prev_dist[spur_node]
                for node in spur_path[1:]:
                    dist_map[node] = base_dist + spur_dist[node]

                heapq.heappush(
                    candidates, (dist_map[end], total_path, dist_map)
                )

            if not candidates:
                break

            _, best_path, best_dist = heapq.heappop(candidates)
            found.append((best_path, best_dist))

        for path, dist in found:
            self.paths.append(path)
            self.path_to_dist(dist, path)

        return [path for path, _ in found]


class Pathfinder:
    """Finds and costs the drone routes for a :class:`~graph.Graph`."""

    def __init__(self, graph_adapter: Graph) -> None:
        """Initialize the pathfinder for a given graph.

        Args:
            graph_adapter: The graph to compute routes over.
        """
        self.graph: Graph = graph_adapter
        self.path_finder: YensKShortestPaths = YensKShortestPaths()
        self.path_with_cost: Dict[str, float] = {}

    def is_disconnected(
        self,
        adj_graph: Dict[str, List[Tuple[str, float]]],
        start: str,
        all_zones: Dict[str, Hub]
    ) -> bool:
        """Check whether every node in ``adj_graph`` is reachable from start.

        Args:
            adj_graph: Adjacency list mapping a node name to a list of
                ``(neighbor, edge_weight)`` pairs.
            start: Name of the node to search from.

        Returns:
            ``True`` if every node is reachable from ``start``,
            ``False`` if the graph is disconnected.
        """
        visited: Set[str] = set()
        q: deque[str] = deque([start])
        while q:
            node = q.popleft()
            if node in visited:
                continue
            visited.add(node)

            for neighbor, _ in adj_graph.get(node, []):
                q.append(neighbor)
        return len(visited) == len(all_zones)

    def pathfinding(self, k: int = 4) -> List[List[Hub]]:
        """Compute the k shortest hub-to-hub routes for the graph.

        Args:
            k: Maximum number of distinct routes to find.

        Returns:
            Up to ``k`` distinct routes, each a list of
            :class:`~parsing.Hub` objects from the start hub to the
            end hub.
        """
        assert self.graph.start is not None, "graph has no start hub"
        assert self.graph.end is not None, "graph has no end hub"

        adj_graph = self._build_adjacency()

        self.path_finder.find_k_shortest_paths(
            adj_graph, self.graph.start.name, self.graph.end.name, k=k
        )

        object_paths = [
            [self.graph.all_zones[name] for name in path_names]
            for path_names in self.path_finder.path_node_distances
        ]
        flag = self.is_disconnected(
            adj_graph, self.graph.start.name, self.graph.all_zones)
        try:
            if not flag:
                raise ValueError("Error: disconnected graph")
            if len(object_paths) < 1:
                raise ValueError("no path in this graph")
        except ValueError as e:
            print(e)
            sys.exit(1)
        self._compute_path_costs()
        self.path_finder.get_cost_path(self.graph)
        return object_paths

    def _build_adjacency(self) -> Dict[str, List[Tuple[str, float]]]:
        """Build an adjacency list of the graph, weighted by hub cost.

        Returns:
            A mapping from each hub name to a list of
            ``(neighbor_name, neighbor_cost)`` pairs, for both
            directions of every connection.
        """
        adj_graph: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        for c in self.graph.connections:
            assert c.zone1 is not None and c.zone2 is not None
            zone1_cost = self.graph.all_zones[c.zone1.name].metadata.cost
            zone2_cost = self.graph.all_zones[c.zone2.name].metadata.cost
            adj_graph[c.zone1.name].append((c.zone2.name, zone2_cost))
            adj_graph[c.zone2.name].append((c.zone1.name, zone1_cost))
        return adj_graph

    def _compute_path_costs(self) -> None:
        """Record the traversal cost of every hub on every found path."""
        for path in self.path_finder.paths:
            for zone_name in path:
                self.path_with_cost[zone_name] = self.graph.all_zones[
                    zone_name
                ].metadata.cost
