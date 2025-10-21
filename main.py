from pyCBD.Core import CBD, Port
from pyCBD.lib.std import AdderBlock, ConstantBlock
from src import CBD2C

cbd = CBD("ExampleCBD")
const1 = ConstantBlock("Const1", value=5)
const2 = ConstantBlock("Const2", value=10)
adder = AdderBlock("Adder1")
cbd.addBlock(const1)
cbd.addBlock(const2)
cbd.addBlock(adder)
Port.connect(const1.getOutputPortByName("OUT1"), adder.getInputPortByName("IN1"))
Port.connect(const2.getOutputPortByName("OUT1"), adder.getInputPortByName("IN2"))

print(f"CBD Model: {cbd.getBlockName()}")
print(f"Blocks in CBD:")
for block in cbd.getBlocks():
    print(f" - {block.getBlockName()} ({block.getBlockType()})")

cbd2c = CBD2C(cbd)
with open("generated_code.c", "w") as f:
    f.write(cbd2c.generate())
