#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e g -sSrgv ../CBDS/diagrams/g.drawio -d ../CBDS -f

from g import *
from pyCBD.simulator import Simulator


cbd = g("g")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results