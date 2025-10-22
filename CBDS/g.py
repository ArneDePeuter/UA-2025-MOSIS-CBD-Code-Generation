#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e g -sSrgv ../CBDS/diagrams/g.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class g(CBD):
    def __init__(self, block_name):
        super().__init__(block_name, input_ports=['t'], output_ports=['g(t)'])

        # Create the Blocks
        self.addBlock(ConstantBlock("z7u9qRjq9IIa_rlDleww-6", value=(2)))
        self.addBlock(ConstantBlock("z7u9qRjq9IIa_rlDleww-8", value=(3)))
        self.addBlock(PowerBlock("z7u9qRjq9IIa_rlDleww-10"))
        self.addBlock(InverterBlock("z7u9qRjq9IIa_rlDleww-14"))
        self.addBlock(AdderBlock("z7u9qRjq9IIa_rlDleww-18", numberOfInputs=(2)))
        self.addBlock(ConstantBlock("z7u9qRjq9IIa_rlDleww-25", value=(2)))
        self.addBlock(ProductBlock("z7u9qRjq9IIa_rlDleww-28", numberOfInputs=(2)))
        self.addBlock(AdderBlock("z7u9qRjq9IIa_rlDleww-33", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("t", "z7u9qRjq9IIa_rlDleww-18", input_port_name='IN1')
        self.addConnection("t", "z7u9qRjq9IIa_rlDleww-33", input_port_name='IN2')
        self.addConnection("z7u9qRjq9IIa_rlDleww-10", "z7u9qRjq9IIa_rlDleww-14", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("z7u9qRjq9IIa_rlDleww-8", "z7u9qRjq9IIa_rlDleww-18", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("z7u9qRjq9IIa_rlDleww-18", "z7u9qRjq9IIa_rlDleww-10", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("z7u9qRjq9IIa_rlDleww-25", "z7u9qRjq9IIa_rlDleww-10", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("z7u9qRjq9IIa_rlDleww-14", "z7u9qRjq9IIa_rlDleww-28", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("z7u9qRjq9IIa_rlDleww-6", "z7u9qRjq9IIa_rlDleww-33", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("z7u9qRjq9IIa_rlDleww-33", "z7u9qRjq9IIa_rlDleww-28", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("z7u9qRjq9IIa_rlDleww-28", "g(t)", output_port_name='OUT1')


