'use client'

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from 'react'
import * as api from './api'
import type { RegisterPayload } from './types'

interface AuthState {
  token: string | null
  username: string | null
  email: string | null
}

interface AuthContextValue extends AuthState {
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (payload: RegisterPayload) => Promise<void>
  logout: () => void
  setUsername: (username: string) => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

function decodeJwtEmail(token: string): string | null {
  try {
    const payload = token.split('.')[1]
    const decoded = JSON.parse(atob(payload))
    return decoded.email || null
  } catch {
    return null
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    token: null,
    username: null,
    email: null,
  })
  const [hydrated, setHydrated] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem('post_app_token')
    const username = localStorage.getItem('post_app_username')
    if (token) {
      const email = decodeJwtEmail(token)
      setState({ token, username, email })
    }
    setHydrated(true)
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const { token } = await api.login({ email, password })
    const decodedEmail = decodeJwtEmail(token)
    localStorage.setItem('post_app_token', token)
    setState((prev) => ({ ...prev, token, email: decodedEmail }))
  }, [])

  const register = useCallback(async (payload: RegisterPayload) => {
    await api.register(payload)
    // Auto-login after registration
    const { token } = await api.login({
      email: payload.email,
      password: payload.password,
    })
    const decodedEmail = decodeJwtEmail(token)
    localStorage.setItem('post_app_token', token)
    localStorage.setItem('post_app_username', payload.username)
    setState({ token, username: payload.username, email: decodedEmail })
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('post_app_token')
    localStorage.removeItem('post_app_username')
    setState({ token: null, username: null, email: null })
  }, [])

  const setUsername = useCallback((username: string) => {
    localStorage.setItem('post_app_username', username)
    setState((prev) => ({ ...prev, username }))
  }, [])

  if (!hydrated) {
    return null
  }

  return (
    <AuthContext.Provider
      value={{
        ...state,
        isAuthenticated: !!state.token,
        login,
        register,
        logout,
        setUsername,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return ctx
}
