import { getToken } from './auth'

const API_BASE_URL = 'http://localhost:8000'

function getAuthHeaders() {
  const token = getToken()
  return {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` })
  }
}

export async function sendMessage(message, conversationHistory = []) {
  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        message: message,
        conversation_history: conversationHistory
      }),
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({}))
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    const data = await response.json()
    
    // Return in the format expected by the frontend
    return {
      reply: data.response,
      memory_used: data.memories_used || 0,
      memories_extracted: data.memories_extracted || 0,
      conversation_id: data.conversation_id
    }
  } catch (error) {
    console.error('API Error:', error)
    throw error
  }
}

export async function getConversationHistory() {
  try {
    console.log('[API] Fetching conversation history')
    const url = `${API_BASE_URL}/conversation/history`
    console.log('[API] URL:', url)
    
    const response = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders(),
    })

    console.log('[API] Response status:', response.status)

    if (!response.ok) {
      const error = await response.json().catch(() => ({}))
      console.error('[API] Error response:', error)
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    const data = await response.json()
    console.log('[API] History data received:', data)
    console.log('[API] Number of turns:', data.turns?.length || 0)
    return data
  } catch (error) {
    console.error('[API] Error fetching history:', error)
    throw error
  }
}
