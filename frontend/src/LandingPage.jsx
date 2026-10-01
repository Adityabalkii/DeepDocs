import { Link } from 'react-router-dom'
import { Bot, FileText, MessageSquare, Brain, GitBranch, GitCompare, ArrowRight } from 'lucide-react'

const features = [
  { icon: MessageSquare, title: 'Grounded Q&A', desc: 'Ask questions and get cited answers straight from your documents.' },
  { icon: FileText, title: 'Smart Summaries', desc: 'TL;DR, structured notes, or a full deep dive — your choice.' },
  { icon: Brain, title: 'Auto Quizzes', desc: 'Self-test with generated MCQs and flashcards.' },
  { icon: GitBranch, title: 'Mind Maps', desc: 'See how concepts connect, visually.' },
  { icon: GitCompare, title: 'Compare Docs', desc: 'Spot similarities and differences instantly.' },
]

function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      <nav className="flex items-center justify-between px-8 h-16 border-b border-gray-100">
        <div className="flex items-center gap-2">
          <div className="bg-accent-600 p-1.5 rounded-lg"><Bot className="w-5 h-5 text-white" /></div>
          <span className="font-bold text-lg">DeepDocs</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="text-sm font-medium text-gray-600 hover:text-gray-900 px-4 py-2">Log in</Link>
          <Link to="/signup" className="btn-primary text-sm">Get Started</Link>
        </div>
      </nav>

      <section className="max-w-4xl mx-auto text-center pt-24 pb-16 px-6">
        <h1 className="text-5xl font-extrabold tracking-tight text-gray-900 mb-5">
          Study smarter with your own documents
        </h1>
        <p className="text-lg text-gray-500 max-w-2xl mx-auto mb-8">
          Upload your notes and let DeepDocs answer questions, summarize, quiz you, and map out concepts — all grounded in what you actually gave it.
        </p>
        <Link to="/signup" className="btn-primary inline-flex items-center gap-2 text-base px-6 py-3">
          Start studying free <ArrowRight className="w-4 h-4" />
        </Link>
      </section>

      <section className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-5 px-6 pb-24">
        {features.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="card p-6">
            <div className="bg-accent-50 w-10 h-10 rounded-lg flex items-center justify-center mb-3">
              <Icon className="w-5 h-5 text-accent-600" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
            <p className="text-sm text-gray-500">{desc}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
export default LandingPage