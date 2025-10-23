from pyCBD.Core import CBD
from pyCBD.lib.std import *

from CBDTranspiler.constant_folder import ConstantFolder
from CBDTranspiler.graph import GraphBuilder
from CBDS.clock import Clock

class ToFold(CBD):
    def __init__(self):
        super().__init__("ToFold")

        # Constants
        self.addBlock(ConstantBlock("c2", value=2))
        self.addBlock(ConstantBlock("c3", value=3))

        # Add and multiply constants
        self.addBlock(AdderBlock("add"))
        self.addBlock(ProductBlock("mul"))
        self.addBlock(AdderBlock("add2"))
        self.addBlock(Clock("Clock", t0=0, delta_t=1))

        # Connections: (2 + 3) * 3
        self.addConnection("c2", "add", output_port_name="OUT1", input_port_name="IN1")
        self.addConnection("c3", "add", output_port_name="OUT1", input_port_name="IN2")
        self.addConnection("add", "mul", output_port_name="OUT1", input_port_name="IN1")
        self.addConnection("c3", "mul", output_port_name="OUT1", input_port_name="IN2")

        # make add2 blocked by connecting to Clock
        self.addConnection("Clock", "add2", output_port_name="t", input_port_name="IN1")
        self.addConnection("mul", "add2", output_port_name="OUT1", input_port_name="IN2")

cbd = ToFold()
folder = ConstantFolder(cbd)
print(GraphBuilder(cbd).build(0).to_dot())
cbd = folder.fold()
print(cbd.getBlockByName("mul_folded").getValue())  # Should print 15
print(GraphBuilder(cbd).build(0).to_dot())
