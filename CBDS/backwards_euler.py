#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e BackwardsEuler -sSrgv ../CBDS/diagrams/backwards_euler.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class BackwardsEuler(CBD):
    def __init__(self, block_name, delta_t):
        super().__init__(block_name, input_ports=['IN1', 'IC'], output_ports=['OUT1'])

        # Create the Blocks
        self.addBlock(ConstantBlock("delta_t", value=(delta_t)))
        self.addBlock(ProductBlock("product", numberOfInputs=(2)))
        self.addBlock(DelayBlock("delay_value"))
        self.addBlock(AdderBlock("sum", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("IN1", "product", input_port_name='IN2')
        self.addConnection("IC", "delay_value", input_port_name='IC')
        self.addConnection("delta_t", "product", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("delay_value", "sum", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("product", "sum", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("sum", "OUT1", output_port_name='OUT1')
        self.addConnection("sum", "delay_value", output_port_name='OUT1', input_port_name='IN1')


