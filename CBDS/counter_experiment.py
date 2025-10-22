#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e Counter -sSrgv ../CBDS/diagrams/counter.drawio -d ../CBDS -f

from counter import *
from pyCBD.simulator import Simulator


cbd = Counter("Counter")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results