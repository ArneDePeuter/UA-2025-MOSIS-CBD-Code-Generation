#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e TwoConstantsAddedTogether -sSrgv ../CBDS/diagrams/two_constants_added_together.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class TwoConstantsAddedTogether(CBD):
    def __init__(self, block_name):
        super().__init__(block_name, input_ports=[], output_ports=['OUT1'])

        # Create the Blocks
        self.addBlock(ConstantBlock("const1", value=(3.7)))
        self.addBlock(AdderBlock("adder", numberOfInputs=(2)))
        self.addBlock(ConstantBlock("const2", value=(5)))

        # Create the Connections
        self.addConnection("const1", "adder", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("const2", "adder", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("adder", "OUT1", output_port_name='OUT1')


