from pyCBD.Core import CBD, Port
from pyCBD.lib.std import AdderBlock, ConstantBlock, DelayBlock
from src import execute

cbd = CBD("ExampleCBD")
const1 = ConstantBlock("Const1", value=0)
const2 = ConstantBlock("Const2", value=1)
adder = AdderBlock("Adder")
delay = DelayBlock("Delay")
cbd.addBlock(const1)
cbd.addBlock(const2)
cbd.addBlock(adder)
cbd.addBlock(delay)

Port.connect(const1.getOutputPortByName("OUT1"), delay.getInputPortByName("IC"))
Port.connect(delay.getOutputPortByName("OUT1"), adder.getInputPortByName("IN1"))
Port.connect(const2.getOutputPortByName("OUT1"), adder.getInputPortByName("IN2"))
Port.connect(adder.getOutputPortByName("OUT1"), delay.getInputPortByName("IN1"))

print(f"CBD Model: {cbd.getBlockName()}")
print(f"Blocks in CBD:")
for block in cbd.getBlocks():
    print(f" - {block.getBlockName()} ({block.getBlockType()})")

output = execute(cbd, iterations=5, delta_t=1.0, trace_file="output.csv")
