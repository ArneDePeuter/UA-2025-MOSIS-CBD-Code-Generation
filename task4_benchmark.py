from task2 import BackwardExperiment, BackwardsEuler
from CBD.src.pyCBD.lib.std import ConstantBlock
from CBDS.g import g
from CBDS.clock import Clock
from pyCBD.Core import CBD
from CBDTranspiler.utils import c_simulate, c_generate, py_simulate
import pandas as pd
import matplotlib.pyplot as plt
from statistics import mean


if __name__ == "__main__":
    t0 = 0
    tn = 100
    expected = 3.212492104

    mp = {BackwardExperiment: 'BackwardsEuler'}
    results = {"C": [], "Python": [], "delta t": [], "speedup": []}

    iterations = 10

    for delta_t in [0.1, 0.01, 0.001]:
        suffix = f"_dt{delta_t}".replace(".", "_")
        c_durations = []
        py_durations = []
        for _ in range(iterations):
            times = int((tn - t0) // delta_t)
            cbd = BackwardExperiment(t0, delta_t)
            c_file = c_generate(cbd, suffix=suffix)
            c_csv_file = c_simulate(cbd, times=times, csv_suffix=suffix, c_file=c_file)
            py_csv_file = py_simulate(cbd, times=times, csv_suffix=suffix)

            c_duration = pd.read_csv(c_csv_file)["benchmark_clock"].iloc[-1]
            py_duration = pd.read_csv(py_csv_file)["benchmark_clock"].iloc[-1]

            c_durations.append(c_duration)
            py_durations.append(py_duration)

        c_duration_mean = mean(c_durations)
        py_duration_mean = mean(py_durations)

        results["C"].append(c_duration_mean)
        results["Python"].append(py_duration_mean)
        results["delta t"].append(delta_t)
        results["speedup"].append(py_duration_mean/c_duration_mean)

        plt.title(f"Avg. duration of BEuler method (each test ran {iterations}x)")
        plt.bar(height=[c_duration_mean, py_duration_mean], x=["C duration", "Python duration"], color=["red", "blue"])
        plt.savefig(f'./benchmark_results/benchmark{suffix}.png')
        plt.close()

    plt.title(f"Avg. duration of BEuler method (each test ran {iterations}x)")
    height = []
    labels = []
    colors = []

    for dt, c, p in zip(results["delta t"], results["C"], results["Python"]):
        height.extend([c, p])
        labels.extend([f"C ({dt})", f"Python ({dt})"])
        colors.extend(["red", "blue"])

    plt.bar(height=height,
            x=labels,
            color=colors)
    plt.savefig(f'./benchmark_results/benchmark_full.png')

    result_table = pd.DataFrame(results)

    pd.set_option("display.float_format", "{:,.6f}".format)

    # Optional: print a nice-looking table
    print(result_table.to_markdown(index=False))




