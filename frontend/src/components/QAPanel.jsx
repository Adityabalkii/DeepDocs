import { useState } from 'react'
import { askQuestion } from '../api/documents'

function QAPanel() {
  const [question, setQuestion] = useState('')
  const [status, setStatus] = useState('idle') // idle | loading | success | error
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState([])
  const [errorMessage, setErrorMessage] = useState('')
  const [doubtMode, setDoubtMode] = useState(false)
  async function handleAsk() {
    if (!question.trim()) return

    setStatus('loading')
    setErrorMessage('')

    try {
      const result = await askQuestion(question, 5, doubtMode)
      setAnswer(result.answer)
      setSources(result.sources)
      setStatus('success')
    } catch (error) {
      const detail = error.response?.data?.detail || error.message
      setErrorMessage(`Failed to get an answer: ${detail}`)
      setStatus('error')
    }
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter') {
      handleAsk()
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Ask a Question</h2>
      

            <label className="flex items-center gap-2 mb-3 text-sm text-gray-600 cursor-pointer w-fit">
        <input
          type="checkbox"
          checked={doubtMode}
          onChange={(e) => setDoubtMode(e.target.checked)}
          className="cursor-pointer accent-deep-600"
        />
        I'm confused — explain it simply
      </label>

      
      <div className="flex gap-3">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="e.g. What is Carla Diaz's salary?"
          className="flex-1 border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={handleAsk}
          disabled={!question.trim() || status === 'loading'}
          className="bg-blue-600 text-white px-4 py-2 rounded disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors"
        >
          {status === 'loading' ? 'Thinking...' : 'Ask'}
        </button>
      </div>

      {status === 'error' && (
        <p className="mt-3 text-sm text-red-600">{errorMessage}</p>
      )}

      {status === 'success' && (
        <div className="mt-4 space-y-3">
          <div className="bg-blue-50 rounded p-4">
            <p className="text-sm text-gray-800 whitespace-pre-wrap">{answer}</p>
          </div>

          {sources.length > 0 && (
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Sources</p>
              <ul className="space-y-1">
                {sources.map((source) => (
                  <li
                    key={source.source_number}
                    className="text-xs text-gray-500 bg-gray-50 rounded px-2 py-1"
                  >
                    [{source.source_number}] {source.filename}
                    {source.heading && ` — ${source.heading}`}
                    {source.page_number ? ` (page ${source.page_number})` : ''}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default QAPanel