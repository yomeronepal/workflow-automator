from __future__ import annotations

from collections import deque

from models.schemas import EdgeDefinition, NodeDefinition


class CycleDetectedError(Exception):
    """Raised when the workflow graph contains a cycle."""


class GraphResolver:
    """Resolves workflow DAG execution order via topological sort.

    Takes node and edge definitions, builds an adjacency graph,
    and produces a topologically sorted execution order using
    Kahn's algorithm with cycle detection.

    Args:
        nodes: All node definitions in the workflow.
        edges: All edge definitions connecting nodes.
    """

    def __init__(
        self,
        nodes: list[NodeDefinition],
        edges: list[EdgeDefinition],
    ) -> None:
        self.nodes = nodes
        self.edges = edges
        self.adjacency: dict[str, list[str]] = {}
        self.in_degree: dict[str, int] = {}

    def _build_adjacency(self) -> None:
        """Build the adjacency list and in-degree map.

        Deduplicates edges between the same source-target pair
        to avoid double-counting in-degrees.
        """
        self.adjacency = {n.id: [] for n in self.nodes}
        self.in_degree = {n.id: 0 for n in self.nodes}

        node_ids = set(self.adjacency.keys())
        seen: set[tuple[str, str]] = set()
        for edge in self.edges:
            if edge.source_node_id not in node_ids:
                continue
            if edge.target_node_id not in node_ids:
                continue
            pair = (edge.source_node_id, edge.target_node_id)
            if pair in seen:
                continue
            seen.add(pair)
            self.adjacency[edge.source_node_id].append(
                edge.target_node_id
            )
            self.in_degree[edge.target_node_id] += 1

    def sort(self) -> list[str]:
        """Return node IDs in topological execution order.

        Returns:
            List of node IDs sorted so every node appears
            after all upstream dependencies.

        Raises:
            CycleDetectedError: If the graph contains a cycle.
        """
        self._build_adjacency()

        queue = deque(
            nid for nid, deg in self.in_degree.items() if deg == 0
        )
        sorted_ids: list[str] = []

        while queue:
            current = queue.popleft()
            sorted_ids.append(current)
            for neighbor in self.adjacency[current]:
                self.in_degree[neighbor] -= 1
                if self.in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(sorted_ids) != len(self.nodes):
            raise CycleDetectedError(
                "Workflow contains a cycle and cannot be executed"
            )

        return sorted_ids
