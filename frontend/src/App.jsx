import { useEffect, useState } from 'react'
import { listDocuments } from './api/documents'

function App() {
  const [status, setStatus] = useState('Connecting to backend...')

  useEffect(() => {
    listDocuments()
      .then((data) => {
        setStatus(`Connected! Documents in storage: ${data.documents.length}`)
      })
      .catch((error) => {
        setStatus(`Connection failed: ${error.message}`)
      })
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-800 mb-4">
          AI Document Intelligence Agent
        </h1>
        <p className="text-lg text-gray-600">{status}</p>
      </div>
    </div>
  )
}

export default App