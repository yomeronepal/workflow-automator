import WorkflowCanvas from './components/WorkflowCanvas'

function App() {
  return (
    <div style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <div style={{ flex: 1 }}>
        <WorkflowCanvas />
      </div>
    </div>
  )
}

export default App
