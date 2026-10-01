import { useEffect, useState } from 'react'
import { Loader2 } from 'lucide-react'
import { listDocuments, compareDocuments } from '../api/documents'

const BUTTON_STYLE = { backgroundColor: '#4f46e5', color: '#ffffff' }
const BUTTON_CLASS =
  'px-5 py-2.5 rounded-lg font-medium text-sm hover:opacity-90 transition-opacity disabled:opacity-40 disabled:cursor-not-allowed'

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
      prev.includes(documentId)
        ? prev.filter((id) => id !== documentId)
        : [...prev, documentId]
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
    <div className="max-w-3xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Compare Documents</h1>
        <p className="text-sm text-gray-500 mt-1">
          Select two or more documents to see how they are similar and different.
        </p>
      </div>

      {documents.length === 0 ? (
        <div className="card p-10 text-center text-sm text-gray-400">
          Upload a document first.
        </div>
      ) : (
        <div className="card p-6">
          <div className="space-y-1 mb-5">
            {documents.map((doc) => (
              <label
                key={doc.document_id}
                className="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-gray-50 cursor-pointer"
              >
                <input
                  type="checkbox"
                  checked={selectedIds.includes(doc.document_id)}
                  onChange={() => toggleSelected(doc.document_id)}
                  className="cursor-pointer"
                  style={{ accentColor: '#4f46e5' }}
                />
                <span className="text-sm font-medium text-gray-800">{doc.filename}</span>
                <span className="text-xs text-gray-400 ml-auto uppercase tracking-wide">
                  {doc.document_type}
                </span>
              </label>
            ))}
          </div>

          <button
            onClick={handleCompare}
            disabled={selectedIds.length < 2 || status === 'loading'}
            className={BUTTON_CLASS}
            style={BUTTON_STYLE}
          >
            {status === 'loading' ? (
              <span className="flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin" /> Comparing...
              </span>
            ) : (
              `Compare (${selectedIds.length} selected)`
            )}
          </button>

          {selectedIds.length < 2 && (
            <p className="text-xs text-gray-400 mt-2">Select at least 2 documents to compare.</p>
          )}

          {status === 'error' && <p className="mt-3 text-sm text-red-600">{error}</p>}

          {status === 'success' && (
            <div className="mt-5 rounded-lg p-4" style={{ backgroundColor: '#eef2ff' }}>
              <p className="text-sm text-gray-800 whitespace-pre-wrap">{comparison}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default ComparePanel