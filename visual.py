import networkx as nx
import matplotlib.pyplot as plt
from parsing import Parser


class Graph:
    def __init__(self):
        self.nx_graph = nx.DiGraph()

    def connecte_hubs(self, all_hubs, connection):
        for c in connection:
            if c.src in all_hubs and c.dst in all_hubs:
                src_obj = all_hubs[c.src]
                dst_obj = all_hubs[c.dst]

                cost = 0
                zone = dst_obj.metadata.zone.lower()
                if zone in ["normal", "priority"]:
                    cost = 1
                elif zone == "restricted":
                    cost = 2
                self.nx_graph.add_node(
                    c.src,
                    pos=(src_obj.x, src_obj.y),
                    color=src_obj.metadata.color,
                )
                self.nx_graph.add_node(
                    c.dst,
                    pos=(dst_obj.x, dst_obj.y),
                    color=dst_obj.metadata.color,
                )
                self.nx_graph.add_edge(
                    c.src, c.dst, capacity=c.max_link_capacity, weight=cost
                )

    def structured_data(self):
        p = Parser()
        p.main()

        all_hubs = {}
        all_hubs.update(p.start_hub)
        all_hubs.update(p.hub)
        all_hubs.update(p.end_hub)
        self.connecte_hubs(all_hubs, p.connection)

    def display(self):
        plt.figure(figsize=(10, 8))

        pos = nx.get_node_attributes(self.nx_graph, "pos")
        if not pos:
            pos = nx.spring_layout(self.nx_graph)
        node_colors = [
            data.get("color", "lightblue")
            for node, data in self.nx_graph.nodes(data=True)
        ]

        nx.draw(
            self.nx_graph,
            pos,
            with_labels=True,
            node_color=node_colors,
            node_size=2000,
            font_size=10,
            font_weight="bold",
            edge_color="gray",
            arrows=True,
        )

        edge_labels = nx.get_edge_attributes(self.nx_graph, "weight")
        nx.draw_networkx_edge_labels(
            self.nx_graph, pos, edge_labels=edge_labels
        )

        plt.title("Drone Hub Routing Network")
        plt.show()


g = Graph()
g.structured_data()
g.display()
