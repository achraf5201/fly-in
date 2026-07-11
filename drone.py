from parsing import Parser
from typing import List, Any


class Drone:
    def __init__(self, drone_id: int, start_hub: str):
        self.id: int = drone_id
        self.current_location: str = start_hub
        self.cost: int = 0
        self.obj_path = []
        self.path = []
        self.is_finished: bool = False
        self.turn: int = 0


class Drones:
    def __init__(self):
        self.drones: List[Drone] = []

    def create_drones(self, nb_drones, start):
        for i in range(nb_drones):
            d = Drone(i + 1, start)
            self.drones.append(d)
