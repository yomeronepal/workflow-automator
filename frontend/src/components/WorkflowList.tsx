import { useEffect, useState, useCallback } from 'react'
import useWorkflowStore from '../store/workflowStore'
import type { WorkflowResponse } from '../types'
import apiClient from '../api/client'

const overlayStyle: React.CSSProperties = {
  position: 'fixed',
  inset: 0,
  background: 'rgba(0,0,0,0.5)',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  zIndex: 1000,
  fontFamily: 'system-ui, sans-serif',
}

const panelStyle: React.CSSProperties = {
  background: 'white',
  borderRadius: 8,
  padding: 20,
  width: 420,
  maxHeight: '70vh',
  display: 'flex',
  flexDirection: 'column',
  boxShadow: '0 8px 30px rgba(0,0,0,0.2)',
}

const headerStyle: React.CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'center',
  marginBottom: 12,
}

const itemStyle: React.CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'space-between',
  padding: '8px 10px',
  borderRadius: 6,
  cursor: 'pointer',
  border: '1px solid #e2e8f0',
  marginBottom: 6,
  transition: 'background 0.15s',
}

const btnStyle: React.CSSProperties = {
  padding: '4px 10px',
  borderRadius: 4,
  border: 'none',
  fontSize: 11,
  fontWeight: 600,
  cursor: 'pointer',
}

function WorkflowList({
  open,
  onClose,
}: {
  open: boolean
  onClose: () => void
}) {
  const [workflows, setWorkflows] = useState<WorkflowResponse[]>([])
  const [loading, setLoading] = useState(false)
  const loadWorkflow = useWorkflowStore((s) => s.loadWorkflow)

  const fetchList = useCallback(async () => {
    setLoading(true)
    try {
      const resp = await apiClient.get<WorkflowResponse[]>('/workflows/')
      setWorkflows(resp.data)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    if (open) fetchList()
  }, [open, fetchList])

  const handleSelect = useCallback(
    async (id: string) => {
      await loadWorkflow(id)
      onClose()
    },
    [loadWorkflow, onClose]
  )

  const handleDelete = useCallback(
    async (id: string, e: React.MouseEvent) => {
      e.stopPropagation()
      await apiClient.delete(`/workflows/${id}`)
      setWorkflows((prev) => prev.filter((w) => w.id !== id))
    },
    []
  )

  if (!open) return null

  return (
    <div style={overlayStyle} onClick={onClose}>
      <div style={panelStyle} onClick={(e) => e.stopPropagation()}>
        <div style={headerStyle}>
          <span style={{ fontWeight: 700, fontSize: 16 }}>Load Workflow</span>
          <button
            style={{ ...btnStyle, background: '#e2e8f0', color: '#475569' }}
            onClick={onClose}
          >
            Close
          </button>
        </div>

        <div style={{ overflow: 'auto', flex: 1 }}>
          {loading && <div style={{ color: '#94a3b8', textAlign: 'center', padding: 20 }}>Loading...</div>}

          {!loading && workflows.length === 0 && (
            <div style={{ color: '#94a3b8', textAlign: 'center', padding: 20 }}>
              No saved workflows
            </div>
          )}

          {workflows.map((wf) => (
            <div
              key={wf.id}
              style={itemStyle}
              onClick={() => handleSelect(wf.id)}
              onMouseEnter={(e) => { e.currentTarget.style.background = '#f8fafc' }}
              onMouseLeave={(e) => { e.currentTarget.style.background = 'white' }}
            >
              <div>
                <div style={{ fontWeight: 600, fontSize: 13 }}>{wf.name}</div>
                <div style={{ fontSize: 10, color: '#94a3b8' }}>
                  {wf.nodes.length} nodes · {wf.edges.length} edges ·{' '}
                  {new Date(wf.updated_at).toLocaleDateString()}
                </div>
              </div>
              <button
                style={{ ...btnStyle, background: '#fef2f2', color: '#dc2626' }}
                onClick={(e) => handleDelete(wf.id, e)}
              >
                Delete
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default WorkflowList
