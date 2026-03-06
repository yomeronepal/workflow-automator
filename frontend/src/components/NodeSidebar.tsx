import { useState, useCallback } from 'react'
import CodeMirror from '@uiw/react-codemirror'
import { python } from '@codemirror/lang-python'
import { oneDark } from '@codemirror/theme-one-dark'
import useWorkflowStore from '../store/workflowStore'

const sidebarStyle: React.CSSProperties = {
  width: 360,
  background: '#f8fafc',
  borderLeft: '1px solid #e2e8f0',
  display: 'flex',
  flexDirection: 'column',
  fontFamily: 'system-ui, sans-serif',
  fontSize: 13,
  overflow: 'hidden',
}

const headerStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'space-between',
  padding: '10px 14px',
  borderBottom: '1px solid #e2e8f0',
  fontWeight: 700,
  fontSize: 14,
}

const sectionStyle: React.CSSProperties = {
  padding: '10px 14px',
  borderBottom: '1px solid #e2e8f0',
}

const labelStyle: React.CSSProperties = {
  fontSize: 11,
  fontWeight: 600,
  color: '#64748b',
  marginBottom: 4,
  textTransform: 'uppercase' as const,
  letterSpacing: 0.5,
}

const inputStyle: React.CSSProperties = {
  width: '100%',
  padding: '5px 8px',
  border: '1px solid #cbd5e1',
  borderRadius: 4,
  fontSize: 13,
  boxSizing: 'border-box',
}

const tagContainerStyle: React.CSSProperties = {
  display: 'flex',
  flexWrap: 'wrap',
  gap: 4,
  marginTop: 4,
}

const tagStyle: React.CSSProperties = {
  display: 'inline-flex',
  alignItems: 'center',
  gap: 4,
  background: '#e2e8f0',
  borderRadius: 4,
  padding: '2px 8px',
  fontSize: 11,
}

const closeBtnStyle: React.CSSProperties = {
  background: 'none',
  border: 'none',
  cursor: 'pointer',
  fontSize: 16,
  color: '#64748b',
  padding: 0,
  lineHeight: 1,
}

const removeBtnStyle: React.CSSProperties = {
  background: 'none',
  border: 'none',
  cursor: 'pointer',
  fontSize: 12,
  color: '#94a3b8',
  padding: 0,
  lineHeight: 1,
}

const addBtnStyle: React.CSSProperties = {
  background: '#e2e8f0',
  border: 'none',
  borderRadius: 4,
  padding: '2px 8px',
  fontSize: 11,
  cursor: 'pointer',
  color: '#475569',
}

const deleteBtnStyle: React.CSSProperties = {
  margin: '10px 14px',
  padding: '6px 12px',
  background: '#ef4444',
  color: 'white',
  border: 'none',
  borderRadius: 4,
  fontSize: 12,
  fontWeight: 600,
  cursor: 'pointer',
}

function HandleEditor({
  label,
  names,
  onAdd,
  onRemove,
}: {
  label: string
  names: string[]
  onAdd: (name: string) => void
  onRemove: (name: string) => void
}) {
  const [draft, setDraft] = useState('')

  const handleAdd = useCallback(() => {
    const trimmed = draft.trim()
    if (!trimmed || names.includes(trimmed)) return
    onAdd(trimmed)
    setDraft('')
  }, [draft, names, onAdd])

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === 'Enter') handleAdd()
    },
    [handleAdd]
  )

  return (
    <div style={sectionStyle}>
      <div style={labelStyle}>{label}</div>
      <div style={tagContainerStyle}>
        {names.map((name) => (
          <span key={name} style={tagStyle}>
            {name}
            <button style={removeBtnStyle} onClick={() => onRemove(name)}>
              x
            </button>
          </span>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 4, marginTop: 6 }}>
        <input
          style={{ ...inputStyle, flex: 1 }}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={`Add ${label.toLowerCase()}...`}
        />
        <button style={addBtnStyle} onClick={handleAdd}>
          +
        </button>
      </div>
    </div>
  )
}

function TriggerPayloadEditor({
  config,
  onChange,
}: {
  config: Record<string, unknown>
  onChange: (config: Record<string, unknown>) => void
}) {
  const payloadStr = JSON.stringify(config.payload ?? {}, null, 2)
  const [draft, setDraft] = useState(payloadStr)
  const [error, setError] = useState<string | null>(null)

  const handleBlur = useCallback(() => {
    try {
      const parsed = JSON.parse(draft)
      onChange({ ...config, payload: parsed })
      setError(null)
    } catch {
      setError('Invalid JSON')
    }
  }, [draft, config, onChange])

  return (
    <div style={sectionStyle}>
      <div style={labelStyle}>Trigger Payload (JSON)</div>
      <textarea
        style={{
          ...inputStyle,
          minHeight: 80,
          fontFamily: 'monospace',
          fontSize: 12,
          resize: 'vertical',
        }}
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        onBlur={handleBlur}
      />
      {error && <div style={{ color: '#ef4444', fontSize: 11, marginTop: 2 }}>{error}</div>}
    </div>
  )
}

function CodeEditor({
  code,
  onChange,
}: {
  code: string
  onChange: (code: string) => void
}) {
  return (
    <div style={{ ...sectionStyle, flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <div style={labelStyle}>Python Code</div>
      <div style={{ flex: 1, overflow: 'auto', borderRadius: 4, border: '1px solid #cbd5e1' }}>
        <CodeMirror
          value={code}
          onChange={onChange}
          extensions={[python()]}
          theme={oneDark}
          minHeight="120px"
          basicSetup={{
            lineNumbers: true,
            foldGutter: false,
            highlightActiveLine: true,
          }}
        />
      </div>
    </div>
  )
}

function ResultPanel({ nodeId }: { nodeId: string }) {
  const getNodeResult = useWorkflowStore((s) => s.getNodeResult)
  const result = getNodeResult(nodeId)
  if (!result) return null

  const statusColors: Record<string, string> = {
    success: '#22c55e',
    error: '#ef4444',
    skipped: '#9ca3af',
  }

  return (
    <div style={sectionStyle}>
      <div style={labelStyle}>Execution Result</div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6 }}>
        <span
          style={{
            width: 8,
            height: 8,
            borderRadius: '50%',
            background: statusColors[result.status] ?? '#9ca3af',
          }}
        />
        <span style={{ fontWeight: 600, textTransform: 'capitalize' }}>{result.status}</span>
        <span style={{ color: '#94a3b8', marginLeft: 'auto', fontSize: 11 }}>
          {result.duration_ms}ms
        </span>
      </div>
      {result.output_data && (
        <pre
          style={{
            background: '#1e293b',
            color: '#e2e8f0',
            padding: 8,
            borderRadius: 4,
            fontSize: 11,
            overflow: 'auto',
            maxHeight: 120,
            margin: '4px 0',
          }}
        >
          {JSON.stringify(result.output_data, null, 2)}
        </pre>
      )}
      {result.stderr && (
        <pre
          style={{
            background: '#fef2f2',
            color: '#dc2626',
            padding: 8,
            borderRadius: 4,
            fontSize: 11,
            overflow: 'auto',
            maxHeight: 100,
            margin: '4px 0',
          }}
        >
          {result.stderr}
        </pre>
      )}
    </div>
  )
}

function NodeSidebar() {
  const selectedNodeId = useWorkflowStore((s) => s.selectedNodeId)
  const rfNodes = useWorkflowStore((s) => s.rfNodes)
  const updateNodeData = useWorkflowStore((s) => s.updateNodeData)
  const removeNode = useWorkflowStore((s) => s.removeNode)
  const setSelectedNodeId = useWorkflowStore((s) => s.setSelectedNodeId)

  if (!selectedNodeId) return null

  const node = rfNodes.find((n) => n.id === selectedNodeId)
  if (!node) return null

  const { label, python_code, input_names, output_names, config } = node.data
  const isTrigger = node.type === 'trigger'

  const update = (data: Record<string, unknown>) => updateNodeData(selectedNodeId, data)

  return (
    <div style={sidebarStyle}>
      <div style={headerStyle}>
        <span>{isTrigger ? 'Trigger Node' : 'Code Node'}</span>
        <button style={closeBtnStyle} onClick={() => setSelectedNodeId(null)}>
          x
        </button>
      </div>

      <div style={sectionStyle}>
        <div style={labelStyle}>Label</div>
        <input
          style={inputStyle}
          value={label}
          onChange={(e) => update({ label: e.target.value })}
        />
      </div>

      {!isTrigger && (
        <HandleEditor
          label="Inputs"
          names={input_names}
          onAdd={(name) => update({ input_names: [...input_names, name] })}
          onRemove={(name) => update({ input_names: input_names.filter((n: string) => n !== name) })}
        />
      )}

      <HandleEditor
        label="Outputs"
        names={output_names}
        onAdd={(name) => update({ output_names: [...output_names, name] })}
        onRemove={(name) => update({ output_names: output_names.filter((n: string) => n !== name) })}
      />

      {isTrigger && (
        <TriggerPayloadEditor config={config} onChange={(c) => update({ config: c })} />
      )}

      {!isTrigger && (
        <CodeEditor code={python_code} onChange={(code) => update({ python_code: code })} />
      )}

      <ResultPanel nodeId={selectedNodeId} />

      <button style={deleteBtnStyle} onClick={() => removeNode(selectedNodeId)}>
        Delete Node
      </button>
    </div>
  )
}

export default NodeSidebar
