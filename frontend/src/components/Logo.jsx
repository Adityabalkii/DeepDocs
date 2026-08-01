import { Bot } from 'lucide-react'

function Logo({ className = '' }) {
  return (
    <div className={`flex items-center gap-2 ${className}`}>
      <div className="bg-gradient-to-br from-deep-400 to-deep-600 p-2 rounded-xl shadow-lg">
        <Bot className="w-5 h-5 text-white" />
      </div>
      <span className="font-bold text-lg tracking-tight text-white">DeepDocs</span>
    </div>
  )
}

export default Logo