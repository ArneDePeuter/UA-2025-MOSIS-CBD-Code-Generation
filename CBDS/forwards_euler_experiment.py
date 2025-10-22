#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e ForwardsEuler -sSrgv ../CBDS/diagrams/forwards_euler.drawio -d ../CBDS -f

from forwards_euler import *
from pyCBD.simulator import Simulator


cbd = ForwardsEuler("ForwardsEuler")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results