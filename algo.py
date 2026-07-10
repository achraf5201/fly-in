from graph import Graph
from typing import List, Tuple
import heapq


class Dijkstra_MP:
    def dijkstra(self, graph, start, target, k) -> List[Tuple]:
        graph = dict(graph)

        paths: List[Tuple] = []
        heap_queue: List = []
        heapq.heappush(heap_queue, (0, start, [start]))
        while heap_queue and k > len(paths):
            cost, zone_name, path = heapq.heappop(heap_queue)
            if zone_name == target:
                paths.append(path)
                continue
            if path.count(zone_name) >= 2:
                continue
            for next_zone, c in graph.get(zone_name, []):
                heapq.heappush(heap_queue, (cost + c, next_zone, path + [next_zone]))

        return paths


if __name__ == "__main__":
    g = Graph()
    g.structured_data()

    # A = Dijkstra_MA()
    # print(g.all_hubs)
    # print("\n\n")
    # t = A.dijkstra(g.graph, "start", "goal", 4)
    # for e in t:
    #     print(e)
