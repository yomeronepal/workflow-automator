# FlowForge Backend

FastAPI-based REST API and DAG execution engine for the FlowForge workflow automation platform.

## Architecture

```
backend/
├── main.py                  App entry, CORS, lifespan, health endpoint
├── requirements.txt         Python dependencies
├── Dockerfile               Container build
├── .dockerignore
│
├── models/
│   └── schemas.py           Pydantic v2 data models (source of truth)
│
├── db/
│   ├── database.py          SQLAlchemy engine, session, table creation
│   ├── orm_models.py        SQLAlchemy ORM (WorkflowRow, RunRow)
│   └── crud.py              WorkflowRepository class (all DB operations)
│
├── engine/
│   ├── graph.py             GraphResolver (Kahn's topological sort)
│   ├── sandbox.py           SandboxExecutor (subprocess isolation)
│   └── orchestrator.py      WorkflowOrchestrator (end-to-end runner)
│
└── routes/
    └── workflows.py         FastAPI router (7 REST endpoints)
```

## Request Flow

```
HTTP Request
    │
    ▼
┌─────────────────┐
│  FastAPI Router  │   routes/workflows.py
│  (7 endpoints)   │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌──────────────────┐
│  CRUD  │ │  Execution Engine │
│  (DB)  │ │                  │
└────────┘ │  GraphResolver   │
           │       │          │
           │       ▼          │
           │  WorkflowOrch.   │
           │       │          │
           │       ▼          │
           │  SandboxExecutor │
           │  (subprocess)    │
           └──────────────────┘
```

## Data Models (Pydantic v2)

| Model | Purpose |
|-------|---------|
| `NodeType` | Enum: `trigger`, `code` |
| `ExecutionStatus` | Enum: `success`, `error`, `skipped` |
| `Position` | Canvas x/y coordinates |
| `NodeDefinition` | Node spec (type, code, handles, config) |
| `EdgeDefinition` | Directed connection between node handles |
| `WorkflowCreate` | Request body for create/update |
| `WorkflowResponse` | Full workflow with ID + timestamps |
| `NodeExecutionResult` | Per-node execution outcome |
| `WorkflowRunResult` | Complete run with all node results |

## API Endpoints

| Method | Path | Description | Status Codes |
|--------|------|-------------|-------------|
| `GET` | `/api/health` | Service health check | 200 |
| `GET` | `/api/workflows/` | List all workflows | 200 |
| `POST` | `/api/workflows/` | Create workflow | 201 |
| `GET` | `/api/workflows/{id}` | Get workflow | 200, 404 |
| `PUT` | `/api/workflows/{id}` | Update workflow | 200, 404 |
| `DELETE` | `/api/workflows/{id}` | Delete workflow | 204, 404 |
| `POST` | `/api/workflows/{id}/run` | Execute workflow | 200, 400, 404 |
| `GET` | `/api/workflows/{id}/runs/{run_id}` | Get run result | 200, 404 |

Swagger UI available at `/docs`, ReDoc at `/redoc`.

## Execution Engine

### GraphResolver (`engine/graph.py`)

Implements Kahn's algorithm for topological sorting:

1. Builds adjacency list and in-degree map from edges
2. Seeds queue with zero-in-degree nodes
3. Processes nodes BFS, decrementing neighbor in-degrees
4. Raises `CycleDetectedError` if not all nodes processed

Handles: duplicate edges, disconnected subgraphs, cycle detection.

### SandboxExecutor (`engine/sandbox.py`)

Runs user Python code in isolated subprocesses:

1. Merges user code + inputs into JSON payload
2. Spawns `subprocess.run()` with `RUNNER_SCRIPT`
3. RUNNER_SCRIPT does `exec()` to define user's `execute()` function
4. Calls `execute(inputs)`, prints JSON result to stdout
5. Enforces 5-second timeout (configurable)
6. Captures stdout, stderr, duration, exit code

### WorkflowOrchestrator (`engine/orchestrator.py`)

Coordinates end-to-end workflow execution:

1. Calls `GraphResolver.sort()` for execution order
2. Iterates nodes in topological order
3. Gathers inputs from upstream node outputs via edges
4. Skips nodes if any input resolves to `None` (conditional branching)
5. Dispatches to trigger emission or sandbox execution
6. Collects all `NodeExecutionResult`s into `WorkflowRunResult`

## Database

SQLite with SQLAlchemy ORM. Two tables:

| Table | Storage Strategy |
|-------|-----------------|
| `workflows` | ID, name, nodes (JSON), edges (JSON), timestamps |
| `runs` | ID, workflow_id, status, node_results (JSON), timestamps |

`WorkflowRepository` class provides: `create`, `get`, `list_all`, `update`, `delete`, `save_run`, `get_run`.

## Error Handling

| Scenario | Response |
|----------|----------|
| Empty workflow run | 400: "Workflow has no nodes to execute" |
| Cycle in graph | 400: "Workflow contains a cycle and cannot be executed" |
| Node timeout | Node status `error`, stderr: "Execution timed out after 5s" |
| User code crash | Node status `error`, stderr contains Python traceback |
| Missing `execute()` | Node status `error`, process exits with code 1 |
| Workflow not found | 404: "Workflow not found" |

## Quick Start

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Or with Docker:

```bash
docker build -t flowforge-backend .
docker run -p 8000:8000 flowforge-backend
```

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| JSON blob storage | Simpler than normalized tables for nested node/edge structures |
| Subprocess sandbox | Isolates user code without Docker-in-Docker complexity |
| Kahn's algorithm | Natural cycle detection built into the algorithm |
| Class-based services | `WorkflowRepository`, `GraphResolver`, `SandboxExecutor`, `WorkflowOrchestrator` for testability and clear ownership |
| Sync endpoints | Workflow execution is fast enough; async adds complexity without benefit at this scale |
