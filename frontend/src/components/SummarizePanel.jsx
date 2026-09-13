import { useEffect, useState } from 'react'
import { listDocuments, summarizeDocument } from '../api/documents'

const MODES = [
  { key: 'tldr', label: 'TL;DR' },
  { key: 'notes', label: 'Notes' },
  { key: 'deep_dive', label: 'Deep Dive' },
]

function SummarizePanel() {
  const [documents, setDocuments] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [activeMode, setActiveMode] = useState('tldr')
  const [status, setStatus] = useState('idle') // idle | loading | success | error
  const [error, setError] = useState('')

  // Per-mode results cached in component state, keyed by mode, so
  // switching tabs after the first generation for a document doesn't
  // even need to hit the backend again this session.
  const [resultsByMode, setResultsByMode] = useState({})

  useEffect(() => {
    listDocuments()
      .then((data) => setDocuments(data.documents))
      .catch((err) => console.error('Failed to load documents:', err))
  }, [])

  // Reset local cache whenever the selected document changes, since
  // cached results belong to the previously selected document.
  useEffect(() => {
    setResultsByMode({})
    setStatus('idle')
  }, [selectedId])

  async function loadMode(mode) {
    setActiveMode(mode)

    if (!selectedId) return

    // Already have this mode's result in local state — no fetch needed.
    if (resultsByMode[mode]) {
      setStatus('success')
      return
    }

    setStatus('loading')
    setError('')
    try {
      const result = await summarizeDocument(selectedId, mode)
      setResultsByMode((prev) => ({ ...prev, [mode]: result.summary }))
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  function handleDocumentChange(documentId) {
    setSelectedId(documentId)
  }

  function handleGenerate() {
    loadMode(activeMode)
  }

  const currentResult = resultsByMode[activeMode]

  return (
    <div className="glass-panel p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Summarize a Document</h2>

      {documents.length === 0 ? (
        <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
      ) : (
        <div className="space-y-4">
          <select
            value={selectedId}
            onChange={(e) => handleDocumentChange(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
          >
            <option value="">Choose a document...</option>
            {documents.map((doc) => (
              <option key={doc.document_id} value={doc.document_id}>
                {doc.filename}
              </option>
            ))}
          </select>

          <div className="flex gap-1 bg-gray-100 rounded-lg p-1 w-fit">
            {MODES.map((m) => (
              <button
                key={m.key}
                onClick={() => loadMode(m.key)}
                disabled={!selectedId}
                className={`px-4 py-1.5 text-sm rounded-md font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed ${
                  activeMode === m.key
                    ? 'bg-white text-deep-700 shadow'
                    : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>

          {selectedId && !currentResult && status !== 'loading' && (
            <button
              onClick={handleGenerate}
              className="bg-gradient-to-br from-deep-500 to-deep-700 text-white px-4 py-2.5 rounded-lg font-medium hover:opacity-90 transition-opacity"
            >
              Generate {MODES.find((m) => m.key === activeMode)?.label}
            </button>
          )}
        </div>
      )}

      {status === 'loading' && (
        <p className="mt-4 text-sm text-gray-500">Generating (this may take a moment)...</p>
      )}

      {status === 'error' && <p className="mt-4 text-sm text-red-600">Error: {error}</p>}

      {status === 'success' && currentResult && (
        <div className="mt-4 bg-deep-100 rounded-lg p-4">
          <p className="text-sm text-gray-800 whitespace-pre-wrap">{currentResult}</p>
        </div>
      )}
    </div>
  )
}

export default SummarizePanel