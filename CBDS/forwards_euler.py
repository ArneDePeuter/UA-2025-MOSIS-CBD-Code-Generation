#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e ForwardsEuler -sSrgv ../CBDS/diagrams/forwards_euler.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class ForwardsEuler(CBD):
    def __init__(self, block_name, delta_t):
        super().__init__(block_name, input_ports=['IC', 'IN1'], output_ports=['OUT1'])

        # Create the Blocks
        self.addBlock(ConstantBlock("delta_t", value=(delta_t)))
        self.addBlock(ProductBlock("product", numberOfInputs=(2)))
        self.addBlock(DelayBlock("delay_value"))
        self.addBlock(AdderBlock("sum", numberOfInputs=(2)))
        self.addBlock(DelayBlock("zero_one_flipflop"))
        self.addBlock(ConstantBlock("zero", value=(0)))
        self.addBlock(ConstantBlock("one", value=(1)))
        self.addBlock(ProductBlock("oKnOVIbmtpoETuER0DH0-12", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("IN1", "product", input_port_name='IN2')
        self.addConnection("IC", "delay_value", input_port_name='IC')
        self.addConnection("delta_t", "product", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("delay_value", "sum", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("sum", "OUT1", output_port_name='OUT1')
        self.addConnection("sum", "delay_value", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("zero", "zero_one_flipflop", output_port_name='OUT1', input_port_name='IC')
        self.addConnection("one", "zero_one_flipflop", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("zero_one_flipflop", "oKnOVIbmtpoETuER0DH0-12", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("product", "oKnOVIbmtpoETuER0DH0-12", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("oKnOVIbmtpoETuER0DH0-12", "sum", output_port_name='OUT1', input_port_name='IN1')


