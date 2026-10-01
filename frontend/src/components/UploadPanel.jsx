import { useState } from 'react'
import { Upload, CheckCircle2, XCircle, Loader2 } from 'lucide-react'
import { uploadDocument } from '../api/documents'
import Button from './ui/Button'

function UploadPanel({ onUploadSuccess }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [status, setStatus] = useState('idle')
  const [message, setMessage] = useState('')
  const [dragOver, setDragOver] = useState(false)

  function handleFile(file) {
    setSelectedFile(file)
    setStatus('idle')
    setMessage('')
  }

  async function handleUpload() {
    if (!selectedFile) return
    setStatus('uploading')
    setMessage('')
    try {
      const result = await uploadDocument(selectedFile)
      setStatus('success')
      setMessage(`"${result.filename}" uploaded — ${result.chunks_created} chunks created.`)
      setSelectedFile(null)
      onUploadSuccess?.(result)
    } catch (error) {
      setStatus('error')
      setMessage(error.response?.data?.detail || error.message)
    }
  }

  return (
    <div className="card p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-1">Upload a document</h2>
      <p className="text-sm text-gray-500 mb-4">PDF, Word, Excel, or CSV — we'll take it from here.</p>

      <label
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => { e.preventDefault(); setDragOver(false); handleFile(e.dataTransfer.files[0]) }}
        className={`flex flex-col items-center justify-center gap-2 border-2 border-dashed rounded-xl py-10 cursor-pointer transition-colors ${
          dragOver ? 'border-accent-500 bg-accent-50' : 'border-gray-200 hover:border-gray-300'
        }`}
      >
        <Upload className="w-6 h-6 text-gray-400" />
        <span className="text-sm text-gray-600">
          {selectedFile ? selectedFile.name : 'Drag a file here, or click to browse'}
        </span>
        <input
          type="file"
          accept=".pdf,.docx,.xlsx,.csv"
          className="hidden"
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </label>

      <Button onClick={handleUpload} disabled={!selectedFile || status === 'uploading'} className="w-full mt-4">
        {status === 'uploading' ? (
          <span className="flex items-center justify-center gap-2"><Loader2 className="w-4 h-4 animate-spin" /> Uploading...</span>
        ) : 'Upload'}
      </Button>

      {message && (
        <div className={`flex items-start gap-2 mt-3 text-sm rounded-lg px-3 py-2 ${
          status === 'error' ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'
        }`}>
          {status === 'error' ? <XCircle className="w-4 h-4 mt-0.5 shrink-0" /> : <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" />}
          {message}
        </div>
      )}
    </div>
  )
}
export default UploadPanel