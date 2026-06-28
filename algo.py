from graph import Graph
import heapq


class Dijkstra:
    def __init__(self, graph):
        self.dist = {node: float("inf") for node in graph}

    def dijkstra(self, graph, src):
        pq = []
        self.dist[src] = 0
        heapq.heappush(pq, (0, src))
        while pq:
            cost, node = heapq.heappop(pq)
            if self.dist[node] < cost:
                continue

            for next_node, next_cost in graph[node]:
                if next_node is None or next_cost is None:
                    continue
                if self.dist[node] + next_cost < self.dist[next_node]:
                    self.dist[next_node] = self.dist[node] + next_cost
                    heapq.heappush(pq, (self.dist[next_node], next_node))

        return self.dist

    def calculat_paths(self, graph, start, target):
        if target not in self.dist or self.dist[target] == float("inf"):
            return []

        path = [target]
        current = target

        while current != start:
            step_found = False
            for prev_zone in self.dist:
                for zone_name, cost in graph.get(prev_zone, []):
                    if zone_name == current and zone_name is not None:
                        if self.dist[prev_zone] + cost == self.dist[current]:
                            path.append(prev_zone)
                            step_found = True
                            current = prev_zone
                            break
                if step_found:
                    break
            if not step_found:
                break
        path.reverse()
        return path


class Dijkstra_MA:
    def dijkstra(self, graph, start, target, k):
        paths = []
        heap_queue = []
        heapq.heappush(heap_queue, (0, start, []))
        while heap_queue and k < len(paths):
            cost, zone_name, path = heapq.heappop(heap_queue)
            if zone_name == target:
                paths.append(path)
                continue
            for next_zone, c in graph[next_zone]:
                
            


if __name__ == "__main__":
    g = Graph()
    g.structured_data()
    a = Dijkstra(g.graph)
    result = a.dijkstra(g.graph, "start")
    print("==", result)
    print(g.graph)
    print(a.calculat_paths(g.graph, "start", "goal"))

    A = Dijkstra_MA()
    print(g.all_hubs)
    print(A.dijkstra(g.graph, "start", "goal", 4))
