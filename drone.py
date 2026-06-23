from parsing import Parser


class Drone:
    def __init__(self, drone_id: int, start_hub: Hub):
        self.id: str = f"D{drone_id}"
        self.current_location: Union[Hub, Connection] = start_hub
        self.path: List[Hub] = []
        self.is_finished: bool = False