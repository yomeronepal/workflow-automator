import { useCallback, useMemo } from 'react'
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  type NodeTypes,
  type NodeMouseHandler,
} from 'reactflow'
import 'reactflow/dist/style.css'
import useWorkflowStore from '../store/workflowStore'
import WorkflowNode from './WorkflowNode'

function WorkflowCanvas() {
  const rfNodes = useWorkflowStore((s) => s.rfNodes)
  const rfEdges = useWorkflowStore((s) => s.rfEdges)
  const onNodesChange = useWorkflowStore((s) => s.onNodesChange)
  const onEdgesChange = useWorkflowStore((s) => s.onEdgesChange)
  const onConnect = useWorkflowStore((s) => s.onConnect)
  const setSelectedNodeId = useWorkflowStore((s) => s.setSelectedNodeId)

  const nodeTypes: NodeTypes = useMemo(
    () => ({
      trigger: WorkflowNode,
      code: WorkflowNode,
    }),
    []
  )

  const handleNodeClick: NodeMouseHandler = useCallback(
    (_event, node) => {
      setSelectedNodeId(node.id)
    },
    [setSelectedNodeId]
  )

  const handlePaneClick = useCallback(() => {
    setSelectedNodeId(null)
  }, [setSelectedNodeId])

  return (
    <div style={{ width: '100%', height: '100%' }}>
      <ReactFlow
        nodes={rfNodes}
        edges={rfEdges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeClick={handleNodeClick}
        onPaneClick={handlePaneClick}
        nodeTypes={nodeTypes}
        fitView
        snapToGrid
        snapGrid={[15, 15]}
        deleteKeyCode="Delete"
        defaultEdgeOptions={{ animated: true }}
      >
        <Background gap={15} size={1} color="#f0f0f0" />
        <Controls />
        <MiniMap
          nodeStrokeWidth={3}
          style={{ height: 100, width: 150 }}
          zoomable
          pannable
        />
      </ReactFlow>
    </div>
  )
}

export default WorkflowCanvas
