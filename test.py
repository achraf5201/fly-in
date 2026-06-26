import heapq


class GraphPathfinder:
    # ... (your other methods like your original dijkstra can stay here) ...

    def get_k_shortest_paths(self, graph, start, target, k=4):
        """
        Finds the top 'k' shortest paths from start to target.
        Returns a list of tuples: (total_cost, [path_sequence])
        """
        # The priority queue stores: (total_cost, current_node, path_taken)
        # We start with a cost of 0, at the 'start' node, having only visited 'start'
        pq = [(0, start, [start])]

        # We need to count how many times we've processed each node.
        # Once we process the target node 'k' times, we are done!
        visit_count = {}

        # This will hold our final answer
        completed_paths = []

        while pq and len(completed_paths) < k:
            # Pop the currently known shortest path from the queue
            cost, current_node, path = heapq.heappop(pq)

            # Count that we are visiting this node
            visit_count[current_node] = visit_count.get(current_node, 0) + 1

            # If we've already found 'k' paths through this node, exploring it
            # further won't give us a top-4 path, so we skip it to save time.
            if visit_count[current_node] > k:
                continue

            # SUCCESS! We reached the target.
            if current_node == target:
                completed_paths.append((cost, path))
                # We do NOT break here, because we want to keep searching
                # for the 2nd, 3rd, and 4th best paths to the target.
                continue

            # Explore all connections from the current node
            for next_node, next_cost in graph.get(current_node, []):
                if next_node is None or next_cost is None:
                    continue

                # CYCLE PREVENTION:
                # To stop the algorithm from looping endlessly (e.g., A -> B -> A -> B)
                # we only visit the next node if it isn't already in our current path.
                if next_node not in path:
                    new_cost = cost + next_cost

                    # Create a new path history list for this branch
                    new_path = list(path)
                    new_path.append(next_node)

                    # Push this new route back into the queue to be evaluated
                    heapq.heappush(pq, (new_cost, next_node, new_path))

        return completed_paths


# --- EXAMPLE USAGE ---
graph = {
    "A": [("B", 2), ("C", 5), ("E", 1)],
    "B": [("C", 1), ("D", 4), ("E", 2)],
    "C": [("D", 1), ("E", 1)],
    "D": [("E", 1)],
    "E": [],
}
finder = GraphPathfinder()
top_4_paths = finder.get_k_shortest_paths(graph, "A", "E", k=4)
for cost, route in top_4_paths:
    print(f"Cost: {cost}, Route: {route}")
