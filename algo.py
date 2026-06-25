from graph import Graph
import heapq


def dijkstra(graph, src):
    dist = {node: float("inf") for node in graph}
    print(dist)
    pq = []
    dist[src] = 0
    heapq.heappush(pq, (0, src))

    while pq:
        cost, node = heapq.heappop(pq)

        if dist[node] < cost:
            continue

        print(graph[node])
        for next_node, next_cost in graph[node]:
            if next_node is None or next_cost is None:
                continue

            if dist[node] + next_cost < dist[next_node]:
                dist[next_node] = dist[node] + next_cost
                heapq.heappush(pq, (dist[next_node], next_node))

    return dist


if __name__ == "__main__":
    g = Graph()
    g.structured_data()
    print(g.graph)
    result = dijkstra(g.graph, "start")
    print("==", result)
