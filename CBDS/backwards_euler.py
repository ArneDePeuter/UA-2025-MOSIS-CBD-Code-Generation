#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e BackwardsEuler -sSrgv ../CBDS/diagrams/backwards_euler.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class BackwardsEuler(CBD):
    def __init__(self, block_name, delta_t):
        super().__init__(block_name, input_ports=['IC', 'IN1'], output_ports=['OUT1'])

        # Create the Blocks
        self.addBlock(ConstantBlock("dnvtjxIeIjs3sMidZvzb-26", value=delta_t))
        self.addBlock(ProductBlock("dnvtjxIeIjs3sMidZvzb-76", numberOfInputs=(2)))
        self.addBlock(DelayBlock("dnvtjxIeIjs3sMidZvzb-84"))
        self.addBlock(AdderBlock("dnvtjxIeIjs3sMidZvzb-89", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("IN1", "dnvtjxIeIjs3sMidZvzb-76", input_port_name='IN2')
        self.addConnection("IC", "dnvtjxIeIjs3sMidZvzb-84", input_port_name='IC')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-26", "dnvtjxIeIjs3sMidZvzb-76", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-84", "dnvtjxIeIjs3sMidZvzb-89", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-76", "dnvtjxIeIjs3sMidZvzb-89", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-89", "OUT1", output_port_name='OUT1')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-89", "dnvtjxIeIjs3sMidZvzb-84", output_port_name='OUT1', input_port_name='IN1')


