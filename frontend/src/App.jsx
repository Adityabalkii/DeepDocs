import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Logo from './components/Logo'
import LandingPage from './LandingPage'
import SignupPage from './SignupPage'
import LoginPage from './LoginPage'
import UploadPage from './UploadPage'
import QAPage from './QAPage'
import SummarizePage from './SummarizePage'
import ComparePage from './ComparePage'
import QuizPage from './QuizPage'
import MindmapPage from './MindmapPage'

function NavBar() {
  const { isAuthenticated, logout } = useAuth()

  return (
    <nav className="glass-card mx-4 mt-4 px-6 py-3 flex items-center gap-6 text-sm text-white">
      <Link to="/"><Logo /></Link>
      <div className="flex items-center gap-5 ml-4 flex-1">
        {isAuthenticated ? (
          <>
            <Link to="/upload" className="hover:text-deep-200 transition-colors">Upload</Link>
            <Link to="/qa" className="hover:text-deep-200 transition-colors">Q&A</Link>
            <Link to="/summarize" className="hover:text-deep-200 transition-colors">Summarize</Link>
            <Link to="/compare" className="hover:text-deep-200 transition-colors">Compare</Link>
            <Link to="/quiz" className="hover:text-deep-200 transition-colors">Quiz</Link>
            <Link to="/mindmap" className="hover:text-deep-200 transition-colors">Mind Map</Link>
            <button
              onClick={logout}
              className="ml-auto bg-white/10 hover:bg-white/20 px-3 py-1.5 rounded-lg transition-colors"
            >
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/signup" className="hover:text-deep-200 transition-colors">Signup</Link>
            <Link
              to="/login"
              className="ml-auto bg-deep-400 hover:bg-deep-300 px-4 py-1.5 rounded-lg transition-colors font-medium"
            >
              Login
            </Link>
          </>
        )}
      </div>
    </nav>
  )
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <NavBar />
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/upload" element={<ProtectedRoute><UploadPage /></ProtectedRoute>} />
          <Route path="/qa" element={<ProtectedRoute><QAPage /></ProtectedRoute>} />
          <Route path="/summarize" element={<ProtectedRoute><SummarizePage /></ProtectedRoute>} />
          <Route path="/compare" element={<ProtectedRoute><ComparePage /></ProtectedRoute>} />
          <Route path="/quiz" element={<ProtectedRoute><QuizPage /></ProtectedRoute>} />
          <Route path="/mindmap" element={<ProtectedRoute><MindmapPage /></ProtectedRoute>} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App