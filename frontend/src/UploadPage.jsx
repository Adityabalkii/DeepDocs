import { useEffect, useState } from 'react'
import { FileText } from 'lucide-react'
import { listDocuments } from './api/documents'
import UploadPanel from './components/UploadPanel'

function UploadPage() {
  const [documents, setDocuments] = useState([])

  function refresh() {
    listDocuments().then((d) => setDocuments(d.documents)).catch(console.error)
  }
  useEffect(refresh, [])

  return (
    <div className="max-w-3xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Your Documents</h1>
        <p className="text-sm text-gray-500 mt-1">Upload study material to unlock Ask, Summarize, Quiz, and Mind Map.</p>
      </div>

      <UploadPanel onUploadSuccess={refresh} />

      <div className="card p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Library ({documents.length})</h2>
        {documents.length === 0 ? (
          <p className="text-sm text-gray-400 text-center py-8">No documents yet — upload one to get started.</p>
        ) : (
          <div className="space-y-1">
            {documents.map((doc) => (
              <div key={doc.document_id} className="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-gray-50">
                <FileText className="w-4 h-4 text-gray-400 shrink-0" />
                <span className="text-sm font-medium text-gray-800 truncate">{doc.filename}</span>
                <span className="text-xs text-gray-400 ml-auto uppercase tracking-wide">{doc.document_type}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
export default UploadPage