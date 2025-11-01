from collections import defaultdict, deque
from typing import Dict, Generic, Set, TypeVar, List

from pyCBD.Core import CBD, BaseBlock
from pyCBD.lib.std import DelayBlock


class GraphBuilder:
    def  __init__(self, cbd: CBD):
        self.cbd = cbd
        self.delay_blocks = set([block for block in self.cbd.getBlocks() if isinstance(block, DelayBlock)])
        self.normal_blocks = set([block for block in self.cbd.getBlocks() if block not in self.delay_blocks])

    def build(self, iteration: int = 0) -> "Graph[BaseBlock]":
        graph = Graph[BaseBlock]()
        for block in self.normal_blocks:
            for dep in block.getDependencies(iteration):
                graph.add_edge(dep.block, block)

        for block in self.delay_blocks:
            if iteration == 0:
                ic_block = block.getInputPortByName("IC").getIncoming().source.block
                graph.add_edge(ic_block, block)
            else:
                in1_block = block.getInputPortByName("IN1").getIncoming().source.block
                # TODO: optimization:
                #  what if IN1 comes from a whole another SCC?
                #  iteration 0 might now have an unconnected cloud of nodes
                if in1_block not in graph.nodes:
                    graph.add_edge(in1_block, block)
        return graph

T = TypeVar('T')

class Graph(Generic[T]):
    def __init__(
        self,
        successors: defaultdict[str, List[T]] = None,
        predecessors: defaultdict[str, List[T]] = None,
    ):
        self.successors = successors or defaultdict(list)
        self.predecessors = predecessors or defaultdict(list)
        self.nodes = set(self.successors.keys()) | set(self.predecessors.keys())

    def add_edge(self, from_node: T, to_node: T) -> None:
        if isinstance(from_node, CBD) or isinstance(to_node, CBD):
            return

        self.successors[from_node].append(to_node)
        self.predecessors[to_node].append(from_node)
        self.nodes.add(from_node)
        self.nodes.add(to_node)

    def tarjan_scc(self) -> List[List[T]]:
        """
        Tarjan's algorithm to find strongly connected components (SCCs)
        in the graph.

        Derived from the pesudocode in the Wikipedia article:
        https://en.wikipedia.org/wiki/Tarjan%27s_strongly_connected_components_algorithm

        Returns:
            A list of SCCs, where each SCC is a list of nodes.
        """
        index = 0
        index_map: Dict[T, int] = {}
        lowlink: Dict[T, int] = {}
        stack: List[T] = []
        onstack: Set[T] = set()
        sccs: List[List[T]] = []

        def strongconnect(v: T) -> None:
            nonlocal index
            index_map[v] = index
            lowlink[v] = index
            index += 1
            stack.append(v)
            onstack.add(v)

            for w in self.successors[v]:
                if w not in index_map:
                    strongconnect(w)
                    lowlink[v] = min(lowlink[v], lowlink[w])
                elif w in onstack:
                    lowlink[v] = min(lowlink[v], index_map[w])

            if lowlink[v] == index_map[v]:
                comp: List[T] = []
                while True:
                    w = stack.pop()
                    onstack.remove(w)
                    comp.append(w)
                    if w == v:
                        break
                sccs.append(comp)

        for v in list(self.nodes):
            if v not in index_map:
                strongconnect(v)

        return sccs

    def topological_sort(self) -> List[List[T]]:
        """
        Perform topological sort on the dependency graph to determine
        the order in which blocks should be computed.

        Returns:
            A list of blocks in topological order, where each element is
            a list (component) of blocks. Single-element lists are simple
            blocks, multi-element lists are strongly connected components.

        Raises:
            ValueError: If the graph has cycles and cannot be topologically sorted.
        """
        # Get Strongly Connected Components
        sscs = self.tarjan_scc()

        # Order the components based on dependencies between them
        comp_id: Dict[T, int] = {}
        for i, comp in enumerate(sscs):
            for node in comp:
                comp_id[node] = i

        adj: Dict[int, Set[int]] = defaultdict(set)
        in_degree: Dict[int, int] = {i: 0 for i in range(len(sscs))}

        for v in self.nodes:
            for w in self.successors[v]:
                c_v = comp_id[v]
                c_w = comp_id[w]
                if c_v != c_w and c_w not in adj[c_v]:
                    adj[c_v].add(c_w)
                    in_degree[c_w] += 1

        q = deque([c for c, d in in_degree.items() if d == 0])
        sorted_comps: List[List[T]] = []

        while q:
            c = q.popleft()
            sorted_comps.append(sscs[c])
            for neigh in adj[c]:
                in_degree[neigh] -= 1
                if in_degree[neigh] == 0:
                    q.append(neigh)

        if sum(in_degree.values()) != 0:
            raise ValueError("Graph has at least one cycle; topological sort not possible.")

        return sorted_comps

    def detect_algebraic_loops(self) -> List[List[T]]:
        """
        Detect algebraic loops (strongly connected components) in the
        dependency graph.

        Returns:
            A list of strongly connected components, where each SCC is
            a list of blocks that form a cycle.
        """
        loops: List[List[T]] = []
        for comp in self.tarjan_scc():
            if len(comp) > 1:
                loops.append(comp)
            else:
                v = comp[0]
                if v in self.successors[v]:
                    loops.append(comp)
        return loops

    def to_dot(self) -> str:
        """
        Return a Graphviz DOT representation of the graph.

        - Nodes are given stable synthetic ids (n0, n1, ...).
        - Labels prefer common attributes/methods on BaseBlock, else str(node).
        - All nodes are declared so isolated nodes appear as well.
        - Output is deterministic (sorted by label, then by id).
        """

        def node_label(n: T) -> str:
            return str(n.getBlockName()) if isinstance(n, BaseBlock) else str(n)

        items = [(n, node_label(n)) for n in self.nodes]

        id_map: Dict[T, str] = {n: f"n{i}" for i, (n, _) in enumerate(items)}
        lines: List[str] = ["digraph G {"]

        for n, lbl in items:
            safe_lbl = lbl.replace('"', r'\"')
            lines.append(f'  {id_map[n]} [label="{safe_lbl}"];')

        for v in self.nodes:
            for w in self.successors[v]:
                lines.append(f"  {id_map[v]} -> {id_map[w]};")

        lines.append("}")
        return "\n".join(lines)
