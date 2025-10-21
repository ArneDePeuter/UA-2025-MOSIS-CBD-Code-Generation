from pyCBD.Core import CBD
import subprocess
import tempfile
from typing import Optional

from .CBD2C import CBD2C


def execute(
        cbd: CBD,
        iterations: Optional[int] = 1000,
        delta_t: Optional[float] = 1.0,
        trace_file: Optional[str] = None
) -> Optional[str]:
    """
    Convert the CBD model to C code, compile it, and execute the resulting binary.

    Args:
        cbd: The CBD model to execute.
        iterations: Optional number of iterations to run the model for.
        delta_t: Optional time step for the simulation.
        trace_file: Optional path to a trace file for output.
    """
    cbd2c = CBD2C(cbd)
    c_code = cbd2c.generate()

    with tempfile.TemporaryDirectory() as tempdir:
        c_file_path = f"{tempdir}/model.c"
        binary_path = f"{tempdir}/model_exec"

        # Write C code to temporary file
        with open(c_file_path, 'w') as c_file:
            c_file.write(c_code)

        # Compile the C code
        compile_cmd = ["gcc", c_file_path, "-o", binary_path]
        subprocess.run(compile_cmd, check=True)

        execute_cmd = [binary_path, str(iterations), str(delta_t)]

        if trace_file:
            execute_cmd.append(trace_file)

        result = subprocess.run(execute_cmd, capture_output=True, text=True, check=True)
        return result.stdout
