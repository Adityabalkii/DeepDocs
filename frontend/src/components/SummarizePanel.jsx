import { useEffect, useState } from 'react'
import { listDocuments, summarizeDocument } from '../api/documents'

function SummarizePanel() {
  const [documents, setDocuments] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [status, setStatus] = useState('idle') // idle | loading | success | error
  const [summary, setSummary] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    listDocuments()
      .then((data) => setDocuments(data.documents))
      .catch((err) => console.error('Failed to load documents:', err))
  }, [])

  async function handleSummarize() {
    if (!selectedId) return
    setStatus('loading')
    setError('')
    try {
      const result = await summarizeDocument(selectedId)
      setSummary(result.summary)
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  return (
    <div className="glass-panel p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Summarize a Document</h2>

      {documents.length === 0 ? (
        <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
      ) : (
        <div className="space-y-3">
          <select
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
          >
            <option value="">Choose a document...</option>
            {documents.map((doc) => (
              <option key={doc.document_id} value={doc.document_id}>
                {doc.filename}
              </option>
            ))}
          </select>

          <button
            onClick={handleSummarize}
            disabled={!selectedId || status === 'loading'}
            className="bg-gradient-to-br from-deep-500 to-deep-700 text-white px-4 py-2.5 rounded-lg font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
          >
            {status === 'loading' ? 'Summarizing...' : 'Summarize'}
          </button>
        </div>
      )}

      {status === 'error' && <p className="mt-3 text-sm text-red-600">Error: {error}</p>}

      {status === 'success' && (
        <div className="mt-4 bg-deep-100 rounded-lg p-4">
          <p className="text-sm text-gray-800 whitespace-pre-wrap">{summary}</p>
        </div>
      )}
    </div>
  )
}

export default SummarizePanel