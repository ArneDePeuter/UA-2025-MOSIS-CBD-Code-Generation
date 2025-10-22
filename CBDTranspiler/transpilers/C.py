from pyCBD.Core import CBD, BaseBlock, Port

from .transpiler import Transpiler


class CTranspiler(Transpiler):
    def __init__(self, cbd: CBD, max_history: int = 2):
        from CBDTranspiler.templates import C
        super().__init__(
            cbd=cbd,
            target=C.__path__[0],
            max_history=max_history
        )

        self.signal_map: dict[str, int] = {}
        self._build_signal_map()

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

    def template_ctx(self) -> dict:
        ctx = super().template_ctx()
        signal_names = sorted(self.signal_map.keys())
        header_line = "iteration," + ",".join(signal_names)
        signal_indices = [self.signal_map[name] for name in signal_names]
        num_signals = len(self.signal_map)

        ctx.update({
            "signal_names": signal_names,
            "header_line": header_line,
            "signal_indices": signal_indices,
            "num_signals": num_signals,
        })
        return ctx

    def block_ctx(self, block):
        ctx = super().block_ctx(block)

        def idx(name: str) -> int:
            return self._get_signal_index(block, name)

        def ref(name: str) -> str:
            return self._get_input_signal_ref(block, name)

        def pred_idx(input_name: str):
            port = block.getInputPortByName(input_name)
            incoming = port.getIncoming()
            if incoming is None:
                raise ValueError(f"Input port '{input_name}' of block '{block.getBlockName()}' is unconnected.")

            source_block = incoming.source.block
            source_port = incoming.source.name
            return self._get_signal_index(source_block, source_port)

        ctx.update({
            "idx": idx,
            "ref": ref,
            "get_signal_index": self._get_signal_index,
            "get_input_signal_ref": self._get_input_signal_ref,
            "pred_idx": pred_idx,
        })
        return ctx
