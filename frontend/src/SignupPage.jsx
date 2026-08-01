import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Bot } from 'lucide-react'
import { signup } from './api/documents'
import { useAuth } from './context/AuthContext'

function SignupPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const { login: setLoggedIn } = useAuth()
  const navigate = useNavigate()

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await signup(email, password)
      setLoggedIn(result.token)
      navigate('/upload')
    } catch (err) {
      setError(err.response?.data?.detail || 'Signup failed.')
    }
  }

  return (
    <div className="min-h-[calc(100vh-88px)] flex items-center justify-center px-4">
      <form onSubmit={handleSubmit} className="glass-panel p-8 w-full max-w-sm space-y-4">
        <div className="flex flex-col items-center gap-2 mb-2">
          <div className="bg-gradient-to-br from-deep-400 to-deep-600 p-3 rounded-2xl shadow-lg">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <h1 className="text-xl font-bold text-center">Create your DeepDocs account</h1>
        </div>

        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
        />
        <input
          type="password"
          placeholder="Password (min 8 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={8}
          className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-deep-400"
        />

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          className="w-full bg-gradient-to-br from-deep-500 to-deep-700 text-white py-2.5 rounded-lg font-medium hover:opacity-90 transition-opacity"
        >
          Sign Up
        </button>

        <p className="text-sm text-center text-gray-500">
          Already have an account? <Link to="/login" className="text-deep-600 font-medium">Log in</Link>
        </p>
      </form>
    </div>
  )
}

export default SignupPage