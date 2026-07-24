"""Parser for the drone-routing configuration file format.

The configuration file describes the number of drones, exactly one
start hub, exactly one end hub, any number of intermediate hubs, and
the connections between them. See :meth:`Parser.read_hubs_data` and
:meth:`Parser.read_line` for the exact grammar accepted for each kind
of line.
"""

from __future__ import annotations

import re
import sys
from typing import TYPE_CHECKING, Dict, List, NoReturn, Optional, Tuple, Union

if TYPE_CHECKING:
    from drone import Drone


class Metadata:
    """Optional attributes that can be attached to a hub."""

    def __init__(self) -> None:
        """Initialize metadata with the documented default values."""
        self.color: Optional[str] = None
        self.zone: str = "normal"
        self.cost: float = 1.0
        self.max_drones: int = 1


class Hub:
    """A named zone with 2D coordinates, metadata, and live drone state.

    Attributes:
        name: Unique identifier for the hub.
        x: X coordinate of the hub.
        y: Y coordinate of the hub.
        metadata: Optional attributes parsed from the config file.
        drones: Drones currently occupying this hub. Populated by the
            simulation, not the parser.
        max_drones: Maximum number of drones this hub can hold at
            once. Populated by the simulation, not the parser.
    """

    def __init__(self) -> None:
        """Initialize an empty hub with default coordinates and metadata."""
        self.name: str = ""
        self.x: float = 0.0
        self.y: float = 0.0
        self.metadata: Metadata = Metadata()
        self.drones: List["Drone"] = []
        self.max_drones: int = 0


class Start_hub(Hub):
    """A hub marked as the drones' starting point."""


class End_hub(Hub):
    """A hub marked as the drones' destination."""


class Connection:
    """A link between two hubs that drones can travel across.

    Attributes:
        src: Name of the first hub the connection links.
        dst: Name of the second hub the connection links.
        max_link_capacity: Maximum number of drones allowed to use
            this connection at the same time.
        name: Display name of the connection. Populated by
            :class:`graph.Graph`, not the parser.
        drones: Drones currently in transit on this connection.
            Populated by the simulation, not the parser.
        zone1: The hub object corresponding to ``src``. Populated by
            :class:`graph.Graph`, not the parser.
        zone2: The hub object corresponding to ``dst``. Populated by
            :class:`graph.Graph`, not the parser.
    """

    def __init__(self) -> None:
        """Initialize an empty connection with default capacity."""
        self.src: str = ""
        self.dst: str = ""
        self.max_link_capacity: int = 1
        self.name: str = ""
        self.drones: List["Drone"] = []
        self.zone1: Optional[Hub] = None
        self.zone2: Optional[Hub] = None


class Parser:
    """Reads a configuration file into hubs, connections, and settings."""

    def __init__(self) -> None:
        """Initialize an empty parser with no hubs or connections yet."""
        self.nb_drones: int = -1
        self.start_hub: Dict[str, Hub] = {}
        self.end_hub: Dict[str, Hub] = {}
        self.hub: Dict[str, Hub] = {}
        self.connection: List[Connection] = []
        self.flag: int = -1

    def print_and_exit(
        self, e: Union[str, Exception], index_line: Union[str, int] = ""
    ) -> NoReturn:
        """Print an error message and terminate the program.

        Args:
            e: The error message or exception to display.
            index_line: The 1-based line number where the error was
                found, if any.

        Raises:
            SystemExit: Always raised to end the program after
                printing the error.
        """
        if index_line != "":
            print(f"{e}, line", index_line)
        else:
            print(e)
        sys.exit(1)

    def read_hubs_data(self, data_str: str, index_line: int) -> Hub:
        """Parse a single ``<name> <x> <y> [metadata]`` hub definition.

        Args:
            data_str: The text following the ``hub:``/``start_hub:``/
                ``end_hub:`` key.
            index_line: The 1-based line number, used in error messages.

        Returns:
            A populated :class:`Hub` instance.
        """
        pattern = (
            r"^(\S+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)(?:\s+\[(.*)\])?$"
        )

        m = re.match(pattern, data_str)
        if not m:
            self.print_and_exit("hub: <name> <x> <y> [metadata]", index_line)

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
                    raise ValueError("error in metadata [key=value]")
            except ValueError as e:
                self.print_and_exit(e, index_line)
            checker_list: List[str] = []
            try:
                for item in element_arr:
                    if item in checker_list:
                        raise ValueError("error in metadata [key=value]")
                    checker_list.append(item)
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
                        if value == "":
                            raise ValueError("empty color name")
                        for c in value:
                            if c.isdigit():
                                raise ValueError(
                                    "color must be valid single-word strings")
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

    def read_line(self, line: str, index_line: int) -> None:
        """Parse and record a single non-empty, non-comment config line.

        Args:
            line: The stripped line content.
            index_line: The 1-based line number, used in error messages.
        """
        if ":" not in line:
            print(f"error line {index_line}")
            sys.exit(1)

        arr = line.split(":", 1)
        key = arr[0].strip()
        value = arr[1].strip()
        if "#" in value:
            idx = value.index("#")
            value = value[:idx].strip()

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
            try:
                if d.name in self.start_hub:
                    raise ValueError("start zone must have a unique name")
            except ValueError as e:
                self.print_and_exit(e, index_line)
            self.start_hub[d.name] = d
            self.start_hub[d.name].metadata.max_drones = self.nb_drones

        elif key == "end_hub":
            if self.flag == -1:
                self.flag = 0
            d = self.read_hubs_data(value, index_line)
            try:
                if d.name in self.end_hub:
                    raise ValueError("end zone must have a unique name")
            except ValueError as e:
                self.print_and_exit(e, index_line)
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
            conn = Connection()
            data = value.split()

            if data and "-" in data[0]:
                conct = data[0].split("-")
                try:
                    if conct[0] == conct[1]:
                        raise ValueError("cunnection error")
                    if "" in conct:
                        raise ValueError(
                            "Connections must link"
                            " only previously defined zones"
                        )
                except ValueError as e:
                    self.print_and_exit(e, index_line)

                conn.src = conct[0]
                conn.dst = conct[1]
                if len(data) > 1:
                    try:
                        if len(data) > 2:
                            raise ValueError("error in metadata [key=value]")
                    except ValueError as e:
                        self.print_and_exit(e, index_line)

                    element = data[1].replace("[", "").replace("]", "")
                    try:
                        max_link, num = element.split("=")
                        if max_link != "max_link_capacity":
                            raise ValueError("error in metadata [key=value]")
                        capacity_str = int(num)
                    except ValueError:
                        self.print_and_exit(
                            "error in metadata [key=value]", index_line)
                    try:
                        if capacity_str:
                            conn.max_link_capacity = int(capacity_str)
                            if conn.max_link_capacity < 0:
                                raise ValueError("negative max_link_capacity")
                        else:
                            raise ValueError("error in metadata [key=value]")
                    except ValueError as e:
                        self.print_and_exit(e, index_line)

                else:
                    conn.max_link_capacity = 1

                self.connection.append(conn)

        else:
            print(f"error line {index_line}")
            sys.exit(1)

    def read_from_file(self, filename: str) -> None:
        """Read and parse every line of the configuration file.

        Uses a context manager so the file handle is always closed,
        even if parsing raises partway through.

        Args:
            filename: Path to the configuration file to read.
        """
        try:
            with open(filename, "r", encoding="utf-8") as f:
                for index_line, line in enumerate(f, start=1):
                    clean_line = line.strip()

                    if clean_line.startswith("#") or clean_line == "":
                        continue

                    self.read_line(clean_line, index_line)
        except FileNotFoundError:
            self.print_and_exit(f"file not found: {filename}")
        except PermissionError:
            self.print_and_exit(f"permission denied: {filename}")
        except OSError as e:
            self.print_and_exit(e)

    def check_requirement(self) -> None:
        """Validate that exactly one start hub and end hub were defined."""
        try:
            if len(self.start_hub) != 1 or len(self.end_hub) != 1:
                raise ValueError(
                    "There must be exactly one start_hub zone and one end_hub"
                )
            if self.nb_drones < 0:
                raise ValueError("nb_drones not existe")
        except ValueError as e:
            self.print_and_exit(e)

    def zone_data(self) -> List[Tuple[str, Tuple[int, int]]]:
        """Collect ``(name, (x, y))`` pairs for every hub.

        Returns:
            A list pairing each hub's name with its integer
            ``(x, y)`` coordinates, used to check for duplicates.
        """
        array: List[Tuple[str, Tuple[int, int]]] = []
        for hubs in (self.start_hub, self.end_hub, self.hub):
            for name, hub_obj in hubs.items():
                array.append((name, (int(hub_obj.x), int(hub_obj.y))))
        return array

    def check_duplicate_zone(self) -> None:
        """Validate that every hub has a unique name and coordinates."""
        zone_names: set[str] = set()
        coordinates: set[Tuple[int, int]] = set()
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

    def connection_data(self) -> None:
        """Validate that connections reference known hubs and are unique."""
        all_hubs: Dict[str, Hub] = {
            **self.start_hub, **self.hub, **self.end_hub}
        array: List[List[str]] = []
        checker_list: List[List[str]] = []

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

    def main(self, filename: str) -> None:
        """Run the full parse-and-validate pipeline on a config file.

        Args:
            filename: Path to the configuration file to read.
        """
        self.read_from_file(filename)
        self.check_requirement()
        self.connection_data()
        self.zone_data()
        self.check_duplicate_zone()
