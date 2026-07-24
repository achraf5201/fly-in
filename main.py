from parsing import Parser
from graph import Graph
from simulation import Simulation
import sys


if __name__ == "__main__":

    try:
        filaname = sys.argv[1]
    except Exception as e:
        print(e)
        sys.exit()
    try:
        parser = Parser()
        parser.main(filaname)

        sim_graph = Graph(parser)

        sim = Simulation(sim_graph)

        sim.run()
    except BaseException as e:
        print(e)
