from enum import Enum
from typing import List, Dict


class Zone(Enum):
    normal = 1
    blocked = 2
    restricted = 3
    priority = 4


class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub: List[Dict] = []
        self.end_hub: List[Dict] = []
        self.hub: List[Dict] = []
        self.connection: List[Dict] = []

    def parse_line(self, line):
        arr = line.split(":")
        if arr[0] == "nb_drones":
            self.nb_drones = int(arr[1])
        elif arr[0] == "start_hub":
            d = {}
            data = arr[1].replace("[", "").replace("]", "").split()
            d["name"] = data[0]
            d["x"] = data[1]
            d["y"] = data[2]
            self.start_hub.append(d)

        elif arr[0] == "hub":
            d = {}
            data = arr[1].replace("[", "").replace("]", "").split()
            d["name"] = data[0]
            d["x"] = data[1]
            d["y"] = data[2]
            self.hub.append(d)
        elif arr[0] == "end_hub":
            d = {}
            data = arr[1].replace("[", "").replace("]", "").split()
            d["name"] = data[0]
            d["x"] = data[1]
            d["y"] = data[2]
            self.end_hub.append(d)
        elif arr[0] == "connection":
            d = {}
            data = arr[1].split()
            conct = data[0].split("-")
            d["src"] = conct[0]
            d["dst"] = conct[1]
            try:
                d["max_link_capacity"] = "".join(
                    [char for char in data[1] if char.isdigit()]
                )
            except IndexError:
                pass
            self.connection.append(d)

    def set_default(self):
        if not self.nb_drones:
            self.nb_drones: int = 0
        if not self.start_hub:
            self.start_hub = [
                {
                    "name": "",
                    "x": 0,
                    "y": 0,
                    "metadatea": {
                        "zone": "normal",
                        "color": None,
                        "max_drones": 1,
                    },
                }
            ]
        if not self.end_hub:
            self.end_hub = [
                {
                    "name": "",
                    "x": 0,
                    "y": 0,
                    "metadatea": {
                        "zone": "normal",
                        "color": None,
                        "max_drones": 1,
                    },
                }
            ]
        if not self.hub:
            self.hub = [
                {
                    "name": "",
                    "x": 0,
                    "y": 0,
                    "metadatea": {
                        "zone": "normal",
                        "color": None,
                        "max_drones": 1,
                    },
                }
            ]
        if not self.connection:
            self.connection = [
                {
                    "src": self.hub[0]["name"],
                    "dst": self.hub[0]["name"],
                    "max_link_capacity": 1,
                }
            ]

    def read_from_file(self, filename):
        with open(filename, "r") as f:
            for line in f:
                if "#" in line or line.strip() == "":
                    continue
                elif line.startswith("nb_drones"):
                    pass
                elif line.startswith("start_hub"):
                    pass
                elif line.startswith("hub"):
                    pass
                elif line.startswith("end_hub"):
                    pass
                elif line.startswith("connection"):
                    pass
                self.parse_line(line.strip())
        self.set_default()


pa = Parser()
pa.read_from_file("01_linear_path.txt")
print(pa.nb_drones)
print(pa.start_hub)
print(pa.hub)
print(pa.end_hub)
print(pa.connection)
