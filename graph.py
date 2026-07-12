from parsing import Parser
from drone import ZoneType


class Graph:
    """Wraps parsed data into the structure Simulation expects."""
    def __init__(self, parser: Parser):
        self.nb_drones = parser.nb_drones
        self.connections = []
        
        self.start = list(parser.start_hub.values())[0] if parser.start_hub else None
        self.end = list(parser.end_hub.values())[0] if parser.end_hub else None
        
        self.all_zones = {}
        print(parser.start_hub.values())
        all_parsed_hubs = list(parser.start_hub.values()) + list(parser.end_hub.values()) + list(parser.hub.values())
        for hub in all_parsed_hubs:
            hub.drones = []
            hub.zone_type = ZoneType(hub.metadata.zone.lower())
            hub.max_drones = hub.metadata.max_drones
            self.all_zones[hub.name] = hub
            
        for c in parser.connection:
            c.name = f"{c.src}-{c.dst}"
            c.drones = []
            c.zone1 = self.all_zones.get(c.src)
            c.zone2 = self.all_zones.get(c.dst)
            self.connections.append(c)