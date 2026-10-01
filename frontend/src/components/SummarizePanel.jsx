import { useEffect, useState } from 'react'
import { Loader2 } from 'lucide-react'
import { listDocuments, summarizeDocument } from '../api/documents'
import { Select } from './ui/Input'
import Button from './ui/Button'

const MODES = [
  { key: 'tldr', label: 'TL;DR' },
  { key: 'notes', label: 'Notes' },
  { key: 'deep_dive', label: 'Deep Dive' },
]

function SummarizePanel() {
  const [documents, setDocuments] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [activeMode, setActiveMode] = useState('tldr')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')
  const [resultsByMode, setResultsByMode] = useState({})

  useEffect(() => {
    listDocuments().then((d) => setDocuments(d.documents)).catch(console.error)
  }, [])
  useEffect(() => { setResultsByMode({}); setStatus('idle') }, [selectedId])

  async function loadMode(mode) {
    setActiveMode(mode)
    if (!selectedId) return
    if (resultsByMode[mode]) { setStatus('success'); return }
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

  const currentResult = resultsByMode[activeMode]

  return (
    <div className="max-w-3xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Summarize</h1>
        <p className="text-sm text-gray-500 mt-1">Three depths, generated once and cached.</p>
      </div>

      {documents.length === 0 ? (
        <div className="card p-10 text-center text-sm text-gray-400">Upload a document first.</div>
      ) : (
        <div className="card p-6">
          <Select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="mb-4">
            <option value="">Choose a document...</option>
            {documents.map((d) => <option key={d.document_id} value={d.document_id}>{d.filename}</option>)}
          </Select>

          <div className="flex gap-1 bg-gray-100 rounded-lg p-1 w-fit mb-4">
            {MODES.map((m) => (
              <button
                key={m.key}
                onClick={() => loadMode(m.key)}
                disabled={!selectedId}
                className={`px-4 py-1.5 text-sm rounded-md font-medium transition-colors disabled:opacity-40 ${
                  activeMode === m.key ? 'bg-white text-accent-700 shadow-sm' : 'text-gray-500 hover:text-gray-700'
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>

          {selectedId && !currentResult && status !== 'loading' && (
            <Button onClick={() => loadMode(activeMode)}>Generate {MODES.find((m) => m.key === activeMode)?.label}</Button>
          )}
          {status === 'loading' && <p className="flex items-center gap-2 text-sm text-gray-500"><Loader2 className="w-4 h-4 animate-spin" /> Generating...</p>}
          {status === 'error' && <p className="text-sm text-red-600">{error}</p>}
          {status === 'success' && currentResult && (
            <div className="bg-accent-50 rounded-lg p-4 mt-2">
              <p className="text-sm text-gray-800 whitespace-pre-wrap">{currentResult}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
export default SummarizePanel