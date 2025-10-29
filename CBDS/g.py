#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e g -sSrgv ../CBDS/diagrams/g.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class g(CBD):
    def __init__(self, block_name):
        super().__init__(block_name, input_ports=['t'], output_ports=['g(t)'])

        # Create the Blocks
        self.addBlock(ConstantBlock("const_2", value=(2)))
        self.addBlock(ConstantBlock("const_3", value=(3)))
        self.addBlock(PowerBlock("power"))
        self.addBlock(InverterBlock("inverter"))
        self.addBlock(AdderBlock("adder", numberOfInputs=(2)))
        self.addBlock(ConstantBlock("const_2_2", value=(2)))
        self.addBlock(ProductBlock("product", numberOfInputs=(2)))
        self.addBlock(AdderBlock("adder_2", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("t", "adder", input_port_name='IN1')
        self.addConnection("t", "adder_2", input_port_name='IN2')
        self.addConnection("power", "inverter", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("const_3", "adder", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("adder", "power", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("const_2_2", "power", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("inverter", "product", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("const_2", "adder_2", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("adder_2", "product", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("product", "g(t)", output_port_name='OUT1')


