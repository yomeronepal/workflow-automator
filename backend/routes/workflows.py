from fastapi import APIRouter

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


@router.get("/")
async def list_workflows():
    """Return all saved workflows.

    Returns:
        list: An empty list placeholder until storage is wired up.
    """
    return []
