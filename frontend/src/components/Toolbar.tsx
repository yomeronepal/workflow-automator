import { useState } from 'react'
import useWorkflowStore from '../store/workflowStore'
import WorkflowList from './WorkflowList'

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

const STATUS_DOTS: Record<string, string> = {
  success: '#22c55e',
  error: '#ef4444',
  skipped: '#9ca3af',
}

function RunSummary() {
  const runResult = useWorkflowStore((s) => s.runResult)
  const clearRunResult = useWorkflowStore((s) => s.clearRunResult)

  if (!runResult) return null

  const counts = { success: 0, error: 0, skipped: 0 }
  for (const nr of runResult.node_results) {
    if (nr.status in counts) {
      counts[nr.status as keyof typeof counts] += 1
    }
  }

  return (
    <>
      <div style={divider} />
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 11 }}>
        {Object.entries(counts).map(([status, count]) =>
          count > 0 ? (
            <span key={status} style={{ display: 'flex', alignItems: 'center', gap: 3 }}>
              <span
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: '50%',
                  background: STATUS_DOTS[status],
                }}
              />
              {count} {status}
            </span>
          ) : null
        )}
      </div>
      <button style={makeBtn('#475569')} onClick={clearRunResult}>
        Clear
      </button>
    </>
  )
}

function Toolbar() {
  const [listOpen, setListOpen] = useState(false)
  const workflowName = useWorkflowStore((s) => s.workflowName)
  const setWorkflowName = useWorkflowStore((s) => s.setWorkflowName)
  const addNode = useWorkflowStore((s) => s.addNode)
  const saveWorkflow = useWorkflowStore((s) => s.saveWorkflow)
  const runWorkflow = useWorkflowStore((s) => s.runWorkflow)
  const resetWorkflow = useWorkflowStore((s) => s.resetWorkflow)
  const isRunning = useWorkflowStore((s) => s.isRunning)
  const isSaving = useWorkflowStore((s) => s.isSaving)
  const workflowId = useWorkflowStore((s) => s.workflowId)

  const handleSave = () => {
    saveWorkflow().catch(console.error)
  }

  const handleRun = () => {
    runWorkflow().catch(console.error)
  }

  const rfNodes = useWorkflowStore((s) => s.rfNodes)
  const hasNodes = rfNodes.length > 0
  const canRun = hasNodes && !isRunning

  return (
    <>
      <div style={toolbarStyle}>
        <span style={{ fontWeight: 700, fontSize: 15, letterSpacing: -0.5 }}>FlowForge</span>

        <div style={divider} />

        <button style={makeBtn('#475569')} onClick={resetWorkflow}>
          New
        </button>
        <button style={makeBtn('#475569')} onClick={() => setListOpen(true)}>
          Load
        </button>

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
          title={!hasNodes ? 'Add nodes first' : ''}
        >
          {isRunning ? 'Running...' : 'Run'}
        </button>

        <RunSummary />
      </div>

      <WorkflowList open={listOpen} onClose={() => setListOpen(false)} />
    </>
  )
}

export default Toolbar
