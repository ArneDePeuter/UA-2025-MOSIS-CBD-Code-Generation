#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e Counter -sSrgv ../CBDS/diagrams/counter.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class Counter(CBD):
    def __init__(self, block_name):
        super().__init__(block_name, input_ports=[], output_ports=[])

        # Create the Blocks
        self.addBlock(ConstantBlock("const1", value=(1)))
        self.addBlock(AdderBlock("adder", numberOfInputs=(2)))
        self.addBlock(ConstantBlock("const2", value=(0)))
        self.addBlock(DelayBlock("delay"))

        # Create the Connections
        self.addConnection("const2", "delay", output_port_name='OUT1', input_port_name='IC')
        self.addConnection("delay", "adder", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("adder", "delay", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("const1", "adder", output_port_name='OUT1', input_port_name='IN1')


