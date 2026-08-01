import { createContext, useContext, useState } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('deepdocs_token'))

  function login(newToken) {
    localStorage.setItem('deepdocs_token', newToken)
    setToken(newToken)
  }

  function logout() {
    localStorage.removeItem('deepdocs_token')
    setToken(null)
  }

  const value = {
    token,
    isAuthenticated: Boolean(token),
    login,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}