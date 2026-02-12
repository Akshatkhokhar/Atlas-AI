const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function register(email, password, fullName) {
  const response = await fetch(`${API_BASE_URL}/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email,
      password,
      full_name: fullName
    })
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Registration failed')
  }

  return response.json()
}

export async function login(email, password) {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email,
      password
    })
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Login failed')
  }

  return response.json()
}

export async function getCurrentUser(token) {
  const response = await fetch(`${API_BASE_URL}/auth/me`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to get user info')
  }

  return response.json()
}

export async function updateProfile(token, data) {
  const response = await fetch(`${API_BASE_URL}/auth/profile`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Failed to update profile')
  }

  return response.json()
}

export function saveToken(token) {
  localStorage.setItem('atlas-token', token)
}

export function getToken() {
  return localStorage.getItem('atlas-token')
}

export function removeToken() {
  localStorage.removeItem('atlas-token')
}

export function saveUser(user) {
  localStorage.setItem('atlas-user', JSON.stringify(user))
}

export function getUser() {
  const user = localStorage.getItem('atlas-user')
  return user ? JSON.parse(user) : null
}

export function removeUser() {
  localStorage.removeItem('atlas-user')
}

export function logout() {
  removeToken()
  removeUser()
}
