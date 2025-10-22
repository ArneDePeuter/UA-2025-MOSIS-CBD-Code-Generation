from CBD.src.pyCBD.lib.std import ConstantBlock
from CBDS.g import g
from CBDS.forwards_euler import ForwardsEuler
from CBDS.backwards_euler import BackwardsEuler
from CBDS.clock import Clock
from pyCBD.Core import CBD
from CBDTranspiler.utils import py_simulate, c_simulate


class ForwardExperiment(CBD):
    def __init__(self, t0, delta_t):
        super().__init__("ForwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", t0, delta_t))
        self.addBlock(ForwardsEuler("ForwardsEuler", delta_t))
        self.addBlock(g("gIC"))
        self.addBlock(ConstantBlock("const2", value=(t0)))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "ForwardsEuler", output_port_name='g(t)', input_port_name='IN1')
        self.addConnection("const2", "gIC", output_port_name='OUT1', input_port_name='t')
        self.addConnection("gIC", "ForwardsEuler", output_port_name='g(t)', input_port_name='IC')


class BackwardExperiment(CBD):
    def __init__(self, t0, delta_t):
        super().__init__("BackwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", t0, delta_t))
        self.addBlock(BackwardsEuler("BackwardsEuler", delta_t))
        self.addBlock(g("gIC"))
        self.addBlock(ConstantBlock("const2", value=(t0)))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "BackwardsEuler", output_port_name='g(t)', input_port_name='IN1')
        self.addConnection("const2", "gIC", output_port_name='OUT1', input_port_name='t')
        self.addConnection("gIC", "BackwardsEuler", output_port_name='g(t)', input_port_name='IC')


if __name__ == "__main__":
    t0 = 0
    tn = 100

    for ExperimentType in [ForwardExperiment, BackwardExperiment]:
        for delta_t in [0.1, 0.01, 0.001]:
            times = int((tn - t0) // delta_t)
            csv_suffix = f"_dt{delta_t}".replace(".", "_")
            forward = ExperimentType(t0, delta_t)
            c_simulate(forward, times=times, csv_suffix=csv_suffix)
            py_simulate(forward, times=times, csv_suffix=csv_suffix)
