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


@router.get(
    "/",
    response_model=list[WorkflowResponse],
    summary="List all workflows",
    responses={200: {"description": "List of workflows ordered by last updated"}},
)
def handle_list_workflows(
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Fetch all saved workflows ordered by most recently updated."""
    return repo.list_all()


@router.post(
    "/",
    response_model=WorkflowResponse,
    status_code=201,
    summary="Create a workflow",
    responses={201: {"description": "Workflow created successfully"}},
)
def handle_create_workflow(
    data: WorkflowCreate,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Create and persist a new workflow with nodes and edges."""
    return repo.create(data)


@router.get(
    "/{workflow_id}",
    response_model=WorkflowResponse,
    summary="Get a workflow",
    responses={
        200: {"description": "Workflow found"},
        404: {"description": "Workflow not found"},
    },
)
def handle_get_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Fetch a single workflow by its unique ID."""
    return _get_workflow_or_404(workflow_id, repo)


@router.put(
    "/{workflow_id}",
    response_model=WorkflowResponse,
    summary="Update a workflow",
    responses={
        200: {"description": "Workflow updated"},
        404: {"description": "Workflow not found"},
    },
)
def handle_update_workflow(
    workflow_id: str,
    data: WorkflowCreate,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Update an existing workflow's name, nodes, and edges."""
    updated = repo.update(workflow_id, data)
    if not updated:
        raise HTTPException(
            status_code=404, detail="Workflow not found"
        )
    return updated


@router.delete(
    "/{workflow_id}",
    status_code=204,
    summary="Delete a workflow",
    responses={
        204: {"description": "Workflow deleted"},
        404: {"description": "Workflow not found"},
    },
)
def handle_delete_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Delete a workflow by its ID."""
    if not repo.delete(workflow_id):
        raise HTTPException(
            status_code=404, detail="Workflow not found"
        )


@router.post(
    "/{workflow_id}/run",
    response_model=WorkflowRunResult,
    summary="Execute a workflow",
    responses={
        200: {"description": "Workflow executed with per-node results"},
        404: {"description": "Workflow not found"},
    },
)
def handle_run_workflow(
    workflow_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Execute a workflow through the DAG engine and return run results.

    Nodes execute in topological order. Trigger nodes emit
    payloads, code nodes run in sandboxed subprocesses.
    Conditional branching via None suppression.
    """
    workflow = _get_workflow_or_404(workflow_id, repo)

    if not workflow.nodes:
        raise HTTPException(
            status_code=400,
            detail="Workflow has no nodes to execute",
        )

    from engine.graph import CycleDetectedError
    orchestrator = WorkflowOrchestrator()
    try:
        run_result = orchestrator.run(workflow)
    except CycleDetectedError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return repo.save_run(run_result)


@router.get(
    "/{workflow_id}/runs/{run_id}",
    response_model=WorkflowRunResult,
    summary="Get a run result",
    responses={
        200: {"description": "Run result found"},
        404: {"description": "Run not found"},
    },
)
def handle_get_run(
    workflow_id: str,
    run_id: str,
    repo: WorkflowRepository = Depends(_get_repo),
):
    """Fetch a specific workflow execution run result."""
    run = repo.get_run(workflow_id, run_id)
    if not run:
        raise HTTPException(
            status_code=404, detail="Run not found"
        )
    return run
