# Assignment 2: CBD

Authors: Arne De Peuter, Patryk Pilichowski

---


`uv` was used as a python package manger. To run any of the scripts run: `uv run <filename>`

For example `uv run task1.py`

---
# Part 1: CBD to C Code Generation (Transpilation)

## Implementation

We implemented a base transpiler class, which takes in a directory of templates.
This transpiler class generates code based on the template in `model.j2`. A basic context gets passed with the schedules etc..

Then we implemented a `CTranspiler` subclass, which extends the base transpiler to add C-specific functionality.

Then we implemented a graphbuilder to create dependency graphs for the CBD models, depending on each timestep.
Currently a Transpiler only has 2 dependency graph, at timestep 0 and timestep > 0.

Then we implemented Tarjan's algorithm for strongly connected component detection, which is used for topological sorting and algebraic loop detection.

For debug purpose the dependency graph also has a `to_dot` function.

In hindsight, we may have overengineered this part of the assignment, but it made architectural sense to me at the time.

## Testing and Validation

We used Draw.io to design the diagrams. All drawn diagrams can be found in the `CBDS/diagrams` directory.

Then we converted them to Python classes using the `DrawioConvert` library. We put every single generated class in the
`CBDS` directory and handled that directory as a "python library" for all drawn CBDS.

Then we created utility functions to run the simulation: 
 - `py_simulate`: simulate a given CBD and output in a csv file
 - `c_generate`: generate a .c file given a cbd file
- `c_simulate`: execute a cbd or given .c file and output a csv file

Then we created another function that compares CSV files by verifying matching headers and checking whether corresponding values fall within a given tolerance.

The generated C code can be found in the `c_scripts` directory, and the resulting CSV files are stored in the `simulation_results` directory.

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

**For adding the two constants and the counter, their output were the same in both Python and C simulations. The only difference is precision, one has leading zeros while the other does not, but the values are "equal".**

---

# Part 2: Integration Methods

### Forwards euler

![forwards](./images/forwards.png)

This is our forwardseuler implementation. The idea is the following.
At each timestep we need the current function value multiplied by the delta t.
Only at the first timestep we want to ignore it, because this would be too much.
To ignore it we added a delay block, at t=0 it multiplies the surface area by 0, thus ignoring it.
At all other t's it multiplies it by one thus acknowledging it. We sum all the surfaces by using a delayblock as memory.

### Backwards euler

![backwards](./images/backwards.png)

This is our backwardseuler implementation. At each timestep we need the previous input value.
So we delay the input. Then accumulate all surface areas the same as before.

### G

![g](./images/g.png)

### Clock

For timing, We designed a **custom Clock** block using draw.io. During template generation, We observed a clock embedded inside the state; We removed it as **redundant**. Timing should have a single source of truth, and all behavior should be **encapsulated within CBD blocks**.

This is our clock implementation:
![clock](images/clock.png)

### Update python CBDS

Then we updated the python CBDS, so that forwards and backwards euler take in a delta T when initialised.
And the clock takes in a delta t and also an initial time.

### Experiments

Finally our experiment setup looks like this.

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

---
# Part 3: Latex generation

For this we generated A LatexTranspiler, and created 3 templates:
`CT-CBD`, `DT-CBD`, and `DT-CBD-SORTED`.

We generated all the .tex files that were requested, you can find them in the `latex_files` directory.

---
# Part 4: Additional tasks

## Task 2: Constant Folding Optimization

To implement this we created a constant folder class. Instead of folding during genertion our constant folder takes in a CBD and folds the CBD.

This is an example before folding:

![before fold](./images/before_fold.png)

And after folding:

![after fold](./images/after_fold.png)

# Task 3: Initialization vs. Iteration Code Separation (5%)

This was already done in part1.