from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Supported node types in a workflow."""

    TRIGGER = "trigger"
    CODE = "code"


class ExecutionStatus(str, Enum):
    """Possible statuses for a node or workflow execution."""

    SUCCESS = "success"
    ERROR = "error"
    SKIPPED = "skipped"


class Position(BaseModel):
    """2D canvas position for a node."""

    x: float = 0.0
    y: float = 0.0


def generate_id() -> str:
    """Generate a unique identifier string."""
    return str(uuid4())


class NodeDefinition(BaseModel):
    """A single node in a workflow graph.

    Args:
        id: Unique node identifier.
        type: Whether this is a trigger or code node.
        label: Display name shown on the canvas.
        python_code: User-written Python code for code nodes.
        input_names: Named input handles on the left side.
        output_names: Named output handles on the right side.
        position: Canvas coordinates for rendering.
        config: Extra configuration, e.g. trigger payload.
    """

    id: str = Field(default_factory=generate_id)
    type: NodeType = NodeType.CODE
    label: str = "New Node"
    python_code: str = ""
    input_names: list[str] = Field(default_factory=list)
    output_names: list[str] = Field(default_factory=lambda: ["output"])
    position: Position = Field(default_factory=Position)
    config: dict = Field(default_factory=dict)


class EdgeDefinition(BaseModel):
    """A directed connection between two node handles.

    Args:
        id: Unique edge identifier.
        source_node_id: ID of the upstream node.
        source_handle: Output handle name on the source node.
        target_node_id: ID of the downstream node.
        target_handle: Input handle name on the target node.
    """

    id: str = Field(default_factory=generate_id)
    source_node_id: str
    source_handle: str
    target_node_id: str
    target_handle: str


class WorkflowCreate(BaseModel):
    """Request body for creating or updating a workflow.

    Args:
        name: Human-readable workflow name.
        nodes: List of node definitions in the graph.
        edges: List of edge connections between nodes.
    """

    name: str = "Untitled Workflow"
    nodes: list[NodeDefinition] = Field(default_factory=list)
    edges: list[EdgeDefinition] = Field(default_factory=list)


class WorkflowResponse(WorkflowCreate):
    """Full workflow representation returned by the API.

    Args:
        id: Unique workflow identifier.
        created_at: Timestamp when the workflow was created.
        updated_at: Timestamp of the last modification.
    """

    id: str = Field(default_factory=generate_id)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class NodeExecutionResult(BaseModel):
    """Execution outcome for a single node.

    Args:
        node_id: ID of the executed node.
        status: Whether execution succeeded, failed, or was
            skipped.
        output_data: Dict of handle-name to value produced by
            the node.
        stderr: Captured standard error output, if any.
        duration_ms: Wall-clock execution time in milliseconds.
    """

    node_id: str
    status: ExecutionStatus = ExecutionStatus.SUCCESS
    output_data: dict | None = None
    stderr: str | None = None
    duration_ms: float = 0.0


class WorkflowRunResult(BaseModel):
    """Complete result of executing an entire workflow.

    Args:
        run_id: Unique identifier for this execution run.
        workflow_id: ID of the workflow that was executed.
        status: Overall run status.
        started_at: Timestamp when execution began.
        completed_at: Timestamp when execution finished.
        node_results: Per-node execution outcomes.
    """

    run_id: str = Field(default_factory=generate_id)
    workflow_id: str
    status: ExecutionStatus = ExecutionStatus.SUCCESS
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    node_results: list[NodeExecutionResult] = Field(
        default_factory=list
    )
