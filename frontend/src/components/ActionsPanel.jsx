import { useState } from 'react'
import { summarizeDocument, compareDocuments } from '../api/documents'

function ActionsPanel({ selectedIds }) {
  const [status, setStatus] = useState('idle') // idle | loading | success | error
  const [resultText, setResultText] = useState('')
  const [errorMessage, setErrorMessage] = useState('')

  async function handleSummarize() {
    setStatus('loading')
    setErrorMessage('')
    try {
      const result = await summarizeDocument(selectedIds[0])
      setResultText(result.summary)
      setStatus('success')
    } catch (error) {
      setErrorMessage(error.response?.data?.detail || error.message)
      setStatus('error')
    }
  }

  async function handleCompare() {
    setStatus('loading')
    setErrorMessage('')
    try {
      const result = await compareDocuments(selectedIds)
      setResultText(result.comparison)
      setStatus('success')
    } catch (error) {
      setErrorMessage(error.response?.data?.detail || error.message)
      setStatus('error')
    }
  }

  if (selectedIds.length === 0) return null

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">
        Actions ({selectedIds.length} selected)
      </h2>

      <div className="flex gap-3">
        <button
          onClick={handleSummarize}
          disabled={selectedIds.length !== 1 || status === 'loading'}
          className="bg-purple-600 text-white px-4 py-2 rounded disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-purple-700 transition-colors text-sm"
        >
          Summarize
        </button>
        <button
          onClick={handleCompare}
          disabled={selectedIds.length < 2 || status === 'loading'}
          className="bg-teal-600 text-white px-4 py-2 rounded disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-teal-700 transition-colors text-sm"
        >
          Compare
        </button>
      </div>

      {selectedIds.length !== 1 && (
        <p className="text-xs text-gray-400 mt-2">
          Select exactly 1 document to summarize, or 2+ to compare.
        </p>
      )}

      {status === 'loading' && (
        <p className="mt-3 text-sm text-gray-500">Working on it (this may take a moment)...</p>
      )}

      {status === 'error' && (
        <p className="mt-3 text-sm text-red-600">Error: {errorMessage}</p>
      )}

      {status === 'success' && (
        <div className="mt-4 bg-purple-50 rounded p-4">
          <p className="text-sm text-gray-800 whitespace-pre-wrap">{resultText}</p>
        </div>
      )}
    </div>
  )
}

export default ActionsPanel