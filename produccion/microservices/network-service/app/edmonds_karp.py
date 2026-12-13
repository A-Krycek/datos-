from collections import deque
from typing import Dict, List, Set, Tuple


class EdmondsKarpFlowNetwork:
    """Red de flujo dirigida N = (V, E, c, s, t) resuelta mediante Edmonds-Karp (BFS)."""

    def __init__(self):
        self.nodes: Set[str] = set()
        self.capacity: Dict[str, Dict[str, float]] = {}
        self.flow: Dict[str, Dict[str, float]] = {}
        self.adj: Dict[str, List[str]] = {}

    def add_edge(self, u: str, v: str, cap: float) -> None:
        self.nodes.add(u)
        self.nodes.add(v)
        if u not in self.adj:
            self.adj[u] = []
            self.capacity[u] = {}
            self.flow[u] = {}
        if v not in self.adj:
            self.adj[v] = []
            self.capacity[v] = {}
            self.flow[v] = {}

        if v not in self.adj[u]:
            self.adj[u].append(v)
            self.capacity[u][v] = 0.0
            self.flow[u][v] = 0.0

        # An existing reverse residual edge may also carry real capacity.
        self.capacity[u][v] += cap

        if u not in self.adj[v]:
            self.adj[v].append(u)
            self.capacity[v][u] = 0.0
            self.flow[v][u] = 0.0

    def _bfs_augmenting_path(self, source: str, sink: str, parent: Dict[str, str]) -> float:
        visited = {node: False for node in self.nodes}
        queue = deque([source])
        visited[source] = True

        while queue:
            curr = queue.popleft()
            if curr == sink:
                break
            for neighbor in self.adj.get(curr, []):
                residual_cap = self.capacity[curr][neighbor] - self.flow[curr][neighbor]
                if not visited[neighbor] and residual_cap > 1e-9:
                    visited[neighbor] = True
                    parent[neighbor] = curr
                    queue.append(neighbor)

        if not visited[sink]:
            return 0.0

        bottleneck = float("inf")
        curr = sink
        while curr != source:
            prev = parent[curr]
            residual_cap = self.capacity[prev][curr] - self.flow[prev][curr]
            bottleneck = min(bottleneck, residual_cap)
            curr = prev
        return bottleneck

    def compute_max_flow(self, source: str, sink: str) -> Tuple[float, List[Dict]]:
        for u in self.nodes:
            for v in self.adj.get(u, []):
                self.flow[u][v] = 0.0

        max_flow = 0.0
        parent: Dict[str, str] = {}
        steps: List[Dict] = []
        step_num = 1

        while True:
            parent.clear()
            pushed_flow = self._bfs_augmenting_path(source, sink, parent)
            if pushed_flow <= 1e-9:
                break

            path = []
            curr = sink
            while curr != source:
                path.append(curr)
                curr = parent[curr]
            path.append(source)
            path.reverse()

            curr = sink
            while curr != source:
                prev = parent[curr]
                self.flow[prev][curr] += pushed_flow
                self.flow[curr][prev] -= pushed_flow
                curr = prev

            max_flow += pushed_flow
            steps.append(
                {
                    "paso": step_num,
                    "camino": " -> ".join(path),
                    "flujo_aumentado_kg": pushed_flow,
                    "flujo_acumulado_kg": max_flow,
                }
            )
            step_num += 1

        return max_flow, steps

    def compute_min_cut(self, source: str) -> Tuple[Set[str], Set[str], List[Tuple[str, str, float]]]:
        visited = set([source])
        queue = deque([source])

        while queue:
            curr = queue.popleft()
            for neighbor in self.adj.get(curr, []):
                residual_cap = self.capacity[curr][neighbor] - self.flow[curr][neighbor]
                if neighbor not in visited and residual_cap > 1e-9:
                    visited.add(neighbor)
                    queue.append(neighbor)

        set_s = visited
        set_t = self.nodes - visited
        cut_edges: List[Tuple[str, str, float]] = []
        for u in set_s:
            for v in self.adj.get(u, []):
                if v in set_t and self.capacity[u][v] > 0:
                    if abs(self.flow[u][v] - self.capacity[u][v]) < 1e-9:
                        cut_edges.append((u, v, self.capacity[u][v]))
        return set_s, set_t, cut_edges
