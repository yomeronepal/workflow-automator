import { Handle, Position, type NodeProps } from 'reactflow'
import useWorkflowStore from '../store/workflowStore'
import type { NodeExecutionResult } from '../types'

interface WorkflowNodeData {
  label: string
  python_code: string
  input_names: string[]
  output_names: string[]
  config: Record<string, unknown>
}

const STATUS_COLORS: Record<string, string> = {
  success: '#22c55e',
  error: '#ef4444',
  skipped: '#9ca3af',
}

const STATUS_BG: Record<string, string> = {
  success: '#f0fdf4',
  error: '#fef2f2',
  skipped: '#f9fafb',
}

const TYPE_BADGES: Record<string, { label: string; color: string }> = {
  trigger: { label: 'TRG', color: '#8b5cf6' },
  code: { label: 'CODE', color: '#3b82f6' },
}

function useNodeResult(nodeId: string): NodeExecutionResult | undefined {
  return useWorkflowStore((s) => {
    if (!s.runResult) return undefined
    return s.runResult.node_results.find((r) => r.node_id === nodeId)
  })
}

function InputHandles({ names }: { names: string[] }) {
  const count = names.length
  return (
    <>
      {names.map((name, i) => (
        <Handle
          key={`in-${name}`}
          type="target"
          position={Position.Left}
          id={name}
          style={{
            top: `${((i + 1) / (count + 1)) * 100}%`,
            background: '#6366f1',
            width: 10,
            height: 10,
            border: '2px solid white',
          }}
          title={name}
        />
      ))}
    </>
  )
}

function OutputHandles({ names }: { names: string[] }) {
  const count = names.length
  return (
    <>
      {names.map((name, i) => (
        <Handle
          key={`out-${name}`}
          type="source"
          position={Position.Right}
          id={name}
          style={{
            top: `${((i + 1) / (count + 1)) * 100}%`,
            background: '#f59e0b',
            width: 10,
            height: 10,
            border: '2px solid white',
          }}
          title={name}
        />
      ))}
    </>
  )
}

function TypeBadge({ nodeType }: { nodeType: string }) {
  const badge = TYPE_BADGES[nodeType] ?? TYPE_BADGES.code
  return (
    <span
      style={{
        fontSize: 9,
        fontWeight: 700,
        color: 'white',
        background: badge.color,
        padding: '1px 6px',
        borderRadius: 4,
        letterSpacing: 0.5,
      }}
    >
      {badge.label}
    </span>
  )
}

function StatusLabel({ result }: { result: NodeExecutionResult }) {
  const color = STATUS_COLORS[result.status] ?? '#9ca3af'
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: 4,
        marginTop: 4,
        fontSize: 10,
      }}
    >
      <span
        style={{
          width: 6,
          height: 6,
          borderRadius: '50%',
          background: color,
        }}
      />
      <span style={{ color, fontWeight: 600, textTransform: 'capitalize' }}>
        {result.status}
      </span>
      <span style={{ color: '#94a3b8', marginLeft: 'auto' }}>
        {result.duration_ms}ms
      </span>
    </div>
  )
}

function WorkflowNode({ id, type, data }: NodeProps<WorkflowNodeData>) {
  const result = useNodeResult(id)
  const statusColor = result ? STATUS_COLORS[result.status] : undefined
  const bgColor = result ? STATUS_BG[result.status] : 'white'

  return (
    <div
      style={{
        background: bgColor,
        border: statusColor ? `3px solid ${statusColor}` : '2px solid #e5e7eb',
        borderRadius: 8,
        padding: '8px 14px',
        minWidth: 140,
        fontSize: 13,
        fontFamily: 'system-ui, sans-serif',
        boxShadow: statusColor
          ? `0 0 8px ${statusColor}40`
          : '0 1px 4px rgba(0,0,0,0.1)',
        position: 'relative',
        transition: 'all 0.3s ease',
      }}
    >
      <InputHandles names={data.input_names} />

      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 2 }}>
        <TypeBadge nodeType={type ?? 'code'} />
        <span
          style={{
            fontWeight: 600,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}
        >
          {data.label}
        </span>
      </div>

      <div style={{ fontSize: 10, color: '#9ca3af' }}>
        {data.input_names.length > 0 && (
          <span>in: {data.input_names.join(', ')}</span>
        )}
        {data.input_names.length > 0 && data.output_names.length > 0 && ' | '}
        {data.output_names.length > 0 && (
          <span>out: {data.output_names.join(', ')}</span>
        )}
      </div>

      {result && <StatusLabel result={result} />}

      <OutputHandles names={data.output_names} />
    </div>
  )
}

export default WorkflowNode
