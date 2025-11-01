from pyCBD.Core import CBD, BaseBlock
from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateNotFound
from pathlib import Path
from typing import Union, Any

from CBDTranspiler.graph import Graph, GraphBuilder

class Transpiler:
    """
    Converts a CBD model to a target HLL

    Args:
        cbd: The CBD model to convert (will be flattened)
        max_history: Maximum history size needed (default 2 for DelayBlock)
    """
    
    def __init__(self, cbd: CBD, target: Union[str, Path], max_history: int = 2, ignore: Any = None, create_schedules: bool = True):
        if ignore is None or cbd.getBlockName() not in ignore:
            print(ignore)
            self.cbd = cbd.flattened(ignore)
        else:
            # if it is inside ignore
            # we want this cbd to be accessible through cbd.getBlocks()
            # for backward compatibility reason
            class DummyCBD(CBD):
                def __init__(dummy_self):
                    super().__init__("DummyCBD")
                    dummy_self.addBlock(cbd.clone())
            self.cbd = DummyCBD()

        self.max_history = max_history

        self._env = Environment(
            loader=FileSystemLoader(str(target)),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )

        if not create_schedules:
            self.graphs = None
            self.schedules = None
            return

        self.graph_builder = GraphBuilder(self.cbd)
        self.graphs = [self.graph_builder.build(i) for i in range(2)]
        print(self.graphs[0].to_dot())
        self.schedules = [graph.topological_sort() for graph in self.graphs]

    def template_ctx(self) -> dict:
        render_block = self._generate_block_computation
        model_name = self.cbd.getBlockName()
        history_size = self.max_history

        return {
            "blocks": [block for block in self.cbd.getBlocks()],
            "schedules": self.schedules,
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
