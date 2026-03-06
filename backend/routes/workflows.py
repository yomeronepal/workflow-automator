from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.crud import (
    create_workflow,
    delete_workflow,
    get_run,
    get_workflow,
    list_workflows,
    save_run,
    update_workflow,
)
from db.database import get_db
from models.schemas import (
    WorkflowCreate,
    WorkflowResponse,
    WorkflowRunResult,
)

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


@router.get("/", response_model=list[WorkflowResponse])
def handle_list_workflows(db: Session = Depends(get_db)):
    """Fetch all saved workflows.

    Returns:
        List of all workflow responses ordered by updated_at.
    """
    return list_workflows(db)


@router.post("/", response_model=WorkflowResponse, status_code=201)
def handle_create_workflow(
    data: WorkflowCreate, db: Session = Depends(get_db)
):
    """Create and persist a new workflow.

    Args:
        data: Workflow definition with name, nodes, and edges.

    Returns:
        The created workflow with generated ID and timestamps.
    """
    return create_workflow(db, data)


def _get_workflow_or_404(
    workflow_id: str, db: Session
) -> WorkflowResponse:
    """Fetch a workflow or raise 404 if not found.

    Args:
        workflow_id: Unique workflow identifier.
        db: Active database session.

    Returns:
        The matching WorkflowResponse.

    Raises:
        HTTPException: 404 if workflow does not exist.
    """
    workflow = get_workflow(db, workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def handle_get_workflow(
    workflow_id: str, db: Session = Depends(get_db)
):
    """Fetch a single workflow by ID.

    Args:
        workflow_id: Unique workflow identifier.

    Returns:
        The matching workflow.
    """
    return _get_workflow_or_404(workflow_id, db)


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def handle_update_workflow(
    workflow_id: str,
    data: WorkflowCreate,
    db: Session = Depends(get_db),
):
    """Update an existing workflow.

    Args:
        workflow_id: ID of the workflow to update.
        data: New workflow data.

    Returns:
        The updated workflow.
    """
    updated = update_workflow(db, workflow_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return updated


@router.delete("/{workflow_id}", status_code=204)
def handle_delete_workflow(
    workflow_id: str, db: Session = Depends(get_db)
):
    """Delete a workflow by ID.

    Args:
        workflow_id: ID of the workflow to delete.

    Raises:
        HTTPException: 404 if workflow does not exist.
    """
    deleted = delete_workflow(db, workflow_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workflow not found")


@router.post(
    "/{workflow_id}/run",
    response_model=WorkflowRunResult,
)
def handle_run_workflow(
    workflow_id: str, db: Session = Depends(get_db)
):
    """Execute a workflow and return the run result.

    Args:
        workflow_id: ID of the workflow to execute.

    Returns:
        Complete execution result with per-node outcomes.
    """
    workflow = _get_workflow_or_404(workflow_id, db)

    from engine.orchestrator import run_workflow
    run_result = run_workflow(workflow)

    saved = save_run(db, run_result)
    return saved


@router.get(
    "/{workflow_id}/runs/{run_id}",
    response_model=WorkflowRunResult,
)
def handle_get_run(
    workflow_id: str,
    run_id: str,
    db: Session = Depends(get_db),
):
    """Fetch a specific workflow run result.

    Args:
        workflow_id: ID of the parent workflow.
        run_id: ID of the run to fetch.

    Returns:
        The matching run result.

    Raises:
        HTTPException: 404 if run does not exist.
    """
    run = get_run(db, workflow_id, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run
