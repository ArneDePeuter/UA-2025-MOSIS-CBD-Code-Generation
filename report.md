# Part 1: CBD to C Code Generation (Transpilation)

## Implementation

We implemented a base transpiler class, which takes in a directory of templates.
This transpiler class generates code based on the template in `model.j2`. A basic context gets passed with the schedules etc..

Then we implemented a `CTranspiler` subclass, which extends the base transpiler to add C-specific functionality.

Then we implemented a graphbuilder to create dependency graphs for the CBD models, depending on each timestep.
Currently a Transpiler only has 2 dependency graph, at timestep 0 and timestep > 0.

Then we implemented Tarjan's algorithm for strongly connected component detection, which is used for topological sorting and algebraic loop detection.

In hindsight, we may have overengineered this part of the assignment, but it made architectural sense to me at the time.

The builder successfully generates the graph. For strongly connected component (SCC) detection, We implemented Tarjan's algorithm, which returns a list of SCCs. This function is then used for topological sorting and detecting algebraic loops.

## Testing and Validation

We used Draw.io to design the diagrams, converting them to Python classes using the `DrawioConvert` library.
We implemented a function to generate a CSV file from the Python simulation results. To test, We executed the C simulation and generated a CSV file from that as well. Another function compares these CSV files by verifying matching headers and checking whether corresponding values fall within a given tolerance.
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

We implemented the **Forward Euler** and **Backward Euler** CBD blocks. We then created a dedicated block for the function **g**, followed by a CBD block for the **experiment setup**.

For timing, We designed a **custom Clock** block using draw.io. During template generation, We observed a clock embedded inside the state; We removed it as **redundant**. Timing should have a single source of truth, and all behavior should be **encapsulated within CBD blocks**.

After executing the simulation We got following results (using the c simulator):

| Experiment         |   Delta t |   Result |       Error |
|:-------------------|----------:|---------:|------------:|
| BackwardExperiment |     0.001 |  3.21258 | 8.6896e-05  |
| BackwardExperiment |     0.01  |  3.21336 | 0.000870896 |
| BackwardExperiment |     0.1   |  3.22123 | 0.0087359   |
| ForwardExperiment  |     0.001 |  3.21214 | 0.000348104 |
| ForwardExperiment  |     0.01  |  3.20902 | 0.0034731   |
| ForwardExperiment  |     0.1   |  3.17812 | 0.0343761   |

Indicating that **Backward Euler** is slightly more accurate than **Forward Euler**, especially at larger time steps.
And obviously that smaller time steps yield more accurate results for both methods.

For extra context this was the output using the python simulator:

| Experiment         |   Delta t |   Result |       Error |
|:-------------------|----------:|---------:|------------:|
| BackwardExperiment |     0.001 |  3.21258 | 8.70778e-05 |
| BackwardExperiment |     0.01  |  3.21336 | 0.000871029 |
| BackwardExperiment |     0.1   |  3.22123 | 0.0087355   |
| ForwardExperiment  |     0.001 |  3.21237 | 0.00012553  |
| ForwardExperiment  |     0.01  |  3.21124 | 0.00125503  |
| ForwardExperiment  |     0.1   |  3.19997 | 0.0125234   |

Indicating also that the C simulator is more precise.

# Part 3: Latex generation

For this we generated A LatexTranspiler, and created 3 templates:
`CT-CBD`, `DT-CBD`, and `DT-CBD-SORTED`.

We generated all the .tex files that were requested, you can find them in the `latex_files` directory.