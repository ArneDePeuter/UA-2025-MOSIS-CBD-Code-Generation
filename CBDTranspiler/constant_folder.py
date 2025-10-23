from pyCBD.Core import CBD, BaseBlock, Port
from pyCBD.lib.std import *
from collections import deque
from typing import Optional
import math

class ConstantFolder:
    def __init__(self, cbd:  CBD):
        self.cbd = cbd.flattened()
        self.visited = set()
        self.folded = set()

    @staticmethod
    def all_prev_blocks(block: BaseBlock) -> set[BaseBlock]:
        parents = set()
        q = deque([block])
        while q:
            current = q.popleft()
            for port in current.getInputPorts():
                incoming = port.getIncoming()
                if incoming is not None:
                    src_block = incoming.source.block
                    if src_block not in parents:
                        parents.add(src_block)
                        q.append(src_block)
        return parents

    def fold(self):
        to_fold = []

        for block in self.cbd.getBlocks():
            if block in self.visited:
                continue

            const_value = self.fold_block(block)
            if const_value is not None:
                to_fold.append((block, const_value))

        to_remove = set()
        for block in self.folded:
            prev_blocks = self.all_prev_blocks(block)
            to_remove.update(prev_blocks)

        for block in to_remove:
            self.cbd.removeBlock(block)
            for port in block.getInputPorts():
                self.cbd.removeInputPort(port)

        to_update = self.folded - to_remove

        for block, const_value in to_fold:
            if block not in to_update:
                continue

            const_block = ConstantBlock(f"{block.getBlockName()}_folded", value=const_value)
            self.cbd.removeBlock(block)
            self.cbd.addBlock(const_block)

            # remove inputs
            for port in block.getInputPorts():
                self.cbd.removeInputPort(port)

            # update outputs
            for port in block.getOutputPorts():
                for outgoing in port.getOutgoing():
                    target_port = outgoing.target
                    self.cbd.removeConnection(
                        target_port.block,
                        input_port_name=target_port.name
                    )
                    self.cbd.addConnection(
                        const_block,
                        target_port.block,
                        output_port_name="OUT1",
                        input_port_name=target_port.name
                    )

        return self.cbd

    def fold_block(self, block: BaseBlock) -> Optional[int]:
        self.visited.add(block)
        func = getattr(self, "fold_" + type(block).__name__.replace("Block", "").lower(), None)
        if func:
            val = func(block)
            if val is not None:
                self.folded.add(block)
            return val
        return None

    def fold_adder(self, block: AdderBlock):
        total = 0
        for port in block.getInputPorts():
            incoming = port.getIncoming()
            if incoming is None:
                return None
            src_block = incoming.source.block
            const_value = self.fold_block(src_block)
            if const_value is None:
                return None
            total += const_value
        return total

    def fold_product(self, block: ProductBlock):
        result = 1
        for port in block.getInputPorts():
            incoming = port.getIncoming()
            if incoming is None:
                return None
            src_block = incoming.source.block
            const_value = self.fold_block(src_block)
            if const_value is None:
                return None
            result *= const_value
        return result

    def fold_negator(self, block: NegatorBlock):
        port: Port = block.getInputPortByName("IN1")
        incoming = port.getIncoming()
        if incoming is None:
            return None
        src_block = incoming.source.block
        const_value = self.fold_block(src_block)
        if const_value is None:
            return None
        return -const_value

    def fold_generic(self, block: GenericBlock):
        port = block.getInputPortByName("IN1")
        incoming = port.getIncoming()
        if incoming is None:
            return None
        src_block = incoming.source.block
        const_value = self.fold_block(src_block)
        if const_value is None:
            return None
        func = getattr(math, block.getBlockOperator(), None)
        if func is None:
            return None
        return func(const_value)

    def fold_inverter(self, block: InverterBlock):
        port: Port = block.getInputPortByName("IN1")
        incoming = port.getIncoming()
        if incoming is None:
            return None
        src_block = incoming.source.block
        const_value = self.fold_block(src_block)
        if const_value is None:
            return None
        return 1 / const_value if const_value > block._tolerance else None

    def fold_lessthan(self, block: LessThanBlock):
        port1: Port = block.getInputPortByName("IN1")
        port2: Port = block.getInputPortByName("IN2")
        incoming1 = port1.getIncoming()
        incoming2 = port2.getIncoming()
        if incoming1 is None or incoming2 is None:
            return None
        src_block1 = incoming1.source.block
        src_block2 = incoming2.source.block
        const_value1 = self.fold_block(src_block1)
        const_value2 = self.fold_block(src_block2)
        if const_value1 is None or const_value2 is None:
            return None
        return 1 if const_value1 < const_value2 else 0

    def fold_equals(self, block: EqualsBlock):
        port1: Port = block.getInputPortByName("IN1")
        port2: Port = block.getInputPortByName("IN2")
        incoming1 = port1.getIncoming()
        incoming2 = port2.getIncoming()
        if incoming1 is None or incoming2 is None:
            return None
        src_block1 = incoming1.source.block
        src_block2 = incoming2.source.block
        const_value1 = self.fold_block(src_block1)
        const_value2 = self.fold_block(src_block2)
        if const_value1 is None or const_value2 is None:
            return None
        return 1 if const_value1 == const_value2 else 0

    def fold_power(self, block: PowerBlock):
        base_port: Port = block.getInputPortByName("IN1")
        exp_port: Port = block.getInputPortByName("IN2")
        incoming_base = base_port.getIncoming()
        incoming_exp = exp_port.getIncoming()
        if incoming_base is None or incoming_exp is None:
            return None
        src_block_base = incoming_base.source.block
        src_block_exp = incoming_exp.source.block
        const_value_base = self.fold_block(src_block_base)
        const_value_exp = self.fold_block(src_block_exp)
        if const_value_base is None or const_value_exp is None:
            return None
        return const_value_base ** const_value_exp

    def fold_constant(self, block: ConstantBlock):
        return block.getValue()
