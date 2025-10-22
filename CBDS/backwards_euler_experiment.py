#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e BackwardsEuler -sSrgv ../CBDS/diagrams/backwards_euler.drawio -d ../CBDS -f

from backwards_euler import *
from pyCBD.simulator import Simulator


cbd = BackwardsEuler("BackwardsEuler")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results