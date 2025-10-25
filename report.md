# Assignment 2: CBD

Authors: Arne De Peuter, Patryk Pilichowski

---

`uv` was used as the Python package manager. To run any of the scripts, execute:

```bash
uv run <filename>
```

For example:

```bash
uv run task1.py
```

---

# Part 1: CBD to C Code Generation (Transpilation)

## Implementation

We implemented a base `Transpiler` class that takes a directory of Jinja templates as input. It generates code based on the `model.j2` template, using a context containing schedules and other model data.

Next, we implemented a `CTranspiler` subclass, which extends the base transpiler to add C-specific functionality.

We also implemented a graph builder to create dependency graphs for the CBD models at each timestep. Currently, the transpiler maintains two dependency graphs: one for timestep `t = 0` and one for `t > 0`.

Tarjan's algorithm was implemented for strongly connected component detection, which supports topological sorting and algebraic loop detection. For debugging purposes, the dependency graph also provides a `to_dot` function.

In hindsight, this part may have been slightly overengineered, but it made architectural sense at the time.

## Testing and Validation

We used Draw.io to design the CBD diagrams, stored in the `CBDS/diagrams` directory. Using the `DrawioConvert` library, we converted these diagrams into Python classes and stored them in the `CBDS` directory, treating it as a lightweight CBD library.

Utility functions were created to run simulations:

* `py_simulate`: simulate a given CBD and export results as a CSV file
* `c_generate`: generate a `.c` file from a CBD file
* `c_simulate`: execute a CBD or `.c` file and export results as a CSV file

A comparison function verifies that corresponding CSV files match within a given tolerance.

Generated C code is located in `c_scripts`, and the resulting CSV files are in `simulation_results`.

#### Adding Two Constants

Draw.io Diagram:

![](images/adding_two_constants_drawio.png)

[Generated CBD](./CBDS/two_constants_added_together.py)

[Generated C Code](./c_scripts/TwoConstantsAddedTogether.c)

Output:

```
Simulation complete: 5 iterations
C and Python simulation results match (within tolerance)!
Comparison for TwoConstantsAddedTogether: Success
```

Optional CSV validation:

* [Python output](./simulation_results/TwoConstantsAddedTogetherC.csv)
* [C output](./simulation_results/TwoConstantsAddedTogetherPY.csv)

#### Counter

Draw.io Diagram:

![](images/counter_drawio.png)

[Generated CBD](./CBDS/counter.py)

[Generated C Code](./c_scripts/Counter.c)

Output:

```
Simulation complete: 5 iterations
C and Python simulation results match (within tolerance)!
Comparison for Counter: Success
```

Optional CSV validation:

* [Python output](./simulation_results/CounterC.csv)
* [C output](./simulation_results/CounterPY.csv)

**For both the addition and counter examples, the Python and C simulations produced identical outputs, differing only in formatting (leading zeros).**

---

# Part 2: Integration Methods

## Forward Euler

![forwards](./images/forwards.png)

This is our **Forward Euler** implementation. At each timestep, we multiply the current function value by the time increment (`delta_t`). At `t = 0`, this term is ignored using a delay block that multiplies by zero. For all subsequent timesteps, the block multiplies by one, thus including the contribution. The accumulated surface areas are summed using a delay block as memory.

## Backward Euler

![backwards](./images/backwards.png)

This is our **Backward Euler** implementation. Each timestep requires the previous input value, which we obtain by delaying the input. The accumulation of surface areas is handled in the same way as in the Forward Euler implementation.

## G

![g](./images/g.png)

## Clock

We designed a custom `Clock` block in Draw.io. During template generation, we noticed that the state already contained a clock, which was redundant. Timing should have a single source of truth, encapsulated within the CBD blocks.

Clock implementation:

![clock](images/clock.png)

## Updated Python CBDs

We updated the Python CBDs so that both Forward and Backward Euler blocks accept `delta_t` during initialization. The Clock block now also takes an initial time `t0` and `delta_t`.

## Experiments

Below are the Python CBD setups for the Forward and Backward Euler experiments:

```python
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
```

### Results

Results from the C simulator:

| Experiment         |   Delta t |   Result |       Error |
|:-------------------|----------:|---------:|------------:|
| BackwardExperiment |     0.001 |  3.21258 | 8.6896e-05  |
| BackwardExperiment |     0.01  |  3.21336 | 0.000870896 |
| BackwardExperiment |     0.1   |  3.22123 | 0.0087359   |
| ForwardExperiment  |     0.001 |  3.21214 | 0.000348104 |
| ForwardExperiment  |     0.01  |  3.20902 | 0.0034731   |
| ForwardExperiment  |     0.1   |  3.17812 | 0.0343761   |

These results confirm that **Backward Euler** is more accurate than **Forward Euler**, especially for larger timesteps. As expected, smaller timesteps improve accuracy for both methods.

For reference, results from the Python simulator:

| Experiment         |   Delta t |   Result |       Error |
|:-------------------|----------:|---------:|------------:|
| BackwardExperiment |     0.001 |  3.21258 | 8.70778e-05 |
| BackwardExperiment |     0.01  |  3.21336 | 0.000871029 |
| BackwardExperiment |     0.1   |  3.22123 | 0.0087355   |
| ForwardExperiment  |     0.001 |  3.21237 | 0.00012553  |
| ForwardExperiment  |     0.01  |  3.21124 | 0.00125503  |
| ForwardExperiment  |     0.1   |  3.19997 | 0.0125234   |

This also indicates that the C simulator produces slightly more precise results.

---

# Part 3: LaTeX Generation

We implemented a `LatexTranspiler` and created three templates: `CT-CBD`, `DT-CBD`, and `DT-CBD-SORTED`. All requested `.tex` files were generated and can be found in the `latex_files` directory.

---

# Part 4: Additional Tasks

## Task 1: Signal Name Macros (5%)
We implemented macros for the signal names by expanding `C.py` and changing the C templates accordingly. 

Example of a single function before macros:
```
void cbd_step_0(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: const2 (ConstantBlock) */
    state->signals[2][state->current_idx] = 0;
    /* Block: const1 (ConstantBlock) */
    state->signals[0][state->current_idx] = 1;
    /* Block: delay (DelayBlock) */
    if (state->iteration == 0) {
        state->signals[3][state->current_idx] = state->signals[2][state->current_idx];
    } else {
        state->signals[3][state->current_idx] = state->signals[1][(state->current_idx + HISTORY_SIZE - 1) % HISTORY_SIZE];
    }
    /* Block: adder (AdderBlock) */
    state->signals[1][state->current_idx] =state->signals[0][state->current_idx] + state->signals[3][state->current_idx];

    /* Update iteration */
    state->iteration++;
}
```

After macros:
```
void cbd_step_0(CBDState* state) {
    /* Compute blocks in dependency order */
    /* Block: const1 (ConstantBlock) */
    SET(const1_OUT1, 1);
    /* Block: const2 (ConstantBlock) */
    SET(const2_OUT1, 0);
    /* Block: delay (DelayBlock) */
    if (state->iteration == 0) {
        SET(delay_OUT1, GET(const2_OUT1));
    } else {
        SET(delay_OUT1, GET_PREV(adder_OUT1));
    }
    /* Block: adder (AdderBlock) */
    SET(adder_OUT1,GET(const1_OUT1) + GET(delay_OUT1));

    /* Update iteration */
    state->iteration++;
}
```

## Task 2: Constant Folding Optimization

We implemented a constant folder class that optimizes CBDs by folding constants before code generation. Instead of folding during transpilation, the folder takes a CBD as input and folds it in place.

Example before folding:

![before fold](./images/before_fold.png)

After folding:

![after fold](./images/after_fold.png)

## Task 3: Initialization vs. Iteration Code Separation (5%)

This was already addressed in Part 1.

## Task 4: Performance Benchmarking (5%)

`task4_benchmark.py` benchmarks the C simulation and the python simulation by running each test 10 times and averaging the runtime.

It is very time draining to run the simulation for delta t = 0.001 with python 10 times, so we left it out. Also because one can still see that reducing delta t increases the speedup factor seemingly exponentially. Therefore, using C instead of python is absolutely worthwhile in terms of performance, especially if the step size is small.
![benchmark](./benchmark_results/benchmark_full.png)

|  C (secs) | Python (secs) |   delta t | speedup factor (python_runtime/c_runtime) |
|----------:|--------------:|----------:|------------------------------------------:|
| 0.0029305 |      0.108054 |      0.1  |                                   36.8722 |
| 0.0230206 |       2.86285 |      0.01 |                                    124.36 |
