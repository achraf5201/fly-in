from parsing import Parser
from typing import List, Any


class Drone:
    def __init__(self, drone_id: int, start_hub: str):
        self.id: str = f"D{drone_id}"
        self.current_location: str = start_hub
        self.path: List[Any] = []
        self.is_finished: bool = False
