#!/usr/bin/python3
# This file was automatically generated from drawio2cbd with the command:
#   __main__.py -F CBD -e ForwardsEuler -sSrgv ../CBDS/diagrams/forwards_euler.drawio -d ../CBDS -f

from pyCBD.Core import *
from pyCBD.lib.std import *


class ForwardsEuler(CBD):
    def __init__(self, block_name, delta_t):
        super().__init__(block_name, input_ports=['IN1', 'IC'], output_ports=['OUT1'])

        # Create the Blocks
        self.addBlock(ConstantBlock("dnvtjxIeIjs3sMidZvzb-26", value=delta_t))
        self.addBlock(ConstantBlock("LvWKOm_Kc9Ttced6Q7hS-1", value=(0)))
        self.addBlock(DelayBlock("LvWKOm_Kc9Ttced6Q7hS-3"))
        self.addBlock(ProductBlock("LvWKOm_Kc9Ttced6Q7hS-9", numberOfInputs=(2)))
        self.addBlock(DelayBlock("LvWKOm_Kc9Ttced6Q7hS-15"))
        self.addBlock(AdderBlock("LvWKOm_Kc9Ttced6Q7hS-20", numberOfInputs=(2)))

        # Create the Connections
        self.addConnection("IN1", "LvWKOm_Kc9Ttced6Q7hS-3", input_port_name='IN1')
        self.addConnection("IC", "LvWKOm_Kc9Ttced6Q7hS-15", input_port_name='IC')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-1", "LvWKOm_Kc9Ttced6Q7hS-3", output_port_name='OUT1', input_port_name='IC')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-3", "LvWKOm_Kc9Ttced6Q7hS-9", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("dnvtjxIeIjs3sMidZvzb-26", "LvWKOm_Kc9Ttced6Q7hS-9", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-15", "LvWKOm_Kc9Ttced6Q7hS-20", output_port_name='OUT1', input_port_name='IN1')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-9", "LvWKOm_Kc9Ttced6Q7hS-20", output_port_name='OUT1', input_port_name='IN2')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-20", "OUT1", output_port_name='OUT1')
        self.addConnection("LvWKOm_Kc9Ttced6Q7hS-20", "LvWKOm_Kc9Ttced6Q7hS-15", output_port_name='OUT1', input_port_name='IN1')


