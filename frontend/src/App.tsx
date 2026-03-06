import WorkflowCanvas from './components/WorkflowCanvas'
import Toolbar from './components/Toolbar'
import NodeSidebar from './components/NodeSidebar'

function App() {
  return (
    <div style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Toolbar />
      <div style={{ flex: 1, display: 'flex', overflow: 'hidden' }}>
        <div style={{ flex: 1 }}>
          <WorkflowCanvas />
        </div>
        <NodeSidebar />
      </div>
    </div>
  )
}

export default App
