from typing import List, Dict, Any
import sys


class Metadata:
    def __init__(self):
        self.color: str = None
        self.zone: str = "normal"
        self.cost: int = 1
        self.max_drones: int = 1


class Hub(Metadata):
    def __init__(self):
        self.name: str = ""
        self.x: int = 0
        self.y: int = 0
        self.metadata: Metadata = Metadata()


class Start_hub(Hub):
    pass


class End_hub(Hub):
    pass


class Connection:
    def __init__(self):
        self.src: str = ""
        self.dst: str = ""
        self.max_link_capacity: int = 1


class Parser:
    def __init__(self) -> None:
        self.nb_drones: int = 0
        self.start_hub: Dict[str, Start_hub] = {}
        self.end_hub: Dict[str, End_hub] = {}
        self.hub: Dict[str, Hub] = {}
        self.connection: List[Connection] = []

    def read_hubs_data(self, data_str: str):
        data = data_str.replace("[", "").replace("]", "").split()

        try:
            d = Hub()
            d.name = data[0]
            d.x = float(data[1]) if "." in data[1] else int(data[1])
            d.y = float(data[2]) if "." in data[2] else int(data[2])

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
                            d.metadata.color = value
                        elif "color" in key_lower and value == "":
                            d.metadata.color = None

                        if "zone" in key_lower and value != "":
                            d.metadata.zone = value
                        elif "zone" in key_lower and value == "":
                            d.metadata.zone = "normal"

                        if "max_drones" in key_lower and value != "":
                            d.metadata.max_drones = int(value)
                        elif "max_drones" in key_lower and value == "":
                            d.metadata.max_drones = 1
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
            d = self.read_hubs_data(value)
            self.start_hub[d.name] = d
            self.start_hub[d.name].metadata.max_drones = self.nb_drones

        elif key == "end_hub":
            d = self.read_hubs_data(value)
            self.end_hub[d.name] = d
            self.end_hub[d.name].metadata.max_drones = self.nb_drones

        elif key == "hub":
            d = self.read_hubs_data(value)
            self.hub[d.name] = d

        elif key == "connection":
            d = Connection()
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

                d.src = conct[0]
                d.dst = conct[1]

                if len(data) > 1:
                    capacity_str = "".join(
                        [char for char in data[1] if char.isdigit()]
                    )

                    try:
                        if capacity_str:
                            d.max_link_capacity = int(capacity_str)
                        else:
                            raise ValueError("error in metadata")
                    except ValueError as e:
                        print(e)
                        sys.exit()
                else:
                    d.max_link_capacity = 1

                self.connection.append(d)

    def read_from_file(self, filename: str):
        with open(filename, "r") as f:
            for line in f:
                clean_line = line.strip()

                if clean_line.startswith("#") or clean_line == "":
                    continue

                self.read_line(clean_line)

    def check_requirement(self):
        try:
            if len(self.start_hub) != 1 or len(self.end_hub) != 1:
                raise ValueError(
                    "There must be exactly one start_hub zone and one end_hub"
                )
        except ValueError as e:
            print(e)
            sys.exit()

    def zone_data(self):
        array: List[List[Any]] = []

        for name, object in self.start_hub.items():
            element = []
            s = ()
            element.append(name)
            s += (int(object.x),)
            s += (int(object.y),)
            element.append(s)
            array.append(element)

        for name, object in self.end_hub.items():
            element = []
            s = ()
            element.append(name)
            s += (int(object.x),)
            s += (int(object.y),)
            element.append(s)
            array.append(element)

        for name, object in self.hub.items():
            element = []
            s = ()
            element.append(name)
            s += (int(object.x),)
            s += (int(object.y),)
            element.append(s)
            array.append(element)

        return array

    def check_duplicate_zone(self):
        array = self.zone_data()

        for i in range(len(array)):
            try:
                x, y = array[i][1]

                # if x < 0 or y < 0:
                #     raise ValueError(
                #         "zone must have a valid integer coordinates."
                #     )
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
        array = []
        checker_list = []

        for c in self.connection:
            arr = sorted([c.src, c.dst])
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

    
        

    def main(self):
        self.read_from_file("01_linear_path.txt")
        self.check_requirement()
        self.connection_data()
        self.zone_data()
        self.check_duplicate_zone()


if __name__ == "__main__":
    parser = Parser()
    parser.main()
    print(parser.hub)
