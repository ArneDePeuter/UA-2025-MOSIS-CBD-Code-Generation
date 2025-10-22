# Part 1: CBD to C Code Generation (Transpilation)

First of all I cleaned up the template file to my code style. Type hints, and addition of jinja2 to seperate templates cleaner

I also made it so that there is an option to add a new target HLL, for example GoLang or Rust

For creating the depencency graph i created a class GraphBuilder.
It has the additional feature that you can create weak edges. These are edges which are only needed at iteration 0: for example the IC of a delayblock.

This graphbuilder now can build 2 graphs. The graph at iteration 0, and the graph at iteration n>0. The build function also has an additional parameter outputs. 
These are relevant outputs that need to be reached, other nodes are pruned away for optimization.

Later on I think I overengineered the first step of the assignment, but this was only logical in my head that the architecture would have to look like this.

The builder does now create a graph. For SCC detection I created an function using Tarjan's algorithm. This function returns a list of SCCs.
This tarjans function is then used in the function for topological sorting and detection of algebraic loops.

## Block code generation

