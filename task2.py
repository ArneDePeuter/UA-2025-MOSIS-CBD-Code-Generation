from CBD.src.pyCBD.lib.std import ConstantBlock
from CBDS.g import g
from CBDS.forwards_euler import ForwardsEuler
from CBDS.backwards_euler import BackwardsEuler
from CBDS.clock import Clock
from pyCBD.Core import CBD
from CBDTranspiler.utils import c_simulate, c_generate
import pandas as pd


class ForwardExperiment(CBD):
    def __init__(self, t0, delta_t):
        super().__init__("ForwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", t0, delta_t))
        self.addBlock(ForwardsEuler("ForwardsEuler", delta_t))
        self.addBlock(ConstantBlock("zero", value=0))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "ForwardsEuler", output_port_name='g(t)', input_port_name='IN1')
        self.addConnection("zero", "ForwardsEuler", output_port_name='OUT1', input_port_name='IC')


class BackwardExperiment(CBD):
    def __init__(self, t0, delta_t):
        super().__init__("BackwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", t0, delta_t))
        self.addBlock(BackwardsEuler("BackwardsEuler", delta_t))
        self.addBlock(ConstantBlock("zero", value=0))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "BackwardsEuler", output_port_name='g(t)', input_port_name='IN1')
        self.addConnection("zero", "BackwardsEuler", output_port_name='OUT1', input_port_name='IC')


if __name__ == "__main__":
    t0 = 0
    tn = 100
    expected = 3.212492104

    mp = {ForwardExperiment: 'ForwardsEuler', BackwardExperiment: 'BackwardsEuler'}
    results = []

    for ExperimentType in [ForwardExperiment, BackwardExperiment]:
        for delta_t in [0.1, 0.01, 0.001]:
            times = int((tn - t0) // delta_t)
            suffix = f"_dt{delta_t}".replace(".", "_")
            cbd = ExperimentType(t0, delta_t)
            c_file = c_generate(cbd, suffix=suffix)
            csv_file = c_simulate(cbd, times=times, csv_suffix=suffix, c_file=c_file)

            df = pd.read_csv(csv_file)
            column = f"{mp[ExperimentType]}.sum_OUT1"
            result = df[column].iloc[-1]
            error = abs(result - expected)

            results.append({
                "Experiment": ExperimentType.__name__,
                "Delta t": delta_t,
                "Result": result,
                "Error": error
            })

    result_table = pd.DataFrame(results)

    pd.set_option("display.float_format", "{:,.6f}".format)
    result_table = result_table.sort_values(["Experiment", "Delta t"]).reset_index(drop=True)

    # Optional: print a nice-looking table
    print(result_table.to_markdown(index=False))

