from collections import defaultdict
d = defaultdict(list)
print(d)

d['juices'].append(8)
print(d)



# -----------------------------------------------
class Metadata:
    def __int__(self):
        self.color: str = None
        self.zone: str = "normal"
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
        self.src: str
        self.dst: str
        self.max_link_capacity: int = 1


# -----------------------------------------------
