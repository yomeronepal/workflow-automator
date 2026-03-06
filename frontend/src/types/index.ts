export interface Position {
  x: number
  y: number
}

export interface NodeDefinition {
  id: string
  type: 'trigger' | 'code'
  label: string
  python_code: string
  input_names: string[]
  output_names: string[]
  position: Position
  config: Record<string, unknown>
}

export interface EdgeDefinition {
  id: string
  source_node_id: string
  source_handle: string
  target_node_id: string
  target_handle: string
}

export interface WorkflowCreate {
  name: string
  nodes: NodeDefinition[]
  edges: EdgeDefinition[]
}

export interface WorkflowResponse extends WorkflowCreate {
  id: string
  created_at: string
  updated_at: string
}

export interface NodeExecutionResult {
  node_id: string
  status: 'success' | 'error' | 'skipped'
  output_data: Record<string, unknown> | null
  stderr: string | null
  duration_ms: number
}

export interface WorkflowRunResult {
  run_id: string
  workflow_id: string
  status: string
  started_at: string
  completed_at: string
  node_results: NodeExecutionResult[]
}
