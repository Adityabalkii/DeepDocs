import { useEffect, useState } from 'react'
import { listDocuments, getQuiz } from '../api/documents'

function MCQItem({ mcq, index }) {
  const [selected, setSelected] = useState(null)

  return (
    <div className="mb-4 p-4 bg-white/70 rounded-lg">
      <p className="font-medium text-sm text-gray-800 mb-2">
        {index + 1}. {mcq.question}
      </p>
      <div className="space-y-1">
        {mcq.options.map((opt, i) => {
          const isSelected = selected === i
          const isCorrect = i === mcq.correct_index
          let style = 'border-gray-200 hover:bg-gray-50'
          if (selected !== null) {
            if (isCorrect) style = 'border-green-400 bg-green-50'
            else if (isSelected) style = 'border-red-400 bg-red-50'
          }
          return (
            <button
              key={i}
              onClick={() => selected === null && setSelected(i)}
              className={`w-full text-left text-sm px-3 py-2 rounded border ${style} transition-colors`}
            >
              {opt}
            </button>
          )
        })}
      </div>
      {selected !== null && (
        <p className="text-xs text-gray-500 mt-1">Source: page {mcq.source_page}</p>
      )}
    </div>
  )
}

function Flashcard({ card }) {
  const [flipped, setFlipped] = useState(false)
  return (
    <div
      onClick={() => setFlipped(!flipped)}
      className="bg-white/70 rounded-lg p-4 cursor-pointer min-h-[100px] flex items-center justify-center text-center"
    >
      <div>
        <p className="text-sm text-gray-800">{flipped ? card.back : card.front}</p>
        <p className="text-xs text-gray-400 mt-2">
          {flipped ? `Source: page ${card.source_page}` : 'Click to flip'}
        </p>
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

  useEffect(() => {
    listDocuments().then((data) => setDocuments(data.documents)).catch(console.error)
  }, [])

  useEffect(() => {
    setQuiz(null)
    setStatus('idle')
  }, [selectedId])

  async function handleGenerate() {
    if (!selectedId) return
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
    <div className="glass-panel p-6">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Quiz & Flashcards</h2>

      {documents.length === 0 ? (
        <p className="text-gray-500 text-sm">No documents uploaded yet.</p>
      ) : (
        <div className="space-y-3">
          <select
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
          >
            <option value="">Choose a document...</option>
            {documents.map((doc) => (
              <option key={doc.document_id} value={doc.document_id}>{doc.filename}</option>
            ))}
          </select>

          {!quiz && (
            <button
              onClick={handleGenerate}
              disabled={!selectedId || status === 'loading'}
              className="bg-gradient-to-br from-deep-500 to-deep-700 text-white px-4 py-2.5 rounded-lg font-medium disabled:opacity-40 hover:opacity-90 transition-opacity"
            >
              {status === 'loading' ? 'Generating...' : 'Generate Quiz'}
            </button>
          )}
        </div>
      )}

      {status === 'error' && <p className="mt-3 text-sm text-red-600">Error: {error}</p>}

      {quiz && (
        <div className="mt-6 space-y-6">
          <div>
            <h3 className="text-sm font-semibold text-gray-600 mb-2">Quiz</h3>
            {quiz.mcqs.map((mcq, i) => (
              <MCQItem key={i} mcq={mcq} index={i} />
            ))}
          </div>
          <div>
            <h3 className="text-sm font-semibold text-gray-600 mb-2">Flashcards</h3>
            <div className="grid grid-cols-2 gap-3">
              {quiz.flashcards.map((card, i) => (
                <Flashcard key={i} card={card} />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default QuizPanel