import { useEffect, useState } from 'react'
import { Loader2 } from 'lucide-react'
import { listDocuments, getQuiz } from '../api/documents'
import { Select } from './ui/Input'
import Button from './ui/Button'

function MCQItem({ mcq, index }) {
  const [selected, setSelected] = useState(null)
  return (
    <div className="mb-3 p-4 bg-gray-50 rounded-lg">
      <p className="font-medium text-sm text-gray-800 mb-3">{index + 1}. {mcq.question}</p>
      <div className="space-y-1.5">
        {mcq.options.map((opt, i) => {
          const isCorrect = i === mcq.correct_index
          let style = 'border-gray-200 bg-white hover:bg-gray-50'
          if (selected !== null) {
            if (isCorrect) style = 'border-green-400 bg-green-50'
            else if (selected === i) style = 'border-red-400 bg-red-50'
          }
          return (
            <button key={i} onClick={() => selected === null && setSelected(i)}
              className={`w-full text-left text-sm px-3 py-2 rounded-lg border transition-colors ${style}`}>
              {opt}
            </button>
          )
        })}
      </div>
    </div>
  )
}

function Flashcard({ card }) {
  const [flipped, setFlipped] = useState(false)
  return (
    <div onClick={() => setFlipped(!flipped)}
      className="bg-gray-50 hover:bg-gray-100 rounded-lg p-4 cursor-pointer min-h-[110px] flex items-center justify-center text-center transition-colors">
      <div>
        <p className="text-sm text-gray-800">{flipped ? card.back : card.front}</p>
        <p className="text-xs text-gray-400 mt-2">{flipped ? `p.${card.source_page}` : 'Click to flip'}</p>
      </div>
    </div>
  )
}

function QuizPanel() {
  const [documents, setDocuments] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [status, setStatus] = useState('idle')
  const [quiz, setQuiz] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => { listDocuments().then((d) => setDocuments(d.documents)).catch(console.error) }, [])
  useEffect(() => { setQuiz(null); setStatus('idle') }, [selectedId])

  async function handleGenerate() {
    setStatus('loading')
    setError('')
    try {
      const result = await getQuiz(selectedId)
      setQuiz(result)
      setStatus('success')
    } catch (err) {
      setError(err.response?.data?.detail || err.message)
      setStatus('error')
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-8 py-10 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Quiz &amp; Flashcards</h1>
        <p className="text-sm text-gray-500 mt-1">Test yourself, generated once per document.</p>
      </div>

      {documents.length === 0 ? (
        <div className="card p-10 text-center text-sm text-gray-400">Upload a document first.</div>
      ) : (
        <div className="card p-6">
          <Select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="mb-4">
            <option value="">Choose a document...</option>
            {documents.map((d) => <option key={d.document_id} value={d.document_id}>{d.filename}</option>)}
          </Select>
          {!quiz && (
            <Button onClick={handleGenerate} disabled={!selectedId || status === 'loading'}>
              {status === 'loading' ? <span className="flex items-center gap-2"><Loader2 className="w-4 h-4 animate-spin" /> Generating...</span> : 'Generate Quiz'}
            </Button>
          )}
          {status === 'error' && <p className="text-sm text-red-600 mt-2">{error}</p>}
        </div>
      )}

      {quiz && (
        <div className="space-y-6">
          <div className="card p-6">
            <h2 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">Quiz</h2>
            {quiz.mcqs.map((m, i) => <MCQItem key={i} mcq={m} index={i} />)}
          </div>
          <div className="card p-6">
            <h2 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">Flashcards</h2>
            <div className="grid grid-cols-2 gap-3">
              {quiz.flashcards.map((c, i) => <Flashcard key={i} card={c} />)}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
export default QuizPanel