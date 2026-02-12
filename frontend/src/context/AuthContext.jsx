import { createContext, useContext, useEffect, useState } from 'react'
import { getToken, getUser, saveToken, saveUser, logout as logoutApi } from '../api/auth'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check for existing auth on mount
    const savedToken = getToken()
    const savedUser = getUser()
    
    if (savedToken && savedUser) {
      setToken(savedToken)
      setUser(savedUser)
    }
    
    setLoading(false)
  }, [])

  const login = (tokenData, userData) => {
    saveToken(tokenData)
    saveUser(userData)
    setToken(tokenData)
    setUser(userData)
  }

  const logout = () => {
    logoutApi()
    setToken(null)
    setUser(null)
  }

  const value = {
    user,
    token,
    isAuthenticated: !!token,
    loading,
    login,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
