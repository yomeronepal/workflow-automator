import { memo } from 'react'
import { Handle, Position, type NodeProps } from 'reactflow'
import useWorkflowStore from '../store/workflowStore'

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

const TYPE_BADGES: Record<string, { label: string; color: string }> = {
  trigger: { label: 'TRG', color: '#8b5cf6' },
  code: { label: 'CODE', color: '#3b82f6' },
}

function getStatusBorder(nodeId: string): string {
  const result = useWorkflowStore.getState().getNodeResult(nodeId)
  if (!result) return '2px solid #e5e7eb'
  return `3px solid ${STATUS_COLORS[result.status] ?? '#e5e7eb'}`
}

function getStatusDot(nodeId: string): string | null {
  const result = useWorkflowStore.getState().getNodeResult(nodeId)
  if (!result) return null
  return STATUS_COLORS[result.status] ?? null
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

function WorkflowNode({ id, type, data }: NodeProps<WorkflowNodeData>) {
  const statusDot = getStatusDot(id)

  return (
    <div
      style={{
        background: 'white',
        border: getStatusBorder(id),
        borderRadius: 8,
        padding: '8px 14px',
        minWidth: 140,
        fontSize: 13,
        fontFamily: 'system-ui, sans-serif',
        boxShadow: '0 1px 4px rgba(0,0,0,0.1)',
        position: 'relative',
      }}
    >
      <InputHandles names={data.input_names} />

      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
        <TypeBadge nodeType={type ?? 'code'} />
        <span style={{ fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
          {data.label}
        </span>
        {statusDot && (
          <span
            style={{
              width: 8,
              height: 8,
              borderRadius: '50%',
              background: statusDot,
              marginLeft: 'auto',
              flexShrink: 0,
            }}
          />
        )}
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

      <OutputHandles names={data.output_names} />
    </div>
  )
}

export default memo(WorkflowNode)
