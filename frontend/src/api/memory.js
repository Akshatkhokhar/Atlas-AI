const API_BASE_URL = 'http://localhost:8000'

export async function getActiveMemories(userId = 'demo_user') {
  try {
    const response = await fetch(`${API_BASE_URL}/memory/active?user_id=${userId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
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
