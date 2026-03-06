from __future__ import annotations

from collections import deque

from models.schemas import EdgeDefinition, NodeDefinition


class CycleDetectedError(Exception):
    """Raised when the workflow graph contains a cycle."""


def build_adjacency(
    nodes: list[NodeDefinition], edges: list[EdgeDefinition]
) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Build an adjacency list and in-degree map from nodes and edges.

    Args:
        nodes: All node definitions in the workflow.
        edges: All edge definitions connecting nodes.

    Returns:
        A tuple of (adjacency dict, in-degree dict) where
        adjacency maps each node ID to its downstream node IDs
        and in-degree counts incoming edges per node.
    """
    adjacency: dict[str, list[str]] = {n.id: [] for n in nodes}
    in_degree: dict[str, int] = {n.id: 0 for n in nodes}

    seen_edges: set[tuple[str, str]] = set()
    for edge in edges:
        pair = (edge.source_node_id, edge.target_node_id)
        if pair in seen_edges:
            continue
        seen_edges.add(pair)
        adjacency[edge.source_node_id].append(edge.target_node_id)
        in_degree[edge.target_node_id] += 1

    return adjacency, in_degree


def topological_sort(
    nodes: list[NodeDefinition], edges: list[EdgeDefinition]
) -> list[str]:
    """Return node IDs in topological execution order using Kahn's algorithm.

    Args:
        nodes: All node definitions in the workflow.
        edges: All edge definitions connecting nodes.

    Returns:
        List of node IDs sorted so that every node appears
        after all of its upstream dependencies.

    Raises:
        CycleDetectedError: If the graph contains a cycle and
            cannot be topologically sorted.
    """
    adjacency, in_degree = build_adjacency(nodes, edges)
    queue = deque(
        node_id for node_id, deg in in_degree.items() if deg == 0
    )
    sorted_ids: list[str] = []

    while queue:
        current = queue.popleft()
        sorted_ids.append(current)
        for neighbor in adjacency[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    all_nodes_processed = len(sorted_ids) == len(nodes)
    if not all_nodes_processed:
        raise CycleDetectedError(
            "Workflow contains a cycle and cannot be executed"
        )

    return sorted_ids
