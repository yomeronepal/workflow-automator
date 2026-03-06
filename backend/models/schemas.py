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

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "node-1",
                    "type": "trigger",
                    "label": "Start",
                    "python_code": "",
                    "input_names": [],
                    "output_names": ["data"],
                    "position": {"x": 100, "y": 200},
                    "config": {"payload": {"score": 75}},
                },
                {
                    "id": "node-2",
                    "type": "code",
                    "label": "Router",
                    "python_code": "def execute(inputs):\n    return {\"result\": inputs[\"data\"]}",
                    "input_names": ["data"],
                    "output_names": ["result"],
                    "position": {"x": 400, "y": 200},
                    "config": {},
                },
            ]
        }
    }

    id: str = Field(default_factory=generate_id, description="Unique node identifier")
    type: NodeType = Field(default=NodeType.CODE, description="Node type: trigger or code")
    label: str = Field(default="New Node", description="Display name on the canvas")
    python_code: str = Field(default="", description="User Python code with execute(inputs) function")
    input_names: list[str] = Field(default_factory=list, description="Named input handles")
    output_names: list[str] = Field(default_factory=lambda: ["output"], description="Named output handles")
    position: Position = Field(default_factory=Position, description="Canvas x/y coordinates")
    config: dict = Field(default_factory=dict, description="Extra config, e.g. trigger payload")


class EdgeDefinition(BaseModel):
    """A directed connection between two node handles.

    Args:
        id: Unique edge identifier.
        source_node_id: ID of the upstream node.
        source_handle: Output handle name on the source node.
        target_node_id: ID of the downstream node.
        target_handle: Input handle name on the target node.
    """

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "edge-1",
                    "source_node_id": "node-1",
                    "source_handle": "data",
                    "target_node_id": "node-2",
                    "target_handle": "data",
                }
            ]
        }
    }

    id: str = Field(default_factory=generate_id, description="Unique edge identifier")
    source_node_id: str = Field(description="ID of the upstream node")
    source_handle: str = Field(description="Output handle name on the source")
    target_node_id: str = Field(description="ID of the downstream node")
    target_handle: str = Field(description="Input handle name on the target")


class WorkflowCreate(BaseModel):
    """Request body for creating or updating a workflow.

    Args:
        name: Human-readable workflow name.
        nodes: List of node definitions in the graph.
        edges: List of edge connections between nodes.
    """

    name: str = Field(default="Untitled Workflow", description="Human-readable workflow name")
    nodes: list[NodeDefinition] = Field(default_factory=list, description="List of node definitions")
    edges: list[EdgeDefinition] = Field(default_factory=list, description="List of edge connections")


class WorkflowResponse(WorkflowCreate):
    """Full workflow representation returned by the API.

    Args:
        id: Unique workflow identifier.
        created_at: Timestamp when the workflow was created.
        updated_at: Timestamp of the last modification.
    """

    id: str = Field(default_factory=generate_id, description="Unique workflow identifier")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp when the workflow was created",
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp of the last modification",
    )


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

    node_id: str = Field(description="ID of the executed node")
    status: ExecutionStatus = Field(default=ExecutionStatus.SUCCESS, description="Execution outcome")
    output_data: dict | None = Field(default=None, description="Output data keyed by handle name")
    stderr: str | None = Field(default=None, description="Captured stderr output")
    duration_ms: float = Field(default=0.0, description="Execution time in milliseconds")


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

    run_id: str = Field(default_factory=generate_id, description="Unique run identifier")
    workflow_id: str = Field(description="ID of the executed workflow")
    status: ExecutionStatus = Field(default=ExecutionStatus.SUCCESS, description="Overall run status")
    started_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Execution start timestamp",
    )
    completed_at: datetime | None = Field(default=None, description="Execution end timestamp")
    node_results: list[NodeExecutionResult] = Field(
        default_factory=list, description="Per-node execution outcomes"
    )
