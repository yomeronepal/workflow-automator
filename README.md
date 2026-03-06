# FlowForge — Mini Workflow Automation Engine

A visual workflow builder with a React + React Flow frontend and FastAPI + Python backend. Build DAG-based workflows, write Python code in each node, and execute them with sandboxed safety.

## Tech Stack

| Layer    | Technology                                      |
|----------|--------------------------------------------------|
| Frontend | React 18+, TypeScript, Vite, React Flow v11+, Zustand |
| Backend  | FastAPI, Python 3.11+, Pydantic v2, SQLAlchemy, SQLite |
| Editor   | Monaco Editor or CodeMirror 6                    |
| DevOps   | Docker, Docker Compose                           |

---

## Estimated Time to Complete

**Total Budget: 6 hours**

| Phase | Description | Time | Tasks |
|-------|-------------|------|-------|
| Phase 0 | Project Setup | 20 min | #1, #2 |
| Phase 1 | Backend Foundation | 50 min | #3, #4, #5 |
| Phase 2 | Execution Engine | 60 min | #6, #7, #8 |
| Phase 3 | Frontend Foundation | 30 min | #9, #10 |
| Phase 4 | Workflow Canvas UI | 60 min | #11, #12, #13 |
| Phase 5 | Integration & Visualization | 50 min | #14, #15 |
| Phase 6 | Testing & Polish | 40 min | #16, #17 |
| Phase 7 | DevOps | 30 min | #18 |
| **Total** | **Full Project** | **6 hours** | **18 tasks** |

Backend (Phases 1–2) and Frontend (Phases 3–4) run in parallel after Phase 0, converging at Phase 5.

---

## Project Task Board

### Phase 0 — Project Setup

| #  | Task                                              | Status  | Blocked By | Notes |
|----|---------------------------------------------------|---------|------------|-------|
| 1  | Initialize project scaffolding (monorepo)         | Done    | —          | Backend + Frontend + Docker scaffolded |
| 2  | Set up Git repo with .gitignore and initial commit | Done    | —          |       |

### Phase 1 — Backend Foundation

| #  | Task                                                        | Status  | Blocked By | Notes |
|----|-------------------------------------------------------------|---------|------------|-------|
| 3  | Define Pydantic v2 data models (Node, Edge, Workflow, Run)  | Done    | #1         | 8 models + 2 enums in schemas.py |
| 4  | Set up SQLAlchemy ORM + SQLite database layer               | Done    | #1, #3     | ORM models + full CRUD in db/ |
| 5  | Build FastAPI REST endpoints (CRUD + Run)                   | Done    | #3, #4     | 7 endpoints + auto table creation |

### Phase 2 — Execution Engine

| #  | Task                                                              | Status  | Blocked By | Notes |
|----|-------------------------------------------------------------------|---------|------------|-------|
| 6  | Implement topological sort (Kahn's algorithm + cycle detection)   | Done    | #3         | Kahn's algo + cycle/dup/island handling |
| 7  | Build sandboxed Python code executor (subprocess with timeout)    | Done    | #3         | Subprocess + timeout + error capture |
| 8  | Implement workflow orchestrator (node-by-node execution + data passing) | Done    | #6, #7     | Data routing + None skip + error propagation |

### Phase 3 — Frontend Foundation

| #  | Task                                                | Status  | Blocked By | Notes |
|----|-----------------------------------------------------|---------|------------|-------|
| 9  | Set up React + TypeScript + Vite frontend            | Done    | #1         | Vite + React Flow + Zustand + Axios |
| 10 | Create Zustand store for workflow state management   | Done    | #9         | Full CRUD + React Flow integration |

### Phase 4 — Workflow Canvas UI

| #  | Task                                                     | Status  | Blocked By | Notes |
|----|----------------------------------------------------------|---------|------------|-------|
| 11 | Build React Flow canvas with custom node components      | Done    | #9, #10    | Custom nodes + dynamic handles + minimap |
| 12 | Build toolbar (Add Node, Save, Run buttons)              | Done    | #10        | Name input + Add Trigger/Code + Save + Run |
| 13 | Build node configuration sidebar with code editor        | Done    | #11        | CodeMirror 6 + handle editor + result panel |

### Phase 5 — Integration & Visualization

| #  | Task                                                        | Status  | Blocked By     | Notes |
|----|-------------------------------------------------------------|---------|----------------|-------|
| 14 | Implement run visualization (color-coded nodes + results)   | Done    | #11, #15       | Reactive colors + glow + summary + clear |
| 15 | Wire frontend to backend API (save, load, run workflows)    | Done    | #5, #8, #10, #12 | Proxy + CRUD + Load modal + New btn |

### Phase 6 — Testing & Polish

| #  | Task                                                              | Status  | Blocked By | Notes |
|----|-------------------------------------------------------------------|---------|------------|-------|
| 16 | End-to-end test: Trigger → Router → Conditional Outputs scenario  | Done    | #14, #15   | Both branches verified + persistence |
| 17 | Add error handling, edge cases, and UX polish                     | Done    | #16        | Toasts + Ctrl+S + auto-save + error guards |

### Phase 7 — DevOps

| #  | Task                                          | Status  | Blocked By | Notes |
|----|-----------------------------------------------|---------|------------|-------|
| 18 | Add Docker Compose setup for local development | Done    | #5, #9     | Dockerfiles + docker-compose.yml created |

---

## Status Legend

| Status      | Meaning                        |
|-------------|--------------------------------|
| Pending     | Not started yet                |
| In Progress | Currently being worked on      |
| Done        | Completed and verified         |
| Blocked     | Waiting on dependency tasks    |

---

## Parallel Tracks

Once Task #1 (scaffolding) is complete, two tracks can proceed simultaneously:

**Backend Track:** #3 → #4 → #5, and #3 → #6/#7 → #8

**Frontend Track:** #9 → #10 → #11/#12 → #13

Both tracks converge at **Task #15** (API integration).

---

## Reference Test Scenario

1. **Trigger Node** → outputs `{"score": 75}` on handle `"data"`
2. **Router Node** → reads `inputs["data"]`, branches based on `score > 50`
   - Returns `{"pass": data}` if true
   - Returns `{"fail": data}` if false (None for non-taken branch)
3. **Output A** → connected to Router's `"pass"` handle → `{"message": "Passed!"}`
4. **Output B** → connected to Router's `"fail"` handle → `{"message": "Failed!"}`

**Expected:** Output A executes (green), Output B skipped (gray). Flip score to 30 and reverse.

---

## Quick Start

```bash
cd backend && pip install -r requirements.txt && uvicorn main:app --reload
```

```bash
cd frontend && npm install && npm run dev
```

Or with Docker:

```bash
docker compose up
```
