from CBDS.g import g
from CBDS.forwards_euler import ForwardsEuler
from CBDS.backwards_euler import BackwardsEuler
from CBDS.clock import Clock
from pyCBD.Core import CBD
from CBDTranspiler.utils import py_simulate, c_simulate


class ForwardExperiment(CBD):
    def __init__(self, delta_t):
        super().__init__("ForwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", delta_t))
        self.addBlock(ForwardsEuler("ForwardsEuler", delta_t))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "ForwardsEuler", output_port_name='g(t)', input_port_name='IN1')


class BackwardExperiment(CBD):
    def __init__(self, delta_t):
        super().__init__("BackwardExperiment")
        self.addBlock(g("g"))
        self.addBlock(Clock("Clock", delta_t))
        self.addBlock(BackwardsEuler("BackwardsEuler", delta_t))

        self.addConnection("Clock", "g", output_port_name='t', input_port_name='t')
        self.addConnection("g", "BackwardsEuler", output_port_name='g(t)', input_port_name='IN1')


if __name__ == "__main__":
    delta_t = 0.1

    forward = ForwardExperiment(delta_t)
    c_simulate(forward, times=100)
    py_simulate(forward, times=100)


