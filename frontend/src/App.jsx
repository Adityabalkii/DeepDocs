import { useEffect, useState } from 'react'
import { listDocuments } from './api/documents'
import UploadPanel from './components/UploadPanel'
import QAPanel from './components/QAPanel'
import ActionsPanel from './components/ActionsPanel'

function App() {
  const [documents, setDocuments] = useState([])
  const [selectedIds, setSelectedIds] = useState([])

  function refreshDocuments() {
    listDocuments()
      .then((data) => setDocuments(data.documents))
      .catch((error) => console.error('Failed to load documents:', error))
  }

  useEffect(() => {
    refreshDocuments()
  }, [])

  function toggleSelected(documentId) {
    setSelectedIds((prev) =>
      prev.includes(documentId)
        ? prev.filter((id) => id !== documentId)
        : [...prev, documentId]
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-10 px-4">
      <div className="max-w-2xl mx-auto space-y-6">
        <h1 className="text-3xl font-bold text-gray-800 text-center">
          AI Document Intelligence Agent
        </h1>

        <UploadPanel onUploadSuccess={refreshDocuments} />

        <QAPanel />

        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-800 mb-4">
            Documents ({documents.length})
          </h2>
          {documents.length === 0 ? (
            <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
          ) : (
            <ul className="space-y-2">
              {documents.map((doc) => (
                <li
                  key={doc.document_id}
                  className="flex items-center gap-3 text-sm text-gray-700 border-b border-gray-100 pb-2 last:border-0"
                >
                  <input
                    type="checkbox"
                    checked={selectedIds.includes(doc.document_id)}
                    onChange={() => toggleSelected(doc.document_id)}
                    className="cursor-pointer"
                  />
                  <span className="font-medium">{doc.filename}</span>
                  <span className="text-gray-400">({doc.document_type})</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <ActionsPanel selectedIds={selectedIds} />
      </div>
    </div>
  )
}

export default App