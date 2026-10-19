from __future__ import annotations

from typing import Dict, List, Optional

from parsing import Connection, Hub, Parser


class Graph:
    def get_cost(self, all_parsed_hubs: Dict[str, Hub]) -> None:
        for hub in all_parsed_hubs.values():
            if hub.metadata.zone == "normal":
                continue
            elif hub.metadata.zone == "priority":
                hub.metadata.cost = 0.9
            elif hub.metadata.zone == "restricted":
                hub.metadata.cost = 2
            else:
                hub.metadata.cost = float("inf")

    def __init__(self, parser: Parser) -> None:
        self.nb_drones: int = parser.nb_drones
        self.connections: List[Connection] = []
        self.all_zones: Dict[str, Hub] = {}

        self.start: Optional[Hub] = (
            list(parser.start_hub.values())[0] if parser.start_hub else None
        )
        self.end: Optional[Hub] = (
            list(parser.end_hub.values())[0] if parser.end_hub else None
        )
        all_parsed_hubs = (
            list(parser.start_hub.values())
            + list(parser.hub.values())
            + list(parser.end_hub.values())
        )
        for hub in all_parsed_hubs:
            hub.drones = []
            hub.max_drones = hub.metadata.max_drones
            self.all_zones[hub.name] = hub
        self.get_cost(self.all_zones)
        for c in parser.connection:
            c.name = f"{c.src}-{c.dst}"
            c.drones = []
            zone1 = self.all_zones.get(c.src)
            zone2 = self.all_zones.get(c.dst)
            if zone1 is None or zone2 is None:
                raise ValueError(
                    f"connection references unknown zone: {c.src}-{c.dst}")
            c.zone1 = zone1
            c.zone2 = zone2
            self.connections.append(c)
