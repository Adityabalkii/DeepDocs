import { useState } from 'react'
import { Send, Loader2, Lightbulb } from 'lucide-react'
import { askQuestion } from '../api/documents'

function QAPanel() {
  const [question, setQuestion] = useState('')
  const [doubtMode, setDoubtMode] = useState(false)
  const [status, setStatus] = useState('idle')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState([])
  const [error, setError] = useState('')

  async function handleAsk() {
    if (!question.trim()) return
    setStatus('loading')
    setError('')
    try {
      const result = await askQuestion(question, 5, doubtMode)
      setAnswer(result.answer)
      setSources(result.sources)
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Ask</h1>
        <p className="text-sm text-gray-500 mt-1">Grounded answers, cited from your own documents.</p>
      </div>

      <div className="card p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAsk()}
            placeholder="Ask anything about your documents..."
            className="flex-1 px-3 py-2.5 text-sm focus:outline-none"
          />
          <button
            onClick={handleAsk}
            disabled={!question.trim() || status === 'loading'}
            className="btn-primary px-4 disabled:opacity-40"
          >
            {status === 'loading' ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
          </button>
        </div>
        <label className="flex items-center gap-2 mt-3 pt-3 border-t border-gray-100 text-sm text-gray-600 cursor-pointer w-fit">
          <input type="checkbox" checked={doubtMode} onChange={(e) => setDoubtMode(e.target.checked)} className="accent-accent-600" />
          <Lightbulb className="w-3.5 h-3.5" /> I'm confused — explain it simply
        </label>
      </div>

      {status === 'error' && <p className="text-sm text-red-600">{error}</p>}

      {status === 'success' && (
        <div className="card p-6 space-y-4">
          <p className="text-sm text-gray-800 leading-relaxed whitespace-pre-wrap">{answer}</p>
          {sources.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-3 border-t border-gray-100">
              {sources.map((s) => (
                <span key={s.source_number} className="text-xs bg-accent-50 text-accent-700 px-2.5 py-1 rounded-full">
                  [{s.source_number}] {s.filename}{s.heading ? ` — ${s.heading}` : ''}{s.page_number ? ` (p.${s.page_number})` : ''}
                </span>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
export default QAPanel