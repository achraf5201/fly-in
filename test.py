from collections import deque, defaultdict
from typing import List


class Solution:
    def countCompleteComponents(self, n: int, edges: List[List[int]]) -> int:
        d = defaultdict(list)

        for i in range(n):
            d[i] = []
        for u, v in edges:
            d[u].append(v)
            d[v].append(u)

        visited = set()
        result = 0

        for first in d:
            if first in visited:
                continue

            queue = deque([first])
            visited.add(first)

            node_count = 0
            edge_count = 0

            while queue:
                node = queue.popleft()
                node_count += 1
                edge_count += len(d[node])

                for neighbor in d[node]:
                    if neighbor not in visited:
                        queue.append(neighbor)
                        visited.add(neighbor)
            if edge_count == node_count * (node_count - 1):
                result += 1

        return result


s = Solution()

print(s.countCompleteComponents(4, [[0, 1], [0, 2], [1, 2], [3, 4]]))
