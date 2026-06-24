import heapq
import sys


def dijkstra(edges, src):
    V = len(edges)
    dist = [sys.maxsize] * V
    pq = []

    dist[0] = 0
    heapq.heappush(pq, (0, src))
    while pq:

        d, index = heapq.heappop(pq)

        if dist[index] < d:
            continue

        for new_index, distance in edges[index]:
            if dist[index] + distance < dist[new_index]:
                dist[new_index] = dist[index] + distance
                heapq.heappush(pq, (dist[new_index], new_index))
    return dist


if __name__ == "__main__":
    src = 0

    adj = [
        [(1, 4), (2, 8)],
        [(0, 4), (4, 6), (2, 3)],
        [(0, 8), (3, 2), (1, 3)],
        [(2, 2), (4, 10)],
        [(1, 6), (3, 10)],
    ]

    result = dijkstra(adj, src)
    print("==", *result)