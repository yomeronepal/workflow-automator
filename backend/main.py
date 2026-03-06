from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.workflows import router as workflows_router

API_DESCRIPTION = """
FlowForge is a mini workflow automation engine that lets you build
DAG-based workflows visually, write Python code in each node, and
execute them with sandboxed safety.

## Workflows
Create, read, update, and delete workflow definitions containing
nodes and edges that form a directed acyclic graph.

## Execution
Run workflows through a topological-sort-based engine that
executes each node in order, passes data between nodes via
edges, and supports conditional branching through None
suppression.

## Sandbox
User Python code runs in isolated subprocesses with a 5-second
timeout. Errors are captured gracefully and never crash the
server.
"""

TAGS_METADATA = [
    {
        "name": "workflows",
        "description": "CRUD operations for workflow definitions and execution runs.",
    },
    {
        "name": "health",
        "description": "Service health and readiness checks.",
    },
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    from db.database import create_tables
    create_tables()
    print("FlowForge backend starting...")
    yield


app = FastAPI(
    title="FlowForge",
    version="0.1.0",
    description=API_DESCRIPTION,
    openapi_tags=TAGS_METADATA,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workflows_router)


@app.get("/api/health", tags=["health"])
async def health_check():
    """Return service health status.

    Returns:
        JSON object with status field indicating service health.
    """
    return {"status": "ok"}
