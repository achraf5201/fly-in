import sys
from typing import List
from enum import Enum


class Zone(Enum):
    normal = 1
    blocked = 2
    restricted = 3
    priority = 4



class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub: dict[str, int, int, dict[str, str, int]] = {
            "name": "",
            "x": 0,
            "y": 0,
            "metadatea": {
                "zone": "normal",
                "color": None,
                "max_drones": 1
            }
        }
        self.end_hub: dict[str, int, int, dict[str, str, int]] = {
            "name": "",
            "x": 0,
            "y": 0,
            "metadatea": {
                "zone": "normal",
                "color": None,
                "max_drones": 1
            }
        }
        self.hub: dict[str, int, int, dict[str, str, int]] = {
            "name": "",
            "x": 0,
            "y": 0,
            "metadatea": {
                "zone": "normal",
                "color": None,
                "max_drones": 1
            }
        }
        self.connection: dict = {
            "src": self.hub["name"],
            "dst": self.hub["name"],
            "max_link_capacity": 1
        }
    
    def parse_line(self, line):
        d = {}
        arr = line.split(":")
        if arr[0] == "nb_drones":
            self.nb_drones = int(arr[1])
        elif arr[0] == "start_hub":
            data = arr[1].replace("[", "").replace("]", "").split()
            self.start_hub["name"] = data[0]
            self.start_hub["x"] = data[1]
            self.start_hub["y"] = data[2]

        elif arr[0] == "hub":
            data = arr[1].replace("[", "").replace("]", "").split()
            self.hub["name"] = data[0]
            self.hub["x"] = data[1]
            self.hub["y"] = data[2]
        elif arr[0] == "end_hub":
            data = arr[1].replace("[", "").replace("]", "").split()
            self.end_hub["name"] = data[0]
            self.end_hub["x"] = data[1]
            self.end_hub["y"] = data[2]
        elif arr[0] == "connection":
            pass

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

pa = Parser()
pa.read_from_file("01_linear_path.txt")
print(pa.nb_drones)
print(pa.start_hub)
print(pa.hub)
print(pa.end_hub)
print(pa.connection)
