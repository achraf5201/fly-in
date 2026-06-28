def min_cost(self) -> None:
        """Compute the minimum bottleneck capacity for each discovered path."""
        self.min_path_cost: list[Any] = []
        for path in self.paths:
            min_cost = float("inf")
            zone1 = path[0]
            for zone in path[1:]:
                min_cost = min(
                    min_cost,
                    self.zones[zone1].max_drones,
                    self.connection_dict[(zone1, zone)].max_link_capacity
                    )
                zone1 = zone
            self.min_path_cost.append(min_cost)

    def assign_cost(self, path: list[str]) -> Union[float, int]:
        """Return the cumulative traversal cost of a path.

        Args:
            path: The ordered list of zone names.

        Returns:
            The total path cost.
        """
        cost = 0
        for zone in path:
            cost += self.zones[zone].cost
        return cost