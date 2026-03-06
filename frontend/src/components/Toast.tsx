import { useEffect, useState, useCallback } from 'react'

interface ToastMessage {
  id: number
  text: string
  type: 'success' | 'error' | 'info'
}

let nextId = 0
let addToastFn: ((text: string, type: ToastMessage['type']) => void) | null = null

export function showToast(text: string, type: ToastMessage['type'] = 'info') {
  addToastFn?.(text, type)
}

const TYPE_STYLES: Record<string, React.CSSProperties> = {
  success: { background: '#22c55e', color: 'white' },
  error: { background: '#ef4444', color: 'white' },
  info: { background: '#3b82f6', color: 'white' },
}

function ToastItem({ msg, onDismiss }: { msg: ToastMessage; onDismiss: () => void }) {
  useEffect(() => {
    const timer = setTimeout(onDismiss, 4000)
    return () => clearTimeout(timer)
  }, [onDismiss])

  return (
    <div
      style={{
        ...TYPE_STYLES[msg.type],
        padding: '8px 16px',
        borderRadius: 6,
        fontSize: 13,
        fontFamily: 'system-ui, sans-serif',
        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
        display: 'flex',
        alignItems: 'center',
        gap: 8,
        animation: 'slideIn 0.2s ease',
      }}
    >
      <span style={{ flex: 1 }}>{msg.text}</span>
      <button
        onClick={onDismiss}
        style={{
          background: 'none',
          border: 'none',
          color: 'inherit',
          cursor: 'pointer',
          fontSize: 14,
          padding: 0,
          opacity: 0.7,
        }}
      >
        x
      </button>
    </div>
  )
}

function ToastContainer() {
  const [toasts, setToasts] = useState<ToastMessage[]>([])

  const addToast = useCallback((text: string, type: ToastMessage['type']) => {
    const id = nextId++
    setToasts((prev) => [...prev, { id, text, type }])
  }, [])

  const removeToast = useCallback((id: number) => {
    setToasts((prev) => prev.filter((t) => t.id !== id))
  }, [])

  useEffect(() => {
    addToastFn = addToast
    return () => { addToastFn = null }
  }, [addToast])

  return (
    <div
      style={{
        position: 'fixed',
        top: 56,
        right: 16,
        zIndex: 2000,
        display: 'flex',
        flexDirection: 'column',
        gap: 8,
      }}
    >
      {toasts.map((msg) => (
        <ToastItem key={msg.id} msg={msg} onDismiss={() => removeToast(msg.id)} />
      ))}
    </div>
  )
}

export default ToastContainer
