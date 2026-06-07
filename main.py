from pydantic import BaseModel
from enum import Enum
from typing import List, Dict, Any


class Zone(Enum):
    normal = 1
    blocked = 2
    restricted = 3
    priority = 4


class valid_pars(BaseModel):
    """ansow validation dyal data li 3ndi"""

    pass


class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub: Dict[str, Any] = {}
        self.end_hub: List[Dict[str, Any]] = []
        self.hub: List[Dict[str, Any]] = []
        self.connection: List[Dict[str, Any]] = []

    def _parse_hub_data(self, data_str: str) -> Dict[str, Any]:
        data = data_str.replace("[", "").replace("]", "").split()
        d = {
            "name": data[0],
            "x": float(data[1]) if "." in data[1] else int(data[1]),
            "y": float(data[2]) if "." in data[2] else int(data[2]),
            "metadata": {
                "color": None,
                "zone": Zone.normal.name,
                "max_drones": 1,
            },
        }

        for c in data[3:]:
            if "=" in c:
                key, value = c.split("=", 1)
                key_lower = key.lower()

                if "color" in key_lower:
                    d["metadata"]["color"] = value
                elif "zone" in key_lower:
                    d["metadata"]["zone"] = value
                elif "max_drones" in key_lower:
                    d["metadata"]["max_drones"] = int(value)

        return d

    def parse_line(self, line: str):
        if ":" not in line:
            return

        arr = line.split(":", 1)
        key = arr[0].strip()
        value = arr[1].strip()

        if key == "nb_drones":
            self.nb_drones = int(value)
        elif key == "start_hub":
            self.start_hub = self._parse_hub_data(value)
        elif key == "hub":
            self.hub.append(self._parse_hub_data(value))
        elif key == "end_hub":
            self.end_hub.append(self._parse_hub_data(value))
        elif key == "connection":
            d = {}
            data = value.split()

            if data and "-" in data[0]:
                conct = data[0].split("-")
                d["src"] = conct[0]
                d["dst"] = conct[1]

                d["max_link_capacity"] = 1
                if len(data) > 1:
                    capacity_str = "".join(
                        [char for char in data[1] if char.isdigit()]
                    )
                    if capacity_str:
                        d["max_link_capacity"] = int(capacity_str)

                self.connection.append(d)

    def set_default(self):
        if not self.nb_drones:
            self.nb_drones = 0

        if not self.start_hub:
            self.start_hub = {
                "name": "",
                "x": 0,
                "y": 0,
                "metadata": {
                    "zone": Zone.normal.name,
                    "color": None,
                    "max_drones": 1,
                },
            }

        if not self.end_hub:
            self.end_hub = [
                {
                    "name": "",
                    "x": 0,
                    "y": 0,
                    "metadata": {
                        "zone": Zone.normal.name,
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
                    "metadata": {
                        "zone": Zone.normal.name,
                        "color": None,
                        "max_drones": 1,
                    },
                }
            ]

        if not self.connection:
            default_hub = self.hub[0]["name"] if self.hub else ""
            self.connection = [
                {
                    "src": default_hub,
                    "dst": default_hub,
                    "max_link_capacity": 1,
                }
            ]

    def read_from_file(self, filename: str):
        with open(filename, "r") as f:
            for line in f:
                clean_line = line.split("#")[0].strip()
                if clean_line:
                    self.parse_line(clean_line)
        self.set_default()


if __name__ == "__main__":
    pa = Parser()
    pa.read_from_file("01_linear_path.txt")
    print("nb dron : ===", pa.nb_drones)
    print("\nstart_hub: ===", pa.start_hub)
    print("\nhub: ===", pa.hub)
    print("\nend_hub: ===", pa.end_hub)
    print("\n connection: ===", pa.connection)
