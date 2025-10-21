from collections import defaultdict, deque
from typing import Dict, Generic, Set, TypeVar, List

from CBD.src.build.lib.pyCBD.Core import BaseBlock

T = TypeVar('T', bound=BaseBlock)

class Graph(Generic[T]):
    def __init__(self):
        self.successors = defaultdict(list)
        self.predecessors = defaultdict(list)
        self.nodes = set()

    def add_edge(self, from_node: T, to_node: T):
        self.successors[from_node].append(to_node)
        self.predecessors[to_node].append(from_node)
        self.add_node(from_node)
        self.add_node(to_node)

    def add_node(self, node: T):
        self.nodes.add(node)

    def get_incoming_edges(self, node: T) -> List[T]:
        return self.predecessors.get(node, [])

    def get_outgoing_edges(self, node: T) -> List[T]:
        return self.successors.get(node, [])
    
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

            for w in self.get_outgoing_edges(v):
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
            for w in self.get_outgoing_edges(v):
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
        
        Args:
            dep_graph: The dependency graph
        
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
                if v in self.get_outgoing_edges(v):
                    loops.append(comp)
        return loops
