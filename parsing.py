from pydantic import BaseModel, ValidationError
from typing import List, Dict, Any
import sys


class valid_metadata(BaseModel):
    color: str
    zone: str
    max_drones: int


class valid_zone(BaseModel):
    name: str
    x: int
    y: int
    metadata: valid_metadata


class valid_drones_type(BaseModel):
    nb_drones: int


class valid_connections(BaseModel):
    src: str
    dst: str
    max_link_capacity: int


class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub: List[Dict[str, Any]] = []
        self.end_hub: List[Dict[str, Any]] = []
        self.hub: List[Dict[str, Any]] = []
        self.connection: List[Dict[str, Any]] = []

    def read_hubs_data(self, data_str: str) -> Dict[str, Any]:
        data = data_str.replace("[", "").replace("]", "").split()
        try:
            d = {
                "name": data[0],
                "x": float(data[1]) if "." in data[1] else int(data[1]),
                "y": float(data[2]) if "." in data[2] else int(data[2]),
                "metadata": {
                    "color": None,
                    "zone": "normal",
                    "max_drones": 1,
                },
            }
        except Exception:
            print("hub: <name> <x> <y> [metadata]")
            sys.exit()

        for c in data[3:]:
            if "=" in c:
                key, value = c.split("=", 1)
                key_lower = key.lower()
                try:
                    if key_lower in ["color", "zone", "max_drones"]:
                        if "color" in key_lower and value != "":
                            d["metadata"]["color"] = value
                        elif "color" in key_lower and value == "":
                            d["metadata"]["color"] = None

                        if "zone" in key_lower and value != "":
                            d["metadata"]["zone"] = value
                        elif "zone" in key_lower and value == "":
                            d["metadata"]["zone"] = "normal"

                        if "max_drones" in key_lower and value != "":
                            d["metadata"]["max_drones"] = int(value)
                        elif "max_drones" in key_lower and value == "":
                            d["metadata"]["max_drones"] = 1
                    else:
                        raise ValueError("error in metadata")
                except ValueError as e:
                    print(e)
                    sys.exit()

        return d

    def read_line(self, line: str):
        if ":" not in line:
            return

        arr = line.split(":", 1)
        key = arr[0].strip()
        value = arr[1].strip()

        if key == "nb_drones":
            try:
                self.nb_drones = int(value)
            except ValueError as e:
                print(e)
                sys.exit()
        elif key == "start_hub":
            self.start_hub.append(self.read_hubs_data(value))
        elif key == "end_hub":
            self.end_hub.append(self.read_hubs_data(value))
        elif key == "hub":
            self.hub.append(self.read_hubs_data(value))
        elif key == "connection":
            d = {}
            data = value.split()

            if data and "-" in data[0]:
                conct = data[0].split("-")
                try:
                    if "" in conct:
                        raise ValueError(
                            "Connections must link only previously defined zones"
                        )
                except ValueError as e:
                    print(e)
                    sys.exit()
                d["src"] = conct[0]
                d["dst"] = conct[1]

                if len(data) > 1:
                    capacity_str = "".join(
                        [char for char in data[1] if char.isdigit()]
                    )
                    try:
                        if capacity_str:
                            d["max_link_capacity"] = int(capacity_str)
                        else:
                            raise ValueError("error in metadata")
                    except ValueError as e:
                        print(e)
                        sys.exit()
                else:
                    d["max_link_capacity"] = 1
                self.connection.append(d)

    def set_default(self):
        if not self.start_hub:
            self.start_hub = {
                "name": "",
                "x": 0,
                "y": 0,
                "metadata": {
                    "zone": "normal",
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
                    "metadata": {
                        "zone": "normal",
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
                # hna
                clean_line = line.strip()
                if clean_line.startswith("#") or clean_line == "":
                    continue
                if clean_line:
                    self.read_line(clean_line)
        self.set_default()

    def data_validation(self):
        try:
            valid_drones_type(nb_drones=self.nb_drones)
            for element in self.start_hub:
                valid_zone.model_validate(element)
            for element in self.end_hub:
                valid_zone.model_validate(element)
            for element in self.hub:
                valid_zone.model_validate(element)
            for element in self.connection:
                valid_connections.model_validate(element)
        except ValidationError as e:
            print(e)
            sys.exit()

    def check_requirement(self):
        try:
            if len(self.start_hub) != 1 or len(self.end_hub) != 1:
                raise ValueError(
                    "There must be exactly one start_hub: zone and one end_hub"
                )
        except ValueError as e:
            print(e)
            sys.exit()

    def zone_data(self):
        array: List[List[Any]] = []
        for e in self.start_hub:
            element: list[Any] = []
            s: tuple = ()
            for k, v in e.items():
                if k == "name":
                    element.append(v)
                if k == "x":
                    s += (int(v),)
                if k == "y":
                    s += (int(v),)
            element.append(s)
            array.append(element)
        for e in self.end_hub:
            element: list[Any] = []
            s: tuple = ()
            for k, v in e.items():
                if k == "name":
                    element.append(v)
                if k == "x":
                    s += (int(v),)
                if k == "y":
                    s += (int(v),)
            element.append(s)
            array.append(element)

        for e in self.hub:
            element: list[Any] = []
            s: tuple = ()
            for k, v in e.items():
                if k == "name":
                    element.append(v)
                if k == "x":
                    s += (int(v),)
                if k == "y":
                    s += (int(v),)
            element.append(s)
            array.append(element)
        return array

    def check_duplicate_zone(self):
        array = self.zone_data()
        for i in range(len(array)):
            try:
                x, y = array[i][1]
                if x < 0 or y < 0:
                    raise ValueError(
                        " zone must have a valid integer coordinates."
                    )
            except ValueError as e:
                print(e)
                sys.exit()
            for k in range(i + 1, len(array)):
                try:
                    for j in range(2):
                        if array[i][j] == array[k][j]:
                            raise ValueError(
                                "zone must have a unique name and have a unique coordinates"
                            )
                except ValueError as e:
                    print(e)
                    sys.exit()

    def connection_data(self):
        array: List[str] = []
        checker_list: List[str] = []
        for c in self.connection:
            arr = sorted(list(c["src"] + "-" + c["dst"]))
            array.append(arr)
        try:
            for element in array:
                if element not in checker_list:
                    checker_list.append(element)
                else:
                    raise ValueError(
                        "The same connection must not appear more than once"
                    )
        except ValueError as e:
            print(e)
            sys.exit()


if __name__ == "__main__":
    pa = Parser()
    pa.read_from_file("01_linear_path.txt")
    pa.data_validation()
    pa.check_requirement()
    pa.check_duplicate_zone()
    pa.connection_data()
    print("good")
    print(pa.nb_drones)
    print(pa.start_hub)
    print(pa.hub)
    print(pa.end_hub)
    print(pa.connection)
