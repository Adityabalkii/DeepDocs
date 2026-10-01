import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { Bot } from 'lucide-react'
import { signup } from './api/documents'
import { useAuth } from './context/AuthContext'
import Input from './components/ui/Input'
import Button from './components/ui/Button'

function SignupPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login: setLoggedIn } = useAuth()
  const navigate = useNavigate()

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const result = await signup(email, password)
      setLoggedIn(result.token)
      navigate('/upload')
    } catch (err) {
      setError(err.response?.data?.detail || 'Signup failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <form onSubmit={handleSubmit} className="card p-8 w-full max-w-sm">
        <div className="flex flex-col items-center gap-3 mb-6">
          <div className="bg-accent-600 p-2.5 rounded-xl"><Bot className="w-6 h-6 text-white" /></div>
          <div className="text-center">
            <h1 className="text-xl font-bold text-gray-900">Create your account</h1>
            <p className="text-sm text-gray-500 mt-1">Start studying smarter, for free</p>
          </div>
        </div>

        <div className="space-y-3">
          <Input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Input type="password" placeholder="Password (min 8 characters)" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
        </div>

        {error && <p className="text-sm text-red-600 mt-3">{error}</p>}

        <Button type="submit" disabled={loading} className="w-full mt-5">
          {loading ? 'Creating account...' : 'Sign Up'}
        </Button>

        <p className="text-sm text-center text-gray-500 mt-4">
          Already have an account? <Link to="/login" className="text-accent-600 font-medium">Log in</Link>
        </p>
      </form>
    </div>
  )
}
export default SignupPage