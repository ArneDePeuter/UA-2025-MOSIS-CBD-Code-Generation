from CBDS.counter import Counter
from CBDTranspiler.transpilers.Latex import LatexTranspiler, CBDType

cdb = Counter("counter")
transpiler = LatexTranspiler(cdb, CBDType.CT)
transpiler.generate("./latex_files/counter_ct.tex")