from collections import deque,defaultdict
from typing import List


class Solution:
    def validPath(
        self, n: int, edges: List[List[int]], source: int, destination: int
    ) -> bool:
        graph = {}
        for u, v in edges:
            graph[u].append(v)
            graph[v].append(u)
        visited = {source}
        queue = deque([source])
        while queue:
            current = queue.popleft()
            if current == destination:
                return True
            for neighbor in graph[current]:
                if neighbor is destination:
                    return True
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return False


s = Solution()

print(
    s.validPath(
        11,
        [[4,3],[1,4],[4,8],[1,7],[6,4],[4,2],[7,4],[4,0],[0,9],[4,5],[5,3]],
        5,
        9,
    )
)


# [[4,3],[1,4],[4,8],[1,7],[6,4],[4,2],[7,4],[4,0],[0,9],[4,5],[5,3]]
