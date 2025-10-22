from CBDTranspiler.utils import compare_csv_output, c_simulate, py_simulate
from CBDS.two_constants_added_together import TwoConstantsAddedTogether
from CBDS.counter import Counter

for cbd_type in [TwoConstantsAddedTogether, Counter]:
    success = compare_csv_output(
        c_simulate(cbd_type(cbd_type.__name__), 5),
        py_simulate(cbd_type(cbd_type.__name__), 5)
    )
    print(f"Comparison for {cbd_type.__name__}: {'Success' if success else 'Failure'}")
