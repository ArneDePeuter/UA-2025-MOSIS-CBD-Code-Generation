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
        
        self.graph_iter_0, self.graph_iter_n = self._build_dependency_graph()
        self.schedule_0 = self.graph_iter_0.topological_sort()
        self.schedule_n = self.graph_iter_n.topological_sort()

        self._env = Environment(
            loader=FileSystemLoader(str(target)),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )
    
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

    @staticmethod
    def get_components(schedule: list[list[BaseBlock]]) -> list[list[BaseBlock]]:
        components = []
        for comp in schedule:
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
        return components

    def template_ctx(self) -> dict:
        components_n = self.get_components(self.schedule_n)
        components_0 = self.get_components(self.schedule_0)

        render_block = self._generate_block_computation
        model_name = self.cbd.getBlockName()
        history_size = self.max_history

        return {
            "blocks": [block for block in self.cbd.getBlocks() if not isinstance(block, CBD) and isinstance(block, BaseBlock)],
            "schedule_0": components_0,
            "schedule_n": components_n,
            "render_block": render_block,
            "model_name": model_name,
            "history_size": history_size,
        }
    
    def generate(self, output_file=None):
        """
        Generate C code for the CBD model.
        
        Args:
            output_file: Path to write C file to (None = return as string)
            
        Returns:
            Generated C code as string
        """
        tpl = self._env.get_template("model.j2")
        code = tpl.render(**self.template_ctx())

        if output_file:
            with open(output_file, 'w') as f:
                f.write(code)
        
        return code

    def block_ctx(self, block):
        return {
            "block": block
        }

    def _generate_block_computation(self, block: BaseBlock):
        ctx = self.block_ctx(block)

        try:
            tpl_name = f"blocks/{type(block).__name__}.j2"
            tpl = self._env.get_template(tpl_name)
        except TemplateNotFound:
            tpl = self._env.get_template("blocks/DefaultBlock.j2")

        return tpl.render(**ctx)
