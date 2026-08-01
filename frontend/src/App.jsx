import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import LandingPage from './LandingPage'
import SignupPage from './SignupPage'
import LoginPage from './LoginPage'
import UploadPage from './UploadPage'
import QAPage from './QAPage'
import SummarizePage from './SummarizePage'
import ComparePage from './ComparePage'

function NavBar() {
  const { isAuthenticated, logout } = useAuth()

  return (
    <nav className="bg-gray-800 text-white p-4 flex gap-4 text-sm items-center">
      <Link to="/">Landing</Link>
      {isAuthenticated ? (
        <>
          <Link to="/upload">Upload</Link>
          <Link to="/qa">Q&A</Link>
          <Link to="/summarize">Summarize</Link>
          <Link to="/compare">Compare</Link>
          <button onClick={logout} className="ml-auto">Logout</button>
        </>
      ) : (
        <>
          <Link to="/signup">Signup</Link>
          <Link to="/login">Login</Link>
        </>
      )}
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
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App