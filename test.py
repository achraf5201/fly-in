from collections import deque, defaultdict
from typing import List
import sys


class Solution:
    def minScore(self, n: int, roads: List[List[int]]) -> int:
        d = defaultdict(list)
        for u, v, cost in roads:
            d[u].append((v, cost))
            d[v].append((u, cost))
        min = sys.maxsize
        queue = deque([1])
        visited = set()
        print(queue)
        while queue:
            popped = queue.popleft()
            if popped in visited:
                continue
            visited.add(popped)
            for index, cost in d[popped]:
                if min > cost:
                    min = cost
                queue.append(index)
        return min


s = Solution()

print(s.minScore(4, [[1, 2, 9], [2, 3, 6], [2, 4, 5], [1, 4, 7]]))
