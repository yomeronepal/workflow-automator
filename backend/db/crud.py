from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from db.orm_models import RunRow, WorkflowRow
from models.schemas import (
    NodeExecutionResult,
    WorkflowCreate,
    WorkflowResponse,
    WorkflowRunResult,
)


def _row_to_response(row: WorkflowRow) -> WorkflowResponse:
    """Convert a WorkflowRow ORM object to a Pydantic response.

    Args:
        row: SQLAlchemy workflow row.

    Returns:
        WorkflowResponse with deserialized nodes and edges.
    """
    return WorkflowResponse(
        id=row.id,
        name=row.name,
        nodes=row.get_nodes(),
        edges=row.get_edges(),
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _run_row_to_result(row: RunRow) -> WorkflowRunResult:
    """Convert a RunRow ORM object to a Pydantic run result.

    Args:
        row: SQLAlchemy run row.

    Returns:
        WorkflowRunResult with deserialized node results.
    """
    return WorkflowRunResult(
        run_id=row.id,
        workflow_id=row.workflow_id,
        status=row.status,
        started_at=row.started_at,
        completed_at=row.completed_at,
        node_results=[
            NodeExecutionResult(**nr)
            for nr in row.get_node_results()
        ],
    )


def create_workflow(
    db: Session, data: WorkflowCreate
) -> WorkflowResponse:
    """Persist a new workflow to the database.

    Args:
        db: Active database session.
        data: Workflow creation payload.

    Returns:
        The created workflow with generated ID and timestamps.
    """
    row = WorkflowRow(name=data.name)
    row.set_nodes([n.model_dump() for n in data.nodes])
    row.set_edges([e.model_dump() for e in data.edges])
    db.add(row)
    db.commit()
    db.refresh(row)
    return _row_to_response(row)


def get_workflow(
    db: Session, workflow_id: str
) -> WorkflowResponse | None:
    """Fetch a single workflow by ID.

    Args:
        db: Active database session.
        workflow_id: Unique workflow identifier.

    Returns:
        WorkflowResponse if found, None otherwise.
    """
    row = db.get(WorkflowRow, workflow_id)
    if not row:
        return None
    return _row_to_response(row)


def list_workflows(db: Session) -> list[WorkflowResponse]:
    """Fetch all workflows ordered by most recently updated.

    Args:
        db: Active database session.

    Returns:
        List of all workflows.
    """
    rows = (
        db.query(WorkflowRow)
        .order_by(WorkflowRow.updated_at.desc())
        .all()
    )
    return [_row_to_response(r) for r in rows]


def update_workflow(
    db: Session, workflow_id: str, data: WorkflowCreate
) -> WorkflowResponse | None:
    """Update an existing workflow's name, nodes, and edges.

    Args:
        db: Active database session.
        workflow_id: ID of the workflow to update.
        data: New workflow data.

    Returns:
        Updated WorkflowResponse, or None if not found.
    """
    row = db.get(WorkflowRow, workflow_id)
    if not row:
        return None
    row.name = data.name
    row.set_nodes([n.model_dump() for n in data.nodes])
    row.set_edges([e.model_dump() for e in data.edges])
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return _row_to_response(row)


def delete_workflow(db: Session, workflow_id: str) -> bool:
    """Delete a workflow by ID.

    Args:
        db: Active database session.
        workflow_id: ID of the workflow to delete.

    Returns:
        True if deleted, False if not found.
    """
    row = db.get(WorkflowRow, workflow_id)
    if not row:
        return False
    db.delete(row)
    db.commit()
    return True


def save_run(
    db: Session, run_result: WorkflowRunResult
) -> WorkflowRunResult:
    """Persist a workflow run result to the database.

    Args:
        db: Active database session.
        run_result: The completed run result to store.

    Returns:
        The saved run result.
    """
    row = RunRow(
        id=run_result.run_id,
        workflow_id=run_result.workflow_id,
        status=run_result.status.value,
        started_at=run_result.started_at,
        completed_at=run_result.completed_at,
    )
    row.set_node_results(
        [nr.model_dump() for nr in run_result.node_results]
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _run_row_to_result(row)


def get_run(
    db: Session, workflow_id: str, run_id: str
) -> WorkflowRunResult | None:
    """Fetch a specific run result.

    Args:
        db: Active database session.
        workflow_id: ID of the parent workflow.
        run_id: ID of the run to fetch.

    Returns:
        WorkflowRunResult if found, None otherwise.
    """
    row = (
        db.query(RunRow)
        .filter(RunRow.id == run_id, RunRow.workflow_id == workflow_id)
        .first()
    )
    if not row:
        return None
    return _run_row_to_result(row)
