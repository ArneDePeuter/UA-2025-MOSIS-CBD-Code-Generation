from CBDTranspiler import CTranspiler
from pyCBD.simulator import Simulator
import subprocess
import pandas as pd
import numpy as np
import time

def c_generate(cbd, suffix=""):
    cbd_type = type(cbd)
    c_file = f"./c_scripts/{cbd_type.__name__}{suffix}.c"

    transpiler = CTranspiler(cbd)
    transpiler.generate(output_file=c_file)

    return c_file

def c_simulate(cbd, times, csv_suffix="", c_file=None):
    cbd_type = type(cbd)
    c_file = c_file or f"./c_scripts/{cbd_type.__name__}.c"
    exe_file = f"./c_scripts/{cbd_type.__name__}.out"

    # Compile the C code
    compile_command = ["gcc", c_file, "-o", exe_file, "-lm"]
    subprocess.run(compile_command, check=True)

    # Run the compiled executable
    csv_filename = f"./simulation_results/{cbd_type.__name__}C{csv_suffix}.csv"
    run_command = [exe_file, str(times), csv_filename]
    subprocess.run(run_command, check=True)

    # remove exe file
    subprocess.run(["rm", exe_file], check=True)

    return csv_filename

def py_simulate(cbd, times, csv_suffix=""):
    cbd = cbd.flattened()
    sim = Simulator(cbd)
    time_start = time.process_time()
    sim.run(times)
    time_end = time.process_time()
    cpu_duration = time_end - time_start
    csv = {}
    for block in cbd.getBlocks():
        for port_name in block.getOutputPortNames():
            csv[f"{block.getBlockName()}_{port_name}"] = [signal.value for signal in block.getSignalHistory(port_name)]
    csv["iteration"] = [i+1 for i in range(times)]
    csv["benchmark_clock"] = [cpu_duration for _ in range(times)]
    for key in list(csv.keys()):
        if key.startswith("clock"):
            del csv[key]

    # order properly, first iteration then rest ordered alphabetically
    ordered_keys = ["iteration", "benchmark_clock"] + sorted(k for k in csv.keys() if k not in ["iteration", "benchmark_clock", "time"])
    csv = {k: csv[k] for k in ordered_keys}
    # print results as csv
    lines = [",".join(csv.keys())]
    for i in range(times):
        lines.append(",".join(str(csv[key][i]) if i < len(csv[key]) else "NULL" for key in csv.keys()))

    csv_filename = f"./simulation_results/{type(cbd).__name__}PY{csv_suffix}.csv"
    with open(csv_filename, "w") as f:
        f.write("\n".join(lines))

    return csv_filename

def compare_csv_output(c_filename, py_filename, tol=1e-9):
    """
    This function was AI generated to compare two CSV files containing simulation results.
    """
    c_df = pd.read_csv(c_filename)
    py_df = pd.read_csv(py_filename)
    del py_df["benchmark_clock"]
    del c_df["benchmark_clock"]

    # Align columns (ignore order)
    c_df = c_df.sort_index(axis=1).reset_index(drop=True)
    py_df = py_df.sort_index(axis=1).reset_index(drop=True)

    # Convert everything to numeric, coercing errors to NaN
    c_num = c_df.apply(pd.to_numeric, errors="coerce")
    py_num = py_df.apply(pd.to_numeric, errors="coerce")

    # Ensure same shape
    if c_num.shape != py_num.shape:
        print(f"Different shapes: {c_num.shape} vs {py_num.shape}")
        return False

    # Compute absolute difference
    diff = (c_num - py_num).abs()

    # Handle NaNs: treat both NaN as equal
    both_nan = c_num.isna() & py_num.isna()
    diff[both_nan] = 0

    # Check if all values are within tolerance
    if (diff.fillna(np.inf) <= tol).all().all():
        print("C and Python simulation results match (within tolerance)!")
        return True
    else:
        print("C and Python simulation results differ!")
        print(diff[diff > tol].dropna(how="all"))
        return False