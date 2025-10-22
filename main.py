from pyCBD.Core import CBD, Port
from pyCBD.lib.std import AdderBlock, ConstantBlock, DelayBlock
from CBDTranspiler import CBD2C

def create_addition_cbd(c1: int, c2: int) -> CBD:
    cbd = CBD("AdditionCBD")
    const1 = ConstantBlock("Const1", value=c1)
    const2 = ConstantBlock("Const2", value=c2)
    adder = AdderBlock("Adder")

    cbd.addBlock(const1)
    cbd.addBlock(const2)
    cbd.addBlock(adder)

    Port.connect(const1.getOutputPortByName("OUT1"), adder.getInputPortByName("IN1"))
    Port.connect(const2.getOutputPortByName("OUT1"), adder.getInputPortByName("IN2"))

    cbd.addOutputPort("OUT")

    Port.connect(adder.getOutputPortByName("OUT1"), cbd.getOutputPortByName("OUT"))

    return cbd

cbd = CBD("ExampleCBD")
add_cbd = create_addition_cbd(2, 3)
one = ConstantBlock("Const2", value=1)
adder = AdderBlock("Adder")
delay = DelayBlock("Delay")
cbd.addBlock(add_cbd)
cbd.addBlock(one)
cbd.addBlock(adder)
cbd.addBlock(delay)

Port.connect(add_cbd.getOutputPortByName("OUT"), delay.getInputPortByName("IC"))
Port.connect(delay.getOutputPortByName("OUT1"), adder.getInputPortByName("IN1"))
Port.connect(one.getOutputPortByName("OUT1"), adder.getInputPortByName("IN2"))
Port.connect(adder.getOutputPortByName("OUT1"), delay.getInputPortByName("IN1"))

print(f"CBD Model: {cbd.getBlockName()}")
print(f"Blocks in CBD:")
for block in cbd.getBlocks():
    print(f" - {block.getBlockName()} ({block.getBlockType()})")

cbd2c = CBD2C(cbd)
cbd2c.generate(output_file="out.c")
