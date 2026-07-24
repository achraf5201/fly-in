"""Command-line entry point for the drone routing simulation."""

from __future__ import annotations

import sys

from graph import Graph
from parsing import Parser
from simulation import Simulation


def main() -> None:
    """Parse the input file, build the graph, and run the simulation.

    Reads the configuration filename from the command line, parses
    and validates it, builds the internal graph representation, and
    runs the drone simulation to completion. Any failure along the
    way is reported with a short message instead of a traceback.
    """
    if len(sys.argv) < 2:
        print("Usage: python3 main.py <filename>")
        sys.exit(1)

    filename = sys.argv[1]

    try:
        parser = Parser()
        parser.main(filename)

        sim_graph = Graph(parser)
        sim = Simulation(sim_graph)
        sim.run()
    except (SystemExit, KeyboardInterrupt):
        raise
    except Exception as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()
