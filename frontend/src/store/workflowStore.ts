import { create } from 'zustand'
import {
  type Node,
  type Edge,
  type OnNodesChange,
  type OnEdgesChange,
  type OnConnect,
  applyNodeChanges,
  applyEdgeChanges,
  addEdge,
} from 'reactflow'
import type {
  NodeDefinition,
  EdgeDefinition,
  WorkflowResponse,
  WorkflowRunResult,
  NodeExecutionResult,
} from '../types'
import apiClient from '../api/client'
import { showToast } from '../components/Toast'

function extractErrorMessage(err: unknown, fallback: string): string {
  if (typeof err === 'object' && err !== null && 'response' in err) {
    const resp = (err as { response?: { data?: { detail?: string } } }).response
    if (resp?.data?.detail) return resp.data.detail
  }
  if (err instanceof Error) return err.message
  return fallback
}

function generateId(): string {
  return crypto.randomUUID()
}

function toReactFlowNode(node: NodeDefinition): Node {
  return {
    id: node.id,
    type: node.type,
    position: node.position,
    data: {
      label: node.label,
      python_code: node.python_code,
      input_names: node.input_names,
      output_names: node.output_names,
      config: node.config,
    },
  }
}

function toReactFlowEdge(edge: EdgeDefinition): Edge {
  return {
    id: edge.id,
    source: edge.source_node_id,
    sourceHandle: edge.source_handle,
    target: edge.target_node_id,
    targetHandle: edge.target_handle,
    animated: true,
  }
}

function fromReactFlowNode(node: Node): NodeDefinition {
  return {
    id: node.id,
    type: (node.type as 'trigger' | 'code') || 'code',
    label: node.data?.label ?? 'New Node',
    python_code: node.data?.python_code ?? '',
    input_names: node.data?.input_names ?? [],
    output_names: node.data?.output_names ?? ['output'],
    position: node.position,
    config: node.data?.config ?? {},
  }
}

function fromReactFlowEdge(edge: Edge): EdgeDefinition {
  return {
    id: edge.id,
    source_node_id: edge.source,
    source_handle: edge.sourceHandle ?? 'output',
    target_node_id: edge.target,
    target_handle: edge.targetHandle ?? 'input',
  }
}

interface WorkflowState {
  workflowId: string | null
  workflowName: string
  rfNodes: Node[]
  rfEdges: Edge[]
  selectedNodeId: string | null
  isRunning: boolean
  isSaving: boolean
  runResult: WorkflowRunResult | null

  onNodesChange: OnNodesChange
  onEdgesChange: OnEdgesChange
  onConnect: OnConnect

  setWorkflowName: (name: string) => void
  setSelectedNodeId: (id: string | null) => void

  addNode: (type: 'trigger' | 'code') => void
  updateNodeData: (nodeId: string, data: Partial<NodeDefinition>) => void
  removeNode: (nodeId: string) => void

  getNodeDefinitions: () => NodeDefinition[]
  getEdgeDefinitions: () => EdgeDefinition[]
  getNodeResult: (nodeId: string) => NodeExecutionResult | undefined

  saveWorkflow: () => Promise<void>
  loadWorkflow: (id: string) => Promise<void>
  loadWorkflowList: () => Promise<WorkflowResponse[]>
  runWorkflow: () => Promise<void>
  clearRunResult: () => void
  resetWorkflow: () => void
}

const useWorkflowStore = create<WorkflowState>((set, get) => ({
  workflowId: null,
  workflowName: 'Untitled Workflow',
  rfNodes: [],
  rfEdges: [],
  selectedNodeId: null,
  isRunning: false,
  isSaving: false,
  runResult: null,

  onNodesChange: (changes) => {
    set({ rfNodes: applyNodeChanges(changes, get().rfNodes) })
  },

  onEdgesChange: (changes) => {
    set({ rfEdges: applyEdgeChanges(changes, get().rfEdges) })
  },

  onConnect: (connection) => {
    set({ rfEdges: addEdge({ ...connection, animated: true }, get().rfEdges) })
  },

  setWorkflowName: (name) => set({ workflowName: name }),
  setSelectedNodeId: (id) => set({ selectedNodeId: id }),

  addNode: (type) => {
    const id = generateId()
    const isTrigger = type === 'trigger'
    const newNode: Node = {
      id,
      type,
      position: { x: 250 + Math.random() * 100, y: 150 + Math.random() * 100 },
      data: {
        label: isTrigger ? 'Trigger' : 'Code Node',
        python_code: isTrigger ? '' : 'def execute(inputs):\n    return {"output": inputs}',
        input_names: isTrigger ? [] : ['input'],
        output_names: isTrigger ? ['data'] : ['output'],
        config: isTrigger ? { payload: {} } : {},
      },
    }
    set({ rfNodes: [...get().rfNodes, newNode] })
  },

  updateNodeData: (nodeId, data) => {
    set({
      rfNodes: get().rfNodes.map((node) => {
        if (node.id !== nodeId) return node
        return {
          ...node,
          type: data.type ?? node.type,
          data: { ...node.data, ...data },
        }
      }),
    })
  },

  removeNode: (nodeId) => {
    set({
      rfNodes: get().rfNodes.filter((n) => n.id !== nodeId),
      rfEdges: get().rfEdges.filter(
        (e) => e.source !== nodeId && e.target !== nodeId
      ),
      selectedNodeId: get().selectedNodeId === nodeId ? null : get().selectedNodeId,
    })
  },

  getNodeDefinitions: () => get().rfNodes.map(fromReactFlowNode),
  getEdgeDefinitions: () => get().rfEdges.map(fromReactFlowEdge),

  getNodeResult: (nodeId) => {
    const result = get().runResult
    if (!result) return undefined
    return result.node_results.find((r) => r.node_id === nodeId)
  },

  saveWorkflow: async () => {
    const { workflowId, workflowName, getNodeDefinitions, getEdgeDefinitions } = get()
    set({ isSaving: true })
    try {
      const payload = {
        name: workflowName,
        nodes: getNodeDefinitions(),
        edges: getEdgeDefinitions(),
      }
      if (workflowId) {
        await apiClient.put(`/workflows/${workflowId}`, payload)
      } else {
        const resp = await apiClient.post('/workflows/', payload)
        set({ workflowId: resp.data.id })
      }
      showToast('Workflow saved', 'success')
    } catch (err) {
      const msg = extractErrorMessage(err, 'Failed to save workflow')
      showToast(msg, 'error')
    } finally {
      set({ isSaving: false })
    }
  },

  loadWorkflow: async (id) => {
    const resp = await apiClient.get<WorkflowResponse>(`/workflows/${id}`)
    const wf = resp.data
    set({
      workflowId: wf.id,
      workflowName: wf.name,
      rfNodes: wf.nodes.map(toReactFlowNode),
      rfEdges: wf.edges.map(toReactFlowEdge),
      selectedNodeId: null,
      runResult: null,
    })
  },

  loadWorkflowList: async () => {
    const resp = await apiClient.get<WorkflowResponse[]>('/workflows/')
    return resp.data
  },

  runWorkflow: async () => {
    const { workflowId, saveWorkflow, rfNodes } = get()

    if (rfNodes.length === 0) {
      showToast('Add nodes before running', 'error')
      return
    }

    if (!workflowId) {
      await saveWorkflow()
      if (!get().workflowId) return
    }

    set({ isRunning: true, runResult: null })
    try {
      const currentId = get().workflowId
      const resp = await apiClient.post<WorkflowRunResult>(
        `/workflows/${currentId}/run`
      )
      set({ runResult: resp.data })

      const hasError = resp.data.node_results.some((r) => r.status === 'error')
      if (hasError) {
        showToast('Workflow completed with errors', 'error')
      } else {
        showToast('Workflow executed successfully', 'success')
      }
    } catch (err) {
      const msg = extractErrorMessage(err, 'Failed to run workflow')
      showToast(msg, 'error')
    } finally {
      set({ isRunning: false })
    }
  },

  clearRunResult: () => set({ runResult: null }),

  resetWorkflow: () =>
    set({
      workflowId: null,
      workflowName: 'Untitled Workflow',
      rfNodes: [],
      rfEdges: [],
      selectedNodeId: null,
      isRunning: false,
      runResult: null,
    }),
}))

export default useWorkflowStore
