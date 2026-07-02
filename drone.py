from parsing import Parser
from algo import Dijkstra_MA
from typing import List, Any


class Drone:
    def __init__(self, drone_id: int, start_hub: str):
        self.id: str = f"D{drone_id}"
        self.current_location: str = start_hub
        self.path: List[Any] = []
        self.is_finished: bool = False


class Drones:
    def __init__(self):
        self.drones: List[Drone] = []

    def create_drones(self, nb_drones, start):
        for i in range(nb_drones):
            d = Drone(i, start)
            self.drones.append({f"d{i}": d})
