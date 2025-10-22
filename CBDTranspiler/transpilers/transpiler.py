from pyCBD.Core import CBD, BaseBlock, Port
from pyCBD.lib.std import *
from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateNotFound
from pathlib import Path
from typing import Union, Tuple

from CBDTranspiler.graph import Graph, GraphBuilder

class Transpiler:
    """
    Converts a CBD model to a target HLL

    Args:
        cbd: The CBD model to convert (will be flattened)
        max_history: Maximum history size needed (default 2 for DelayBlock)
    """
    
    def __init__(self, cbd: CBD, target: Union[str, Path], max_history: int = 2):
        self.cbd = cbd.flattened()
        self.max_history = max_history
        
        self.signal_map: dict[str, int] = {}
        self._build_signal_map()
        
        self.graph_iter_0, self.graph_iter_n = self._build_dependency_graph()
        self.schedule = self.graph_iter_0.topological_sort()
        self.algebraic_loops = self.graph_iter_0.detect_algebraic_loops()

        self._env = Environment(
            loader=FileSystemLoader(str(target)),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )
    
    def _build_signal_map(self):
        """Build mapping from signals to array indices."""
        blocks: list[BaseBlock] = [
            block for block in self.cbd.getBlocks()
            if not isinstance(block, CBD)
        ]
        idx = 0
        for block in blocks:
            output_ports: list[Port] = block.getOutputPorts()
            for port in output_ports:
                signal_name = f"{block.getBlockName()}_{port.name}"
                self.signal_map[signal_name] = idx
                idx += 1
    
    def _build_dependency_graph(self) -> Tuple[Graph[BaseBlock], Graph[BaseBlock]]:
        """
        Build a dependency graph for the flattened CBD model.
        
        The dependency graph should represent which blocks depend on which other blocks.
        
        Returns:
            A dependency graph structure (you decide the representation).
            Examples: adjacency list (dict), adjacency matrix, graph object, etc.
        """
        builder = GraphBuilder[BaseBlock]()

        blocks: list[BaseBlock] = self.cbd.flattened().getBlocks()
        for block in blocks:
            if isinstance(block, DelayBlock):
                ic_block = block.getInputPortByName("IC").getIncoming().source.block
                builder.add_edge(ic_block, block, weak=True)
                continue
            input_ports: list[Port] = block.getInputPorts()
            for input_port in input_ports:
                incoming = input_port.getIncoming()
                if incoming is not None:
                    source_block = incoming.source.block
                    builder.add_edge(source_block, block)

        return builder.build()

    def _get_signal_index(self, block, port_name):
        """Get the array index for a block's output port."""
        signal_name = f"{block.getBlockName()}_{port_name}"
        return self.signal_map.get(signal_name, 0)
    
    def _get_input_signal_ref(self, block, input_port_name):
        """Get the C code reference to an input signal (using array indices)."""
        port = block.getInputPortByName(input_port_name)
        incoming = port.getIncoming()
        if incoming is None:
            return "0.0"  # Unconnected input
        
        source_block = incoming.source.block
        source_port = incoming.source.name
        source_idx = self._get_signal_index(source_block, source_port)
        return f"state->signals[{source_idx}][state->current_idx]"
    
    def generate(self, output_file=None):
        """
        Generate C code for the CBD model.
        
        Args:
            output_file: Path to write C file to (None = return as string)
            
        Returns:
            Generated C code as string
        """
        code = "\n\n".join([
            self._generate_header(),
            self._generate_state_struct(),
            self._generate_init_function(),
            self._generate_step_function(),
            self._generate_main_function(),
        ])
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(code)
        
        return code
    
    def _generate_header(self) -> str:
        tpl = self._env.get_template("header.c.j2")
        return tpl.render(
            model_name=self.cbd.getBlockName(),
            history_size=self.max_history,
            num_signals=len(self.signal_map),
        )
    
    def _generate_state_struct(self):
        tpl = self._env.get_template("state_struct.c.j2")
        return tpl.render()

    def _generate_init_function(self):
        tpl = self._env.get_template("init_function.c.j2")
        return tpl.render()
    
    def _generate_step_function(self):
        components = []
        for comp in self.schedule:
            items = []
            for blk in comp:
                if isinstance(blk, BaseBlock) and not isinstance(blk, CBD):
                    items.append({
                        "name": blk.getBlockName(),
                        "type": blk.getBlockType(),
                        "obj": blk
                    })
            if items:
                components.append(items)

        tpl = self._env.get_template("step_function.c.j2")

        return tpl.render(components=components, render_block=self._generate_block_computation)
    
    def _generate_block_computation(self, block):
        block_type = block.getBlockType()
        block_name = block.getBlockName()
        out_idx = self._get_signal_index(block, "OUT1")

        # Helper exposed to templates
        def input_ref(port_name: str) -> str:
            return self._get_input_signal_ref(block, port_name)

        ctx = {
            "block_type": block_type,
            "block_name": block_name,
            "out_idx": out_idx,
            "input_ref": input_ref,
        }

        if isinstance(block, ConstantBlock):
            ctx["value"] = block.getValue()
            tpl_name = "blocks/ConstantBlock.c.j2"
        elif isinstance(block, AdderBlock):
            n = block.getNumberOfInputs()
            ctx["inputs"] = [f"IN{i}" for i in range(1, n + 1)]
            tpl_name = "blocks/AdderBlock.c.j2"
        elif isinstance(block, ProductBlock):
            n = block.getNumberOfInputs()
            ctx["inputs"] = [f"IN{i}" for i in range(1, n + 1)]
            tpl_name = "blocks/ProductBlock.c.j2"
        elif isinstance(block, NegatorBlock):
            ctx["in1"] = self._get_input_signal_ref(block, "IN1")
            tpl_name = "blocks/NegatorBlock.c.j2"
        elif isinstance(block, InverterBlock):
            ctx["tolerance"] = block._tolerance
            ctx["in1"] = self._get_input_signal_ref(block, "IN1")
            tpl_name = "blocks/InverterBlock.c.j2"
        elif isinstance(block, GenericBlock):
            pass
        elif isinstance(block, LessThanBlock):
            pass
        elif isinstance(block, EqualsBlock):
            pass
        elif isinstance(block, DelayBlock):
            ctx["ic_ref"] = self._get_input_signal_ref(block, "IC")
            in1_port = block.getPortConnectedToInput("IN1")
            ctx["in1_idx"] = (
                self._get_signal_index(in1_port.block, in1_port.name) if in1_port else 0
            )
            tpl_name = "blocks/DelayBlock.c.j2"
        else:
            tpl_name = "blocks/DEFAULT.c.j2"

        try:
            tpl = self._env.get_template(tpl_name)
        except TemplateNotFound:
            tpl = self._env.get_template("blocks/DEFAULT.c.j2")

        return tpl.render(**ctx)

    def _generate_main_function(self):
        signal_names = sorted(self.signal_map.keys(), key=lambda k: self.signal_map[k])
        header_line = "iteration,time," + ",".join(signal_names)
        signal_indices = [self.signal_map[name] for name in signal_names]

        tpl = self._env.get_template("main_function.c.j2")
        return tpl.render(
            header_line=header_line,
            signal_indices=signal_indices,
        )
