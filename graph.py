from parsing import Parser
from drone import ZoneType


class Graph:
    """Wraps parsed data into the structure Simulation expects."""

    def get_cost(self, all_parsed_hubs):
        for hub in all_parsed_hubs.values():
            if hub.metadata.zone == "normal":
                continue
            elif hub.metadata.zone == "priority":
                hub.metadata.cost = 0.9
            elif hub.metadata.zone == "restricted":
                hub.metadata.cost = 2
            else:
                hub.metadata.cost = float("inf")

    def __init__(self, parser: Parser):
        self.nb_drones = parser.nb_drones
        self.connections = []
        self.all_zones = {}

        self.start = (
            list(parser.start_hub.values())[0] if parser.start_hub else None
        )
        self.end = list(parser.end_hub.values())[0] if parser.end_hub else None
        all_parsed_hubs = (
            list(parser.start_hub.values())
            + list(parser.hub.values())
            + list(parser.end_hub.values())
        )
        for hub in all_parsed_hubs:
            hub.drones = []
            hub.zone_type = ZoneType(hub.metadata.zone.lower())
            hub.max_drones = hub.metadata.max_drones
            self.all_zones[hub.name] = hub
        self.get_cost(self.all_zones)
        for c in parser.connection:
            c.name = f"{c.src}-{c.dst}"
            c.drones = []
            c.zone1 = self.all_zones.get(c.src)
            c.zone2 = self.all_zones.get(c.dst)
            c.bottleneck_capacity = min(c.zone2.max_drones, c.max_link_capacity) // self.all_zones[c.zone2.name].metadata.cost
            self.connections.append(c)
