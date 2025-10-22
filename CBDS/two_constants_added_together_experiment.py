#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e TwoConstantsAddedTogether -sSrgv ../CBDS/diagrams/two_constants_added_together.drawio -d ../CBDS -f

from two_constants_added_together import *
from pyCBD.simulator import Simulator


cbd = TwoConstantsAddedTogether("TwoConstantsAddedTogether")

# Run the Simulation
sim = Simulator(cbd)
sim.run(10)

# TODO: Process Your Simulation Results