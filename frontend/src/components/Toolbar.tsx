import useWorkflowStore from '../store/workflowStore'

const toolbarStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: 10,
  padding: '8px 16px',
  background: '#1e293b',
  color: 'white',
  fontFamily: 'system-ui, sans-serif',
  fontSize: 13,
  borderBottom: '1px solid #334155',
}

const inputStyle: React.CSSProperties = {
  background: '#334155',
  border: '1px solid #475569',
  borderRadius: 4,
  color: 'white',
  padding: '4px 8px',
  fontSize: 13,
  width: 180,
}

const btnBase: React.CSSProperties = {
  padding: '5px 12px',
  borderRadius: 4,
  border: 'none',
  fontSize: 12,
  fontWeight: 600,
  cursor: 'pointer',
  transition: 'opacity 0.15s',
}

function makeBtn(bg: string, color = 'white'): React.CSSProperties {
  return { ...btnBase, background: bg, color }
}

const divider: React.CSSProperties = {
  width: 1,
  height: 20,
  background: '#475569',
}

function Toolbar() {
  const workflowName = useWorkflowStore((s) => s.workflowName)
  const setWorkflowName = useWorkflowStore((s) => s.setWorkflowName)
  const addNode = useWorkflowStore((s) => s.addNode)
  const saveWorkflow = useWorkflowStore((s) => s.saveWorkflow)
  const runWorkflow = useWorkflowStore((s) => s.runWorkflow)
  const isRunning = useWorkflowStore((s) => s.isRunning)
  const isSaving = useWorkflowStore((s) => s.isSaving)
  const workflowId = useWorkflowStore((s) => s.workflowId)

  const handleSave = () => {
    saveWorkflow().catch(console.error)
  }

  const handleRun = () => {
    runWorkflow().catch(console.error)
  }

  const canRun = !!workflowId && !isRunning

  return (
    <div style={toolbarStyle}>
      <span style={{ fontWeight: 700, fontSize: 15, letterSpacing: -0.5 }}>FlowForge</span>

      <div style={divider} />

      <input
        style={inputStyle}
        value={workflowName}
        onChange={(e) => setWorkflowName(e.target.value)}
        placeholder="Workflow name"
      />

      <div style={divider} />

      <button style={makeBtn('#8b5cf6')} onClick={() => addNode('trigger')}>
        + Trigger
      </button>
      <button style={makeBtn('#3b82f6')} onClick={() => addNode('code')}>
        + Code
      </button>

      <div style={divider} />

      <button
        style={makeBtn(isSaving ? '#64748b' : '#10b981')}
        onClick={handleSave}
        disabled={isSaving}
      >
        {isSaving ? 'Saving...' : 'Save'}
      </button>

      <button
        style={makeBtn(canRun ? '#f59e0b' : '#64748b', canRun ? 'black' : '#94a3b8')}
        onClick={handleRun}
        disabled={!canRun}
        title={!workflowId ? 'Save workflow first' : ''}
      >
        {isRunning ? 'Running...' : 'Run'}
      </button>
    </div>
  )
}

export default Toolbar
