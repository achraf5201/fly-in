from typing import List, Dict, Any
import sys
import re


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
    def print_and_exit(self, e, index_line=""):
        if index_line != "":
            print(f"{e}, line", index_line)
        else:
            print(e)
        sys.exit()

    def __init__(self) -> None:
        self.nb_drones: int = -1
        self.start_hub: Dict[str, Start_hub] = {}
        self.end_hub: Dict[str, End_hub] = {}
        self.hub: Dict[str, Hub] = {}
        self.connection: List[Connection] = []
        self.flag = -1

    def read_hubs_data(self, data_str: str, index_line):
        pattern = (
            r"^(\S+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)(?:\s+\[(.*)\])?$"
        )

        m = re.match(pattern, data_str)

        if not m:
            self.print_and_exit("hub: <name> <x> <y> [metadata]")

        d = Hub()
        d.name = m.group(1)
        d.x = float(m.group(2)) if "." in m.group(2) else int(m.group(2))
        d.y = float(m.group(3)) if "." in m.group(3) else int(m.group(3))

        metadata = m.group(4)

        if metadata:
            try:
                if "=" not in metadata:
                    raise ValueError("key=value error")
            except ValueError as e:
                self.print_and_exit(e, index_line)
            element_arr = re.split(r"[= ]", metadata)
            try:
                if len(element_arr) % 2 != 0:
                    raise ValueError("error in metadata")
            except ValueError as e:
                self.print_and_exit(e, index_line)
            checker_list = []
            try:
                for e in element_arr:
                    if e in checker_list:
                        raise ValueError("error in metadata")
                    checker_list.append(e)
            except ValueError as e:
                self.print_and_exit(e, index_line)

            pairs = re.findall(
                r"([^\s=]+)\s*=\s*(.*?)(?=\s+[^\s=]+\s*=|$)", metadata
            )
            arr_zones = ["normal", "restricted", "blocked", "priority"]
            for key, value in pairs:
                key = key.lower()
                value = value.strip()

                try:
                    if key == "color":
                        if value.isalpha():
                            raise ValueError("color error")
                        d.metadata.color = value or None

                    elif key == "zone":
                        if value.lower() not in arr_zones:
                            raise ValueError("zone error")
                        d.metadata.zone = value or "normal"

                    elif key == "max_drones":
                        d.metadata.max_drones = int(value)

                    else:
                        raise ValueError(f"Unknown metadata: {key}")

                except ValueError as e:
                    self.print_and_exit(e, index_line)
        return d

    def read_line(self, line: str, index_line):
        if ":" not in line:
            print(f"error line {index_line}")
            sys.exit()

        arr = line.split(":", 1)
        key = arr[0].strip()
        value = arr[1].strip()
        if key == "nb_drones":
            try:
                if self.flag == -1:
                    self.flag = 1
                elif self.flag == 0:
                    raise ValueError("nb_drones must be the first key")
                try:
                    self.nb_drones = int(value)
                except ValueError:
                    self.print_and_exit(
                        f"Expected positive number got '{value}'", index_line
                    )
                if self.nb_drones <= 0:
                    raise ValueError("nb_drones must be positive <= 1")
            except ValueError as e:
                self.print_and_exit(e, index_line)

        elif key == "start_hub":
            if self.flag == -1:
                self.flag = 0
            d = self.read_hubs_data(value, index_line)
            self.start_hub[d.name] = d
            self.start_hub[d.name].metadata.max_drones = self.nb_drones

        elif key == "end_hub":
            if self.flag == -1:
                self.flag = 0
            d = self.read_hubs_data(value, index_line)
            self.end_hub[d.name] = d
            self.end_hub[d.name].metadata.max_drones = self.nb_drones

        elif key == "hub":
            if self.flag == -1:
                self.flag = 0
            d = self.read_hubs_data(value, index_line)
            try:
                if d.name in self.hub:
                    raise ValueError("zone must have a unique name")
                if d.metadata.max_drones <= 0:
                    raise ValueError("max_drones must be positive <= 1")
            except ValueError as e:
                self.print_and_exit(e, index_line)
            self.hub[d.name] = d

        elif key == "connection":
            if self.flag == -1:
                self.flag = 0
            d = Connection()
            data = value.split()

            if data and "-" in data[0]:
                conct = data[0].split("-")
                try:
                    if conct[0] == conct[1]:
                        raise ValueError("cunnection error")
                    if "" in conct:
                        raise ValueError(
                            "Connections must link only previously defined zones"
                        )
                except ValueError as e:
                    self.print_and_exit(e, index_line)

                d.src = conct[0]
                d.dst = conct[1]
                if len(data) > 1:
                    try:
                        if len(data) > 2:
                            raise ValueError("error in metadata")
                    except ValueError as e:
                        self.print_and_exit(e, index_line)
                    
                    element = data[1].replace("[", "").replace("]", "")
                    try:
                        max_link, num = element.split("=")
                        if max_link != "max_link_capacity":
                            raise ValueError("error in metadata")
                        capacity_str = int(num)
                    except ValueError:
                        self.print_and_exit("error in metadata", index_line)
                    try:
                        if capacity_str:
                            d.max_link_capacity = int(capacity_str)
                            if d.max_link_capacity < 0:
                                raise ValueError("negative max_link_capacity")
                        else:
                            raise ValueError("error in metadata")
                    except ValueError as e:
                        self.print_and_exit(e, index_line)

                else:
                    d.max_link_capacity = 1

                self.connection.append(d)
        else:
            print(f"error line {index_line}")
            sys.exit()

    def read_from_file(self, filename: str):
        try:
            with open(filename, "r") as f:
                for index_line, line in enumerate(f, start=1):
                    clean_line = line.strip()

                    if clean_line.startswith("#") or clean_line == "":
                        continue

                    self.read_line(clean_line, index_line)
        except FileNotFoundError as e:
            self.print_and_exit(e, index_line)

        except PermissionError as e:
            self.print_and_exit(e, index_line)

    def check_requirement(self):
        try:
            if len(self.start_hub) != 1 or len(self.end_hub) != 1:
                raise ValueError(
                    "There must be exactly one start_hub zone and one end_hub"
                )
            if self.nb_drones < 0:
                raise ValueError("nb_drones not existe")
        except ValueError as e:
            self.print_and_exit(e)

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

    # def check_duplicate_zone(self):
    #     array = self.zone_data()
    #     print(array)
    #     for i in range(len(array)):
    #         for k in range(i + 1, len(array)):
    #             try:
    #                 for j in range(2):
    #                     if array[i][j] == array[k][j]:
    #                         raise ValueError(
    #                             "zone must have a unique coordinates"
    #                         )
    #             except ValueError as e:
    #                 self.print_and_exit(e)

    def check_duplicate_zone(self):
        zone_names = set()
        coordinates = set()
        data = self.zone_data()
        try:
            for zone, cor in data:
                if zone in zone_names:
                    raise ValueError("duplicate zone name")
                if cor in coordinates:
                    raise ValueError("zone must have a unique coordinates")
                zone_names.add(zone)
                coordinates.add(cor)
        except ValueError as e:
            self.print_and_exit(e)

    def connection_data(self):  ######
        all_hubs = self.start_hub | self.hub | self.end_hub
        array = []
        checker_list = []

        for c in self.connection:
            try:
                if c.src not in all_hubs or c.dst not in all_hubs:
                    raise ValueError("connection zone invalid")
                arr = sorted([c.src, c.dst])
                array.append(arr)
            except ValueError as e:
                self.print_and_exit(e)

        try:
            for element in array:
                if element not in checker_list:
                    checker_list.append(element)
                else:
                    raise ValueError(
                        "The same connection must not appear more than once"
                    )
        except ValueError as e:
            self.print_and_exit(e)

    def main(self, filename):
        self.read_from_file(filename)
        self.check_requirement()
        self.connection_data()
        self.zone_data()
        self.check_duplicate_zone()


if __name__ == "__main__":
    filename = sys.argv[1]
    parser = Parser()
    parser.main(filename)
    print(parser.all_hubs)
