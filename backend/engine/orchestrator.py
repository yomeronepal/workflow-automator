from __future__ import annotations

from datetime import datetime, timezone

from engine.graph import GraphResolver
from engine.sandbox import SandboxExecutor
from models.schemas import (
    EdgeDefinition,
    ExecutionStatus,
    NodeDefinition,
    NodeExecutionResult,
    NodeType,
    WorkflowResponse,
    WorkflowRunResult,
)


class WorkflowOrchestrator:
    """Coordinates end-to-end workflow execution.

    Resolves execution order via GraphResolver, runs each node
    through SandboxExecutor or trigger emission, routes data
    between nodes via edges, and applies skip semantics when
    upstream outputs are None.

    Args:
        sandbox: SandboxExecutor instance for running code nodes.
    """

    def __init__(
        self, sandbox: SandboxExecutor | None = None
    ) -> None:
        self.sandbox = sandbox or SandboxExecutor()
        self.outputs: dict[str, dict] = {}
        self.results: list[NodeExecutionResult] = []

    def _build_node_map(
        self, nodes: list[NodeDefinition]
    ) -> dict[str, NodeDefinition]:
        """Create a lookup dict from node ID to NodeDefinition.

        Args:
            nodes: List of all node definitions.

        Returns:
            Dict mapping node ID to its definition.
        """
        return {node.id: node for node in nodes}

    def _filter_stale_edges(
        self,
        edges: list[EdgeDefinition],
        node_map: dict[str, NodeDefinition],
    ) -> list[EdgeDefinition]:
        """Remove edges that reference non-existent nodes.

        Args:
            edges: All edge definitions from the workflow.
            node_map: Lookup dict of valid node IDs.

        Returns:
            List of edges where both source and target exist.
        """
        return [
            e for e in edges
            if e.source_node_id in node_map
            and e.target_node_id in node_map
        ]

    def _build_input_map(
        self, edges: list[EdgeDefinition]
    ) -> dict[str, list[EdgeDefinition]]:
        """Group edges by their target node ID.

        Args:
            edges: List of all edge definitions.

        Returns:
            Dict mapping target node ID to incoming edges.
        """
        input_map: dict[str, list[EdgeDefinition]] = {}
        for edge in edges:
            input_map.setdefault(
                edge.target_node_id, []
            ).append(edge)
        return input_map

    def _gather_inputs(
        self,
        node_id: str,
        input_map: dict[str, list[EdgeDefinition]],
    ) -> tuple[dict, bool]:
        """Collect input values for a node from upstream outputs.

        Args:
            node_id: ID of the node to gather inputs for.
            input_map: Edges grouped by target node ID.

        Returns:
            Tuple of (inputs dict, should_skip bool).
        """
        incoming = input_map.get(node_id, [])
        inputs: dict = {}

        for edge in incoming:
            source_output = self.outputs.get(
                edge.source_node_id, {}
            )
            value = source_output.get(edge.source_handle)
            if value is None:
                return {}, True
            inputs[edge.target_handle] = value

        return inputs, False

    def _execute_trigger(
        self, node: NodeDefinition
    ) -> NodeExecutionResult:
        """Execute a trigger node by emitting its payload.

        Args:
            node: The trigger node definition.

        Returns:
            NodeExecutionResult with the payload as output.
        """
        payload = node.config.get("payload", {})
        output_data = {
            handle: payload for handle in node.output_names
        }
        return NodeExecutionResult(
            node_id=node.id,
            status=ExecutionStatus.SUCCESS,
            output_data=output_data,
            duration_ms=0.0,
        )

    def _execute_node(
        self, node: NodeDefinition, inputs: dict
    ) -> NodeExecutionResult:
        """Execute a single node based on its type.

        Args:
            node: The node definition to execute.
            inputs: Gathered input values from upstream.

        Returns:
            NodeExecutionResult from trigger or sandbox.
        """
        if node.type == NodeType.TRIGGER:
            return self._execute_trigger(node)
        return self.sandbox.execute(
            python_code=node.python_code,
            inputs=inputs,
            node_id=node.id,
        )

    def _determine_overall_status(self) -> ExecutionStatus:
        """Determine overall run status from node results.

        Returns:
            ERROR if any node errored, otherwise SUCCESS.
        """
        for r in self.results:
            if r.status == ExecutionStatus.ERROR:
                return ExecutionStatus.ERROR
        return ExecutionStatus.SUCCESS

    def run(self, workflow: WorkflowResponse) -> WorkflowRunResult:
        """Execute an entire workflow end-to-end.

        Args:
            workflow: The complete workflow to execute.

        Returns:
            WorkflowRunResult with per-node outcomes.

        Raises:
            CycleDetectedError: If the workflow has a cycle.
        """
        started_at = datetime.now(timezone.utc)
        self.outputs = {}
        self.results = []

        node_map = self._build_node_map(workflow.nodes)
        valid_edges = self._filter_stale_edges(
            workflow.edges, node_map
        )

        resolver = GraphResolver(workflow.nodes, valid_edges)
        sorted_ids = resolver.sort()

        input_map = self._build_input_map(valid_edges)

        for node_id in sorted_ids:
            node = node_map[node_id]
            inputs, should_skip = self._gather_inputs(
                node_id, input_map
            )

            if should_skip:
                self.results.append(NodeExecutionResult(
                    node_id=node_id,
                    status=ExecutionStatus.SKIPPED,
                    duration_ms=0.0,
                ))
                continue

            result = self._execute_node(node, inputs)
            self.results.append(result)

            if result.output_data:
                self.outputs[node_id] = result.output_data

        return WorkflowRunResult(
            workflow_id=workflow.id,
            status=self._determine_overall_status(),
            started_at=started_at,
            completed_at=datetime.now(timezone.utc),
            node_results=self.results,
        )
