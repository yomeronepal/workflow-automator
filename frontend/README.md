# FlowForge Frontend

React + TypeScript visual workflow builder powered by React Flow, Zustand, and CodeMirror.

## Architecture

```
frontend/src/
├── App.tsx                     Root layout + keyboard shortcuts
├── main.tsx                    React DOM entry point
│
├── api/
│   └── client.ts               Axios instance (baseURL: /api)
│
├── types/
│   └── index.ts                TypeScript interfaces (mirrors Pydantic models)
│
├── store/
│   └── workflowStore.ts        Zustand global state + API actions
│
└── components/
    ├── WorkflowCanvas.tsx       React Flow canvas with custom nodes
    ├── WorkflowNode.tsx         Custom node component (trigger + code)
    ├── Toolbar.tsx              Top bar (New, Load, Save, Run, +Node)
    ├── NodeSidebar.tsx          Right panel (config, code editor, results)
    ├── WorkflowList.tsx         Modal for loading saved workflows
    └── Toast.tsx                Global toast notification system
```

## Component Tree

```
App
├── Toolbar
│   ├── [New] [Load] [+Trigger] [+Code] [Save] [Run]
│   ├── RunSummary (success/error/skipped counts)
│   └── WorkflowList (modal overlay)
│
├── WorkflowCanvas
│   └── ReactFlow
│       ├── WorkflowNode (trigger)
│       │   ├── TypeBadge ("TRG" purple)
│       │   ├── InputHandles / OutputHandles
│       │   └── StatusLabel (after run)
│       └── WorkflowNode (code)
│           ├── TypeBadge ("CODE" blue)
│           ├── InputHandles / OutputHandles
│           └── StatusLabel (after run)
│
├── NodeSidebar (360px right panel)
│   ├── Label editor
│   ├── HandleEditor (inputs)
│   ├── HandleEditor (outputs)
│   ├── TriggerPayloadEditor (JSON textarea)
│   ├── CodeEditor (CodeMirror 6 + oneDark)
│   ├── ResultPanel (status + output + stderr)
│   └── Delete Node button
│
└── ToastContainer
```

## Data Flow

```
User Action
    │
    ▼
┌──────────────┐     ┌───────────────────┐
│   Component  │────▶│  Zustand Store     │
│   (onClick)  │     │  workflowStore.ts  │
└──────────────┘     └────────┬──────────┘
                              │
                     ┌────────┴────────┐
                     │                 │
                     ▼                 ▼
              ┌────────────┐   ┌─────────────┐
              │ React Flow │   │  API Client  │
              │ State Sync │   │  (Axios)     │
              └────────────┘   └──────┬──────┘
                                      │
                                      ▼
                               ┌─────────────┐
                               │  Backend API │
                               │  /api/*      │
                               └─────────────┘
```

## State Management (Zustand)

The store in `store/workflowStore.ts` manages all application state:

| State | Type | Purpose |
|-------|------|---------|
| `workflowId` | `string \| null` | Current workflow ID (null = unsaved) |
| `workflowName` | `string` | Editable workflow name |
| `rfNodes` | `Node[]` | React Flow node array |
| `rfEdges` | `Edge[]` | React Flow edge array |
| `selectedNodeId` | `string \| null` | Currently selected node for sidebar |
| `isRunning` | `boolean` | Workflow execution in progress |
| `isSaving` | `boolean` | Save request in progress |
| `runResult` | `WorkflowRunResult \| null` | Latest execution results |

### Key Actions

| Action | Behavior |
|--------|----------|
| `addNode(type)` | Creates trigger or code node at random offset |
| `updateNodeData(id, data)` | Partial update of node data fields |
| `removeNode(id)` | Removes node + connected edges |
| `saveWorkflow()` | POST (new) or PUT (existing) to backend |
| `loadWorkflow(id)` | GET workflow, hydrate nodes/edges into store |
| `runWorkflow()` | Auto-saves if unsaved, then POST run, stores results |
| `clearRunResult()` | Clears execution visualization |
| `resetWorkflow()` | Resets to blank "Untitled Workflow" |

### Model Converters

Bidirectional conversion between React Flow format and backend API format:

| Function | Direction |
|----------|-----------|
| `toReactFlowNode` | `NodeDefinition` → `Node` (API → RF) |
| `toReactFlowEdge` | `EdgeDefinition` → `Edge` (API → RF) |
| `fromReactFlowNode` | `Node` → `NodeDefinition` (RF → API) |
| `fromReactFlowEdge` | `Edge` → `EdgeDefinition` (RF → API) |

## TypeScript Interfaces

Defined in `types/index.ts`, mirroring backend Pydantic models:

| Interface | Fields |
|-----------|--------|
| `Position` | `x`, `y` |
| `NodeDefinition` | `id`, `type`, `label`, `python_code`, `input_names`, `output_names`, `position`, `config` |
| `EdgeDefinition` | `id`, `source_node_id`, `source_handle`, `target_node_id`, `target_handle` |
| `WorkflowCreate` | `name`, `nodes`, `edges` |
| `WorkflowResponse` | extends `WorkflowCreate` + `id`, `created_at`, `updated_at` |
| `NodeExecutionResult` | `node_id`, `status`, `output_data`, `stderr`, `duration_ms` |
| `WorkflowRunResult` | `run_id`, `workflow_id`, `status`, `started_at`, `completed_at`, `node_results` |

## Components

### WorkflowCanvas

React Flow canvas with custom node types (`trigger`, `code`). Features:
- Snap-to-grid (15px)
- MiniMap with zoom/pan
- Controls panel
- Node click selects → opens sidebar
- Pane click deselects
- Delete key removes selected elements
- Animated edges by default

### WorkflowNode

Custom node rendered for both `trigger` and `code` types:
- **TypeBadge**: Purple "TRG" or blue "CODE"
- **Dynamic handles**: Input handles (left, purple) and output handles (right, amber) positioned evenly
- **Run visualization**: Border color + background tint + glow based on status
- **StatusLabel**: Shows status dot + name + duration after execution

Status colors:

| Status | Border | Background |
|--------|--------|------------|
| success | `#22c55e` green | `#f0fdf4` |
| error | `#ef4444` red | `#fef2f2` |
| skipped | `#9ca3af` gray | `#f9fafb` |

### Toolbar

Dark slate top bar with:
- **FlowForge** logo text
- **New**: Resets to blank workflow
- **Load**: Opens WorkflowList modal
- **Name input**: Editable workflow name
- **+ Trigger / + Code**: Add node buttons
- **Save**: Saves to backend (disabled while saving)
- **Run**: Executes workflow (disabled when no nodes or already running)
- **RunSummary**: Shows success/error/skipped counts with colored dots + Clear button

### NodeSidebar

360px right panel, visible when a node is selected:
- **Label editor**: Text input for node name
- **HandleEditor**: Add/remove input and output handle names (tag-style UI)
- **TriggerPayloadEditor**: JSON textarea for trigger config (validates on blur)
- **CodeEditor**: CodeMirror 6 with Python syntax, oneDark theme, line numbers
- **ResultPanel**: Execution status dot, output JSON (dark pre block), stderr (red pre block)
- **Delete Node**: Red button, removes node + connected edges

### WorkflowList

Modal overlay for loading saved workflows:
- Lists all workflows from `GET /api/workflows/`
- Shows node count, edge count, last updated date
- Load button hydrates workflow into store
- Delete button removes from backend
- Click backdrop to close

### Toast

Global notification system:
- `showToast(message, type)` exported function
- Types: `success` (green), `error` (red), `info` (blue)
- Auto-dismiss after 4 seconds
- Manual dismiss with close button
- Stacks multiple toasts vertically

## API Client

Axios instance in `api/client.ts`:
- Base URL: `/api` (proxied by Vite dev server)
- Content-Type: `application/json`
- Vite proxy forwards `/api/*` → `VITE_API_URL` or `http://localhost:8000`

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+S` / `Cmd+S` | Save workflow |
| `Delete` | Remove selected node/edge on canvas |

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| react | 19.x | UI framework |
| reactflow | 11.x | DAG canvas with drag-and-drop |
| zustand | 5.x | Lightweight state management |
| axios | 1.x | HTTP client for backend API |
| @uiw/react-codemirror | 4.x | Code editor component |
| @codemirror/lang-python | 6.x | Python syntax highlighting |
| @codemirror/theme-one-dark | 6.x | Dark editor theme |

## Quick Start

```bash
npm install
npm run dev
```

Or with Docker:

```bash
docker build -t flowforge-frontend .
docker run -p 5173:5173 flowforge-frontend
```

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Zustand over Redux | Minimal boilerplate, direct React Flow integration |
| Single store | All workflow state co-located for atomic updates |
| Bidirectional converters | Clean separation between React Flow internal format and API format |
| Inline styles | No CSS build step, component-scoped, zero class conflicts |
| CodeMirror 6 over Monaco | Lighter bundle, better mobile support, sufficient for Python editing |
| Reactive selectors | Individual `useWorkflowStore((s) => s.field)` calls prevent unnecessary re-renders |
| Auto-save before run | Ensures backend always has latest workflow before execution |
