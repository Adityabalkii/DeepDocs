import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import LandingPage from './LandingPage'
import SignupPage from './SignupPage'
import LoginPage from './LoginPage'
import UploadPage from './UploadPage'
import QAPage from './QAPage'
import SummarizePage from './SummarizePage'
import ComparePage from './ComparePage'

function App() {
  return (
    <BrowserRouter>
      <nav className="bg-gray-800 text-white p-4 flex gap-4 text-sm">
        <Link to="/">Landing</Link>
        <Link to="/signup">Signup</Link>
        <Link to="/login">Login</Link>
        <Link to="/upload">Upload</Link>
        <Link to="/qa">Q&A</Link>
        <Link to="/summarize">Summarize</Link>
        <Link to="/compare">Compare</Link>
      </nav>

      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route path="/qa" element={<QAPage />} />
        <Route path="/summarize" element={<SummarizePage />} />
        <Route path="/compare" element={<ComparePage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App