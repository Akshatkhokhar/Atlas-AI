import { useState, useEffect } from 'react'
import MessageList from './MessageList'
import MessageInput from './MessageInput'
import { sendMessage, getConversationHistory } from '../api/chat'

export default function ChatContainer({ demoMode, onMessageSent }) {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [isLoadingHistory, setIsLoadingHistory] = useState(true)

  // Load conversation history on mount
  useEffect(() => {
    const loadHistory = async () => {
      try {
        console.log('[ChatContainer] Loading conversation history...')
        setIsLoadingHistory(true)
        const history = await getConversationHistory("demo_user")
        
        console.log('[ChatContainer] History received:', history)
        console.log('[ChatContainer] Turns count:', history.turns?.length || 0)
        
        if (history.turns && history.turns.length > 0) {
          // Convert database turns to message format
          const loadedMessages = history.turns.map((turn, index) => ({
            id: turn.id || index,
            role: turn.role,
            content: turn.content,
            memoryUsed: turn.memories_used || [],
            memoriesExtracted: turn.memories_extracted || 0
          }))
          console.log('[ChatContainer] Setting messages:', loadedMessages.length)
          setMessages(loadedMessages)
        } else {
          console.log('[ChatContainer] No history found, showing welcome message')
          // No history, show welcome message
          setMessages([
            {
              id: 1,
              role: 'assistant',
              content: 'Hello! I\'m your AI assistant with long-term memory. How can I help you today?'
            }
          ])
        }
      } catch (err) {
        console.error('[ChatContainer] Failed to load conversation history:', err)
        // Show welcome message on error
        setMessages([
          {
            id: 1,
            role: 'assistant',
            content: 'Hello! I\'m your AI assistant with long-term memory. How can I help you today?'
          }
        ])
      } finally {
        setIsLoadingHistory(false)
        console.log('[ChatContainer] History loading complete')
      }
    }

    loadHistory()
  }, [])

  const handleSendMessage = async (content) => {
    // Clear any previous errors
    setError(null)

    // Add user message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content
    }
    
    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)

    try {
      // Call backend API (runs all 5 phases)
      const response = await sendMessage(content)
      
      // Add assistant response
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.reply,
        memoryUsed: Array.isArray(response.memory_used) ? response.memory_used : [],
        memoriesExtracted: response.memories_extracted || 0
      }
      
      setMessages(prev => [...prev, assistantMessage])
      
      // Trigger memory refresh in parent
      if (onMessageSent) {
        onMessageSent()
      }
    } catch (err) {
      // Handle API errors
      setError(err.message || 'Failed to send message. Please try again.')
      
      // Add error message to chat
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: `Sorry, I encountered an error: ${err.message || 'Unable to connect to the server.'}`,
        isError: true
      }
      
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  if (isLoadingHistory) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-gray-500 dark:text-gray-400">Loading conversation...</div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col w-full">
      <MessageList messages={messages} isLoading={isLoading} demoMode={demoMode} />
      <MessageInput 
        onSendMessage={handleSendMessage} 
        isLoading={isLoading}
        error={error}
      />
    </div>
  )
}
