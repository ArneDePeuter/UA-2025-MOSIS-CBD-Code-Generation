from pyCBD.Core import CBD, BaseBlock, Port
import re
from enum import Enum

from .transpiler import Transpiler
from CBDS.backwards_euler import BackwardsEuler
from CBDS.forwards_euler import ForwardsEuler
from CBDS.clock import Clock

class CBDType(Enum):
    CT = "CT"
    DT = "DT"
    DT_SORTED = "DT_SORTED"


class LatexTranspiler(Transpiler):
    def __init__(self, cbd: CBD, cbd_type: CBDType = CBDType.CT):
        ignore = None
        if cbd_type == CBDType.CT:
            from CBDTranspiler.templates.Latex import CT_CBD
            target = CT_CBD
            ignore = [BackwardsEuler.__name__, ForwardsEuler.__name__, Clock.__name__]
        elif cbd_type == CBDType.DT:
            from CBDTranspiler.templates.Latex import DT_CBD
            target = DT_CBD
        else:
            from CBDTranspiler.templates.Latex import DT_CBD_SORTED
            target = DT_CBD_SORTED

        super().__init__(
            cbd=cbd,
            target=target.__path__[0],
            ignore=ignore,
            create_schedules=cbd_type.value.endswith("SORTED")
        )

    @staticmethod
    def get_name(block, port_name: str) -> str:
        """Get a canonical name for a block's port."""
        return LatexTranspiler.make_safe(f"{block.getPath()}_{port_name}")

    @staticmethod
    def make_safe(s: str) -> str:
        """Make an identifier LaTeX-safe and short. Keep ASCII, map others to underscore."""
        s = re.sub(r"[^A-Za-z0-9_]+", "_", s)
        if re.match(r"^\d", s):
            s = "_" + s
        s = s.replace("_", r"\_")
        return s

    def _connected_symbol(self, block: BaseBlock, input_port_name: str) -> str:
        """
        Symbolic name for the **source** connected to this input.
        If unconnected: return '0' to represent zero input by default.
        """
        port: Port = block.getInputPortByName(input_port_name)
        incoming = port.getIncoming()
        if incoming is None:
            return "x"
        src_block = incoming.source.block
        src_port = incoming.source.name
        return self.get_name(src_block, src_port)


    def template_ctx(self) -> dict:
        ctx = super().template_ctx()
        ctx.update({
            "model_name": self.make_safe(self.cbd.getPath() or "CBD"),
        })
        return ctx

    def block_ctx(self, block: BaseBlock) -> dict:
        ctx = super().block_ctx(block)

        def out(port_name: str) -> str:
            return self.get_name(block, port_name)

        def sym(port_name: str) -> str:
            return self._connected_symbol(block, port_name)

        def param(name: str) -> str:
            return self.make_safe(f"{block.getPath()}_{name}")

        def t() -> str:
            return "t"

        def i() -> str:
            return "i"

        ctx.update({
            "out": out,
            "sym": sym,
            "param": param,
            "t": t,
            "i": i,
        })
        return ctx
