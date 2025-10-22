from pyCBD.Core import CBD

from .transpiler import Transpiler

class CBD2C(Transpiler):
    def __init__(self, cbd: CBD, max_history: int = 2):
        from CBDTranspiler.templates import C
        super().__init__(
            cbd=cbd,
            target=C.__path__[0],
            max_history=max_history
        )
