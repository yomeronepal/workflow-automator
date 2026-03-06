from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.crud import WorkflowRepository
from db.database import get_db
from engine.orchestrator import WorkflowOrchestrator
from models.schemas import (
    WorkflowCreate,
    WorkflowResponse,
    WorkflowRunResult,
)

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


def _get_repo(db: Session = Depends(get_db)) -> WorkflowRepository:
    """Create a WorkflowRepository from the request session.

    Args:
        db: Injected database session.

    Returns:
        WorkflowRepository bound to the session.
    """
    return WorkflowRepository(db)


def _get_workflow_or_404(
    workflow_id: str, repo: WorkflowRepository
) -> WorkflowResponse:
    """Fetch a workflow or raise 404 if not found.

    Args:
        workflow_id: Unique workflow identifier.
        repo: WorkflowRepository instance.

    Returns:
        The matching WorkflowResponse.

    Raises:
        HTTPException: 404 if workflow does not exist.
    """
    workflow = repo.get(workflow_id)
    if not workflow:
        raise HTTPException(
            status_code=404, detail="Workflow not found"
        )
    return workflow


@router.get("/", response_model=list[WorkflowResponse])
def handle_list_workflows(
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Fetch all saved workflows.

    Returns:
        List of all workflow responses ordered by updated_at.
    """
    return repo.list_all()


@router.post(
    "/", response_model=WorkflowResponse, status_code=201
)
def handle_create_workflow(
    data: WorkflowCreate,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Create and persist a new workflow.

    Args:
        data: Workflow definition with name, nodes, and edges.

    Returns:
        The created workflow with generated ID and timestamps.
    """
    return repo.create(data)


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def handle_get_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Fetch a single workflow by ID.

    Args:
        workflow_id: Unique workflow identifier.

    Returns:
        The matching workflow.
    """
    return _get_workflow_or_404(workflow_id, repo)


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def handle_update_workflow(
    workflow_id: str,
    data: WorkflowCreate,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Update an existing workflow.

    Args:
        workflow_id: ID of the workflow to update.
        data: New workflow data.

    Returns:
        The updated workflow.
    """
    updated = repo.update(workflow_id, data)
    if not updated:
        raise HTTPException(
            status_code=404, detail="Workflow not found"
        )
    return updated


@router.delete("/{workflow_id}", status_code=204)
def handle_delete_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Delete a workflow by ID.

    Args:
        workflow_id: ID of the workflow to delete.

    Raises:
        HTTPException: 404 if workflow does not exist.
    """
    if not repo.delete(workflow_id):
        raise HTTPException(
            status_code=404, detail="Workflow not found"
        )


@router.post(
    "/{workflow_id}/run", response_model=WorkflowRunResult
)
def handle_run_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Execute a workflow and return the run result.

    Args:
        workflow_id: ID of the workflow to execute.

    Returns:
        Complete execution result with per-node outcomes.
    """
    workflow = _get_workflow_or_404(workflow_id, repo)
    orchestrator = WorkflowOrchestrator()
    run_result = orchestrator.run(workflow)
    return repo.save_run(run_result)


@router.get(
    "/{workflow_id}/runs/{run_id}",
    response_model=WorkflowRunResult,
)
def handle_get_run(
    workflow_id: str,
    run_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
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
    run = repo.get_run(workflow_id, run_id)
    if not run:
        raise HTTPException(
            status_code=404, detail="Run not found"
        )
    return run
