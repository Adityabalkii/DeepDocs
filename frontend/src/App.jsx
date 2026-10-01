import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import LandingPage from './LandingPage'
import SignupPage from './SignupPage'
import LoginPage from './LoginPage'
import UploadPage from './UploadPage'
import QAPage from './QAPage'
import SummarizePage from './SummarizePage'
import QuizPage from './QuizPage'
import MindmapPage from './MindmapPage'
import ComparePage from './ComparePage'

function Protected({ children }) {
  return (
    <ProtectedRoute>
      <Layout>{children}</Layout>
    </ProtectedRoute>
  )
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/upload" element={<Protected><UploadPage /></Protected>} />
          <Route path="/qa" element={<Protected><QAPage /></Protected>} />
          <Route path="/summarize" element={<Protected><SummarizePage /></Protected>} />
          <Route path="/quiz" element={<Protected><QuizPage /></Protected>} />
          <Route path="/mindmap" element={<Protected><MindmapPage /></Protected>} />
          <Route path="/compare" element={<Protected><ComparePage /></Protected>} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
export default App