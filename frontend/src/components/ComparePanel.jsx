import { useEffect, useState } from 'react'
import { listDocuments, compareDocuments } from '../api/documents'

function ComparePanel() {
  const [documents, setDocuments] = useState([])
  const [selectedIds, setSelectedIds] = useState([])
  const [status, setStatus] = useState('idle')
  const [comparison, setComparison] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    listDocuments()
      .then((data) => setDocuments(data.documents))
      .catch((err) => console.error('Failed to load documents:', err))
  }, [])

  function toggleSelected(documentId) {
    setSelectedIds((prev) =>
      prev.includes(documentId) ? prev.filter((id) => id !== documentId) : [...prev, documentId]
    )
  }

  async function handleCompare() {
    if (selectedIds.length < 2) return
    setStatus('loading')
    setError('')
    try {
      const result = await compareDocuments(selectedIds)
      setComparison(result.comparison)
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  return (
    <div className="glass-panel p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Compare Documents</h2>

      {documents.length === 0 ? (
        <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
      ) : (
        <div className="space-y-2">
          {documents.map((doc) => (
            <label
              key={doc.document_id}
              className="flex items-center gap-3 text-sm text-gray-700 border-b border-gray-100 pb-2 last:border-0 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={selectedIds.includes(doc.document_id)}
                onChange={() => toggleSelected(doc.document_id)}
                className="cursor-pointer accent-deep-600"
              />
              <span className="font-medium">{doc.filename}</span>
              <span className="text-gray-400">({doc.document_type})</span>
            </label>
          ))}
        </div>
      )}

      <button
        onClick={handleCompare}
        disabled={selectedIds.length < 2 || status === 'loading'}
        className="mt-4 bg-gradient-to-br from-deep-500 to-deep-700 text-white px-4 py-2.5 rounded-lg font-medium disabled:opacity-40 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
      >
        {status === 'loading' ? 'Comparing...' : `Compare (${selectedIds.length} selected)`}
      </button>

      {selectedIds.length < 2 && (
        <p className="text-xs text-gray-400 mt-2">Select at least 2 documents to compare.</p>
      )}

      {status === 'error' && <p className="mt-3 text-sm text-red-600">Error: {error}</p>}

      {status === 'success' && (
        <div className="mt-4 bg-deep-100 rounded-lg p-4">
          <p className="text-sm text-gray-800 whitespace-pre-wrap">{comparison}</p>
        </div>
      )}
    </div>
  )
}

export default ComparePanel