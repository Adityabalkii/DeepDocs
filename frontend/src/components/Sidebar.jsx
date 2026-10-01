import { NavLink, useNavigate } from 'react-router-dom'
import { Bot, Upload, MessageSquare, FileText, Brain, GitBranch, GitCompare, LogOut } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const links = [
  { to: '/upload', label: 'Upload', icon: Upload },
  { to: '/qa', label: 'Ask', icon: MessageSquare },
  { to: '/summarize', label: 'Summarize', icon: FileText },
  { to: '/quiz', label: 'Quiz', icon: Brain },
  { to: '/mindmap', label: 'Mind Map', icon: GitBranch },
  { to: '/compare', label: 'Compare', icon: GitCompare },
]

function Sidebar() {
  const { logout } = useAuth()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <aside className="w-64 h-screen bg-ink-900 text-gray-300 flex flex-col fixed left-0 top-0">
      <div className="flex items-center gap-2 px-5 h-16 border-b border-white/10">
        <div className="bg-accent-600 p-1.5 rounded-lg">
          <Bot className="w-5 h-5 text-white" />
        </div>
        <span className="font-bold text-white text-lg">DeepDocs</span>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive ? 'bg-accent-600 text-white' : 'hover:bg-white/5 hover:text-white'
              }`
            }
          >
            <Icon className="w-4 h-4" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="p-3 border-t border-white/10">
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium w-full hover:bg-white/5 hover:text-white transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Logout
        </button>
      </div>
    </aside>
  )
}
export default Sidebar