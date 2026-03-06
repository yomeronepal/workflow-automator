import { create } from 'zustand'
import type { NodeDefinition, EdgeDefinition, WorkflowRunResult } from '../types'

interface WorkflowState {
  workflowId: string | null
  workflowName: string
  nodes: NodeDefinition[]
  edges: EdgeDefinition[]
  selectedNodeId: string | null
  isRunning: boolean
  runResult: WorkflowRunResult | null
  setWorkflowName: (name: string) => void
  setNodes: (nodes: NodeDefinition[]) => void
  setEdges: (edges: EdgeDefinition[]) => void
  setSelectedNodeId: (id: string | null) => void
  setIsRunning: (running: boolean) => void
  setRunResult: (result: WorkflowRunResult | null) => void
}

const useWorkflowStore = create<WorkflowState>((set) => ({
  workflowId: null,
  workflowName: 'Untitled Workflow',
  nodes: [],
  edges: [],
  selectedNodeId: null,
  isRunning: false,
  runResult: null,
  setWorkflowName: (name) => set({ workflowName: name }),
  setNodes: (nodes) => set({ nodes }),
  setEdges: (edges) => set({ edges }),
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),
  setIsRunning: (running) => set({ isRunning: running }),
  setRunResult: (result) => set({ runResult: result }),
}))

export default useWorkflowStore
