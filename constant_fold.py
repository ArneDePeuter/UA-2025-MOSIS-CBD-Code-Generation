from pyCBD.Core import CBD
from pyCBD.lib.std import *

from CBDTranspiler.constant_folder import ConstantFolder

class ToFold(CBD):
    def __init__(self):
        super().__init__("ToFold")

        # Constants
        self.addBlock(ConstantBlock("c2", value=2))
        self.addBlock(ConstantBlock("c3", value=3))

        # Add and multiply constants
        self.addBlock(AdderBlock("add"))
        self.addBlock(ProductBlock("mul"))

        # Connections: (2 + 3) * 3
        self.addConnection("c2", "add", output_port_name="OUT1", input_port_name="IN1")
        self.addConnection("c3", "add", output_port_name="OUT1", input_port_name="IN2")
        self.addConnection("add", "mul", output_port_name="OUT1", input_port_name="IN1")
        self.addConnection("c3", "mul", output_port_name="OUT1", input_port_name="IN2")

cbd = ToFold()
folder = ConstantFolder(cbd)
cbd = folder.fold()
print(cbd.getBlockByName("mul").getOutputPortByName("OUT1").get())
