from CBDS.counter import Counter
from CBDTranspiler.transpilers.Latex import LatexTranspiler, CBDType
from task2 import ForwardExperiment, BackwardExperiment, ForwardsEuler, BackwardsEuler

for cbd in [
    # Counter("counter"),
    ForwardsEuler("ForwardsEuler", 0.1),
    # BackwardsEuler("BackwardsEuler", 0.1),
    # ForwardExperiment(0, 0.1),
    # BackwardExperiment(0, 0.1),
]:
    for t in [
        # CBDType.CT,
        # CBDType.DT,
        CBDType.DT_SORTED
    ]:
        transpiler = LatexTranspiler(cbd, t)
        transpiler.generate(f"./latex_files/{cbd.getBlockName()}_{t.value.lower()}.tex")
