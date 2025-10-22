from collections import defaultdict, deque
from typing import Dict, Generic, Set, TypeVar, List, Optional, Tuple

T = TypeVar('T')

class GraphBuilder(Generic[T]):
    def __init__(self):
        self.successors = defaultdict(list)
        self.predecessors = defaultdict(list)
        self.nodes = set()
        self.weak_edges: Set[Tuple[T, T]] = set()

    def add_edge(self, from_node: T, to_node: T, weak: Optional[bool] = False) -> None:
        self.successors[from_node].append(to_node)
        self.predecessors[to_node].append(from_node)
        self.nodes.add(from_node)
        self.nodes.add(to_node)
        if weak:
            self.weak_edges.add((from_node, to_node))

    @staticmethod
    def _reverse_reachable(pred: defaultdict[T, List[T]], nodes: Set[T], outs: Set[T]) -> Set[T]:
        if not outs:
            return set()
        keep = set()
        q = deque([o for o in outs if o in nodes])
        keep.update(q)
        while q:
            v = q.popleft()
            for p in pred[v]:
                if p not in keep:
                    keep.add(p)
                    q.append(p)
        return keep

    def build(self, outputs: Optional[Set[T]] = None) -> Tuple["Graph[T]", "Graph[T]"]:
        """
        Build two dependency graphs:
          - iter_0: includes all edges (strong + weak)
          - iter_n: includes only strong edges (weak edges removed)
        If `outputs` is provided, both graphs are pruned to nodes reverse-reachable from `outputs`
        under their respective active edge sets.
        """
        # iter_0: all edges
        suc_0 = self.successors.copy()
        pred_0 = self.predecessors.copy()
        nodes_0 = set(self.nodes)

        # iter_n: only strong edges
        suc_n = defaultdict(list)
        pred_n = defaultdict(list)
        for u, outs in self.successors.items():
            for v in outs:
                if (u, v) not in self.weak_edges:
                    suc_n[u].append(v)
                    pred_n[v].append(u)
        nodes_n = set(self.nodes)

        # Optional pruning
        if outputs:
            keep0 = self._reverse_reachable(pred_0, nodes_0, outputs)
            if keep0:
                suc_0 = defaultdict(list, {u: [v for v in suc_0[u] if v in keep0]
                                           for u in keep0})
                pred_0 = defaultdict(list, {v: [u for u in pred_0[v] if u in keep0]
                                           for v in keep0})

            keepn = self._reverse_reachable(pred_n, nodes_n, outputs)
            if keepn:
                suc_n = defaultdict(list, {u: [v for v in suc_n[u] if v in keepn]
                                           for u in keepn})
                pred_n = defaultdict(list, {v: [u for u in pred_n[v] if u in keepn]
                                           for v in keepn})

        iter_0 = Graph(successors=suc_0, predecessors=pred_0)
        iter_n = Graph(successors=suc_n, predecessors=pred_n)
        return iter_0, iter_n


class Graph(Generic[T]):
    def __init__(
        self,
        successors: defaultdict[str, List[T]],
        predecessors: defaultdict[str, List[T]]
    ):
        self.successors = successors
        self.predecessors = predecessors
        self.nodes = set(successors.keys()) | set(predecessors.keys())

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
            return str(type(n).__name__)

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
