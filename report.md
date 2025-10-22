# Part 1: CBD to C Code Generation (Transpilation)

## Implementation

First, I cleaned up the template file to match my coding style, adding type hints and integrating Jinja2 for cleaner template separation. I also simplified block creation by organizing templates into a directory based on the Python class name.

By default, the context is populated with the class attributes, along with `input_ids`, `output_ids`, and `input_refs`. This makes it easy to add new blocks—you simply create a new template file corresponding to the Python class, and the system handles the rest.

I also added an option to define new target high-level languages (HLLs), such as Go or Rust.

For dependency graph creation, I implemented a `GraphBuilder` class. It supports weak edges—edges that are only needed at iteration 0, such as the initial condition of a delay block.

The `GraphBuilder` can construct two graphs: one for iteration 0 and another for iteration n > 0. The build function also includes an optional `outputs` parameter, allowing pruning of irrelevant nodes for optimization.

In hindsight, I may have overengineered this part of the assignment, but it made architectural sense to me at the time.

The builder successfully generates the graph. For strongly connected component (SCC) detection, I implemented Tarjan's algorithm, which returns a list of SCCs. This function is then used for topological sorting and detecting algebraic loops.

## Testing and Validation

I used Draw.io to design the diagrams, converting them to Python classes using the `DrawioConvert` library.
I implemented a function to generate a CSV file from the Python simulation results. To test, I executed the C simulation and generated a CSV file from that as well. Another function compares these CSV files by verifying matching headers and checking whether corresponding values fall within a given tolerance.
The diagrams are located in the `CBDS/diagrams` directory. The generated C code can be found in the `c_scripts` directory, and the resulting CSV files are stored in the `simulation_results` directory.

##### Adding two constants:

Drawio Diagram:

![](images/adding_two_constants_drawio.png)

[Generated CBD](./CBDS/two_constants_added_together.py)

[Generated C Code](./c_scripts/TwoConstantsAddedTogether.c)

The script returned this output:
```
Simulation complete: 5 iterations
C and Python simulation results match (within tolerance)!
Comparison for TwoConstantsAddedTogether: Success
```
Optionally you can validate the output csv files:

[python output](./simulation_results/TwoConstantsAddedTogetherC.csv)

[C output](./simulation_results/TwoConstantsAddedTogetherPY.csv)

##### Counter:

Drawio Diagram:

![](images/counter_drawio.png)

[Generated CBD](./CBDS/counter.py)

[Generated C Code](./c_scripts/Counter.c)

The script returned this output:
```
Simulation complete: 5 iterations
C and Python simulation results match (within tolerance)!
Comparison for Counter: Success
```
Optionally you can validate the output csv files:

[python output](./simulation_results/CounterC.csv)

[C output](./simulation_results/CounterPY.csv)

**For adding the two constants and the counter, their output were the same in both Python and C simulations. The only difference is precision, one has leading zeros while the other does not, but the values are equal.**

---

# Part 2: Integration Methods

I implemented the **Forward Euler** and **Backward Euler** CBD blocks. I then created a dedicated block for the function **g**, followed by a CBD block for the **experiment setup**.

For timing, I designed a **custom Clock** block using draw.io. During template generation, I observed a clock embedded inside the state; I removed it as **redundant**. Timing should have a single source of truth, and all behavior should be **encapsulated within CBD blocks**.

After executing the simulation I got following results:

| Experiment         |   Delta t |   Result |       Error |
|:-------------------|----------:|---------:|------------:|
| BackwardExperiment |     0.001 |  3.21259 | 9.6896e-05  |
| BackwardExperiment |     0.01  |  3.21346 | 0.000966896 |
| BackwardExperiment |     0.1   |  3.22219 | 0.0096989   |
| ForwardExperiment  |     0.001 |  3.21258 | 8.6896e-05  |
| ForwardExperiment  |     0.01  |  3.21336 | 0.000870896 |
| ForwardExperiment  |     0.1   |  3.22123 | 0.0087359   |

Indicating that **Backward Euler** is slightly more accurate than **Forward Euler**, especially at larger time steps.
And obviously that smaller time steps yield more accurate results for both methods.