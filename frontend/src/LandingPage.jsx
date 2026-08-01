import { Link } from 'react-router-dom'
import { Bot, FileText, MessageSquare, GitCompare, FileStack } from 'lucide-react'

function LandingPage() {
  return (
    <div className="min-h-[calc(100vh-88px)] flex flex-col items-center justify-center px-4 text-center text-white">
      <div className="bg-gradient-to-br from-deep-400 to-deep-600 p-5 rounded-3xl shadow-2xl mb-6">
        <Bot className="w-12 h-12 text-white" />
      </div>

      <h1 className="text-5xl font-bold mb-4 tracking-tight">DeepDocs</h1>
      <p className="text-deep-200 text-lg max-w-xl mb-10">
        Upload any document. Ask questions, get summaries, and compare files —
        powered by AI that actually reads what you give it.
      </p>

      <div className="flex gap-4 mb-16">
        <Link
          to="/signup"
          className="bg-deep-400 hover:bg-deep-300 px-6 py-3 rounded-xl font-medium transition-colors"
        >
          Get Started
        </Link>
        <Link
          to="/login"
          className="glass-card px-6 py-3 rounded-xl font-medium hover:bg-white/20 transition-colors"
        >
          Log In
        </Link>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-3xl w-full">
        {[
          { icon: FileText, label: 'Upload PDFs, Word, Excel & CSV' },
          { icon: MessageSquare, label: 'Ask questions, get cited answers' },
          { icon: FileStack, label: 'Summarize instantly' },
          { icon: GitCompare, label: 'Compare documents side by side' },
        ].map(({ icon: Icon, label }) => (
          <div key={label} className="glass-card p-5 flex flex-col items-center gap-3">
            <Icon className="w-6 h-6 text-deep-300" />
            <p className="text-xs text-deep-100">{label}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

export default LandingPage