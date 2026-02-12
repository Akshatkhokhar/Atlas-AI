import { getToken } from './auth'

const API_BASE_URL = 'http://localhost:8000'

function getAuthHeaders() {
  const token = getToken()
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  }
}

export async function getActiveMemories() {
  try {
    const response = await fetch(`${API_BASE_URL}/memory/active`, {
      method: 'GET',
      headers: getAuthHeaders(),
    })

    if (!response.ok) {
      // If endpoint doesn't exist, return empty memories
      return { memories: [] }
    }

    return response.json()
  } catch (error) {
    // Return empty memories if endpoint doesn't exist
    console.warn('Memory endpoint not available:', error.message)
    return { memories: [] }
  }
}
