#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e Clock -sSrgv ../CBDS/diagrams/clock.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class Clock(CBD):
    def __init__(self, block_name, t0, delta_t):
        super().__init__(block_name, input_ports=[], output_ports=['t'])

        # Create the Blocks
        self.addBlock(ConstantBlock("const1", value=(delta_t)))
        self.addBlock(AdderBlock("adder", numberOfInputs=(2)))
        self.addBlock(ConstantBlock("const2", value=(t0)))
        self.addBlock(DelayBlock("delay"))

        # Create the Connections
        self.addConnection("const2", "delay", output_port_name='OUT1', input_port_name='IC')
        self.addConnection("delay", "adder", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("delay", "t", output_port_name='OUT1')
        self.addConnection("adder", "delay", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("const1", "adder", output_port_name='OUT1', input_port_name='IN1')


