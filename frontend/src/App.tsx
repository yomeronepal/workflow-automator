import { useEffect } from 'react'
import WorkflowCanvas from './components/WorkflowCanvas'
import Toolbar from './components/Toolbar'
import NodeSidebar from './components/NodeSidebar'
import ToastContainer from './components/Toast'
import useWorkflowStore from './store/workflowStore'

function useKeyboardShortcuts() {
  const saveWorkflow = useWorkflowStore((s) => s.saveWorkflow)

  useEffect(() => {
    function handleKeyDown(e: KeyboardEvent) {
      const isSaveShortcut = (e.ctrlKey || e.metaKey) && e.key === 's'
      if (!isSaveShortcut) return
      e.preventDefault()
      saveWorkflow()
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [saveWorkflow])
}

function App() {
  useKeyboardShortcuts()

  return (
    <div style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Toolbar />
      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        <div style={{ flex: 1 }}>
          <WorkflowCanvas />
        </div>
        <NodeSidebar />
      </div>
      <ToastContainer />
    </div>
  )
}

export default App
