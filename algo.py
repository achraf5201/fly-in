from graph import Graph
import heapq


def dijkstra(graph, src):
    dist = {}
    print(dist)
    pq = []
    dist[src] = 0
    heapq.heappush(pq, (0, src))

    while pq:
        cost, node = heapq.heappop(pq)

        if dist.get(node, float("inf")) < cost:
            continue

        if node not in graph:
            continue

        print(graph[node])
        for next_node, next_cost in graph[node]:
            if next_node is None or next_cost is None:
                continue

            current_shortest = dist.get(next_node, float("inf"))
            if cost + next_cost < current_shortest:
                dist[next_node] = cost + next_cost
                heapq.heappush(pq, (dist[next_node], next_node))
    for node in graph:
        if node not in dist:
            dist[node] = float("inf")
    return dist


if __name__ == "__main__":
    g = Graph()
    g.structured_data()
    print(g.graph)
    result = dijkstra(g.graph, "start")
    print("==", result)
