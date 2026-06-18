from pydantic import BaseModel


class valid_drones_type(BaseModel):
    nb_drones: int


_ = valid_drones_type(nb_drones=5)
