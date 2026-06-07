import networkx as nx
import matplotlib.pyplot as plt
from main import Parser


def visualize_network(parser):
    # 1. Create a Directed Graph (since drones travel from src to dst)
    G = nx.DiGraph()

    # Dictionaries to hold positions and colors for plotting
    positions = {}
    node_colors = []

    # Helper function to process each node
    def add_node_to_graph(hub_data, default_color):
        if not hub_data or not hub_data.get("name"):
            return

        name = hub_data["name"]
        G.add_node(name)

        # Set exact x, y coordinates from your parsed file
        positions[name] = (hub_data["x"], hub_data["y"])

        # Use the custom color from metadata if it exists, otherwise use default
        color = hub_data["metadata"].get("color")
        if not color:
            color = default_color
        node_colors.append(color)

    # 2. Add all nodes to the graph
    # Start Hubs get a default green color
    add_node_to_graph(parser.start_hub, "lightgreen")

    # Regular Hubs get a default blue color
    for h in parser.hub:
        add_node_to_graph(h, "lightblue")

    # End Hubs get a default red color
    for h in parser.end_hub:
        add_node_to_graph(h, "salmon")

    # 3. Add connections (edges)
    edge_labels = {}
    for conn in parser.connection:
        src = conn.get("src")
        dst = conn.get("dst")
        capacity = conn.get("max_link_capacity", 1)

        # Add edge between source and destination
        if src and dst:
            G.add_edge(src, dst)
            edge_labels[(src, dst)] = f"Cap: {capacity}"

    # 4. Render the Graph
    plt.figure(figsize=(10, 8))

    # Draw nodes and edges
    nx.draw(
        G,
        positions,
        with_labels=True,
        node_color=node_colors,
        node_size=2000,
        font_size=10,
        font_weight="bold",
        arrows=True,
        arrowsize=20,
    )

    # Draw the connection capacity labels
    nx.draw_networkx_edge_labels(
        G, positions, edge_labels=edge_labels, font_color="red"
    )

    # Add a title displaying total drones
    plt.title(f"Drone Logistics Network (Total Drones: {parser.nb_drones})")

    # Show the interactive window
    plt.show()


if __name__ == "__main__":
    pa = Parser()
    pa.read_from_file("01_linear_path.txt")

    # Call the new visualization function
    visualize_network(pa)
