import { useState } from 'react'
import { uploadDocument } from '../api/documents'

function UploadPanel({ onUploadSuccess }) {
  const [selectedFile, setSelectedFile] = useState(null)
  const [status, setStatus] = useState('idle') // idle | uploading | success | error
  const [message, setMessage] = useState('')

  function handleFileChange(event) {
    setSelectedFile(event.target.files[0])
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
      setMessage(`"${result.filename}" uploaded successfully (${result.chunks_created} chunks created).`)
      setSelectedFile(null)
      onUploadSuccess?.(result)
    } catch (error) {
      setStatus('error')
      const detail = error.response?.data?.detail || error.message
      setMessage(`Upload failed: ${detail}`)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Upload Document</h2>

      <div className="flex items-center gap-3">
        <input
          type="file"
          accept=".pdf,.docx,.xlsx,.csv"
          onChange={handleFileChange}
          className="text-sm text-gray-600 file:mr-3 file:py-2 file:px-4 file:rounded file:border-0 file:bg-blue-50 file:text-blue-700 file:cursor-pointer hover:file:bg-blue-100"
        />
        <button
          onClick={handleUpload}
          disabled={!selectedFile || status === 'uploading'}
          className="bg-blue-600 text-white px-4 py-2 rounded disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors"
        >
          {status === 'uploading' ? 'Uploading...' : 'Upload'}
        </button>
      </div>

      {message && (
        <p className={`mt-3 text-sm ${status === 'error' ? 'text-red-600' : 'text-green-600'}`}>
          {message}
        </p>
      )}
    </div>
  )
}

export default UploadPanel