import WorkflowCanvas from './components/WorkflowCanvas'
import Toolbar from './components/Toolbar'

function App() {
  return (
    <div style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Toolbar />
      <div style={{ flex: 1 }}>
        <WorkflowCanvas />
      </div>
    </div>
  )
}

export default App
