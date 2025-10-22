#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e Clock -sSrgv ../CBDS/diagrams/clock.drawio -d ../CBDS -f

from clock import *
from pyCBD.simulator import Simulator


cbd = Clock("Clock")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results