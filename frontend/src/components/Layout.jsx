import { useState, useEffect } from 'react'
import Navbar from './Navbar'
import ChatHistory from './ChatHistory'
import ChatArea from './ChatArea'
import MemoryPanel from './MemoryPanel'
import LandingPage from './LandingPage'
import { AnimatePresence } from 'framer-motion'

export default function Layout() {
  const [showLanding, setShowLanding] = useState(true)
  const [currentChatId, setCurrentChatId] = useState(null)
  const [chats, setChats] = useState([]) // Each chat will store: { id, title, preview, timestamp, messages: [] }
  const [memories, setMemories] = useState([])
  const [showHistory, setShowHistory] = useState(true)
  const [showMemory, setShowMemory] = useState(false)
  const [isLoadingHistory, setIsLoadingHistory] = useState(true)

  // Load conversation history from database on mount
  useEffect(() => {
    const loadHistory = async () => {
      try {
        console.log('[Layout] Loading conversation history from database...')
        setIsLoadingHistory(true)
        
        const token = localStorage.getItem('atlas-token')
        if (!token) {
          console.log('[Layout] No token found, showing landing page')
          setIsLoadingHistory(false)
          return
        }
        
        const response = await fetch('http://localhost:8000/conversation/history', {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        })
        
        if (!response.ok) {
          console.error('[Layout] Failed to load history:', response.status)
          setIsLoadingHistory(false)
          return
        }
        
        const data = await response.json()
        
        console.log('[Layout] History data:', data)
        console.log('[Layout] Number of turns:', data.turns?.length || 0)
        
        if (data.turns && data.turns.length > 0) {
          // Convert database turns to messages format
          const messages = data.turns.map((turn, index) => ({
            id: turn.id || `turn-${index}`,
            role: turn.role,
            content: turn.content,
            memoryUsed: turn.memories_used || [],
            memoriesExtracted: turn.memories_extracted || 0
          }))
          
          // Create a single chat with all the history
          const chatId = Date.now()
          const firstUserMessage = messages.find(m => m.role === 'user')
          const title = firstUserMessage 
            ? firstUserMessage.content.slice(0, 30) + (firstUserMessage.content.length > 30 ? '...' : '')
            : 'Conversation'
          
          const chat = {
            id: chatId,
            title: title,
            preview: firstUserMessage?.content || '',
            timestamp: new Date(),
            messages: messages
          }
          
          setChats([chat])
          
          // Check if user was in an active conversation (localStorage)
          const wasInConversation = localStorage.getItem('atlas_active_conversation') === 'true'
          
          if (wasInConversation) {
            // User was chatting, restore the conversation
            setCurrentChatId(chatId)
            setShowLanding(false)
            console.log('[Layout] Restored active conversation')
          } else {
            // First time or user closed tab, show landing page
            console.log('[Layout] Showing landing page (no active conversation)')
          }
        } else {
          console.log('[Layout] No history found, showing landing page')
          localStorage.removeItem('atlas_active_conversation')
        }
        
        // Also load memories
        fetchMemories()
      } catch (error) {
        console.error('[Layout] Failed to load conversation history:', error)
      } finally {
        setIsLoadingHistory(false)
      }
    }
    
    loadHistory()
  }, [])

  // Get current chat's messages
  const currentChat = chats.find(chat => chat.id === currentChatId)
  const messages = currentChat?.messages || []

  const handleStartChat = async (initialMessage) => {
    setShowLanding(false)
    localStorage.setItem('atlas_active_conversation', 'true') // Mark as active
    
    // Create new chat with messages array
    const newChatId = Date.now()
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: initialMessage
    }
    
    const newChat = {
      id: newChatId,
      title: initialMessage.slice(0, 30) + (initialMessage.length > 30 ? '...' : ''),
      preview: initialMessage,
      timestamp: new Date(),
      messages: [userMessage]
    }
    
    setChats([newChat])
    setCurrentChatId(newChatId)

    // Send to API
    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('atlas-token')}`
        },
        body: JSON.stringify({
          message: initialMessage,
          conversation_history: []
        })
      })

      const data = await response.json()
      
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.response,
        memoryUsed: data.memories_used || []
      }
      
      // Add assistant message to the chat
      setChats(prev => prev.map(chat => 
        chat.id === newChatId 
          ? { ...chat, messages: [...chat.messages, assistantMessage] }
          : chat
      ))
      
      fetchMemories()
    } catch (error) {
      console.error('Error:', error)
    }
  }

  const handleNewChat = () => {
    // Save current chat before creating new one (already saved in state)
    localStorage.setItem('atlas_active_conversation', 'true') // Mark as active
    
    const newChatId = Date.now()
    const newChat = {
      id: newChatId,
      title: 'New Chat',
      preview: '',
      timestamp: new Date(),
      messages: []
    }
    setChats(prev => [newChat, ...prev])
    setCurrentChatId(newChatId)
  }

  const handleSendMessage = async (content) => {
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content
    }
    
    // Add user message to current chat
    setChats(prev => prev.map(chat => 
      chat.id === currentChatId 
        ? { ...chat, messages: [...chat.messages, userMessage] }
        : chat
    ))

    // Update chat title and preview if first message
    const currentMessages = currentChat?.messages || []
    if (currentMessages.length === 0) {
      setChats(prev => prev.map(chat => 
        chat.id === currentChatId 
          ? { 
              ...chat, 
              title: content.slice(0, 30) + (content.length > 30 ? '...' : ''), 
              preview: content 
            }
          : chat
      ))
    }

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('atlas-token')}`
        },
        body: JSON.stringify({
          message: content,
          conversation_history: currentMessages.map(m => ({
            role: m.role,
            content: m.content
          }))
        })
      })

      const data = await response.json()
      
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: data.response,
        memoryUsed: data.memories_used || []
      }
      
      // Add assistant message to current chat
      setChats(prev => prev.map(chat => 
        chat.id === currentChatId 
          ? { ...chat, messages: [...chat.messages, assistantMessage] }
          : chat
      ))
      
      fetchMemories()
    } catch (error) {
      console.error('Error:', error)
    }
  }

  const fetchMemories = async () => {
    try {
      const response = await fetch('http://localhost:8000/memory/active', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('atlas-token')}`
        }
      })
      const data = await response.json()
      setMemories(data.memories || [])
    } catch (error) {
      console.error('Error fetching memories:', error)
    }
  }

  const handleSelectChat = (chatId) => {
    // Simply switch to the selected chat - messages are already stored
    setCurrentChatId(chatId)
    setShowLanding(false)
    localStorage.setItem('atlas_active_conversation', 'true') // Mark as active
  }

  const handleDeleteChat = async (chatId) => {
    try {
      // Delete from database
      await fetch('http://localhost:8000/conversation/delete', {
        method: 'DELETE',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('atlas-token')}`
        }
      })
      
      // Remove from local state
      setChats(prev => prev.filter(chat => chat.id !== chatId))
      
      // If deleted chat was current, show landing page and clear active flag
      if (chatId === currentChatId) {
        setCurrentChatId(null)
        setShowLanding(true)
        localStorage.removeItem('atlas_active_conversation') // Clear active flag
      }
      
      console.log('[Layout] Chat deleted:', chatId)
    } catch (error) {
      console.error('[Layout] Failed to delete chat:', error)
    }
  }

  if (isLoadingHistory) {
    return (
      <div className="h-screen flex items-center justify-center bg-light-bg dark:bg-dark-bg">
        <div className="text-gray-600 dark:text-gray-400 text-lg">
          Loading your conversation...
        </div>
      </div>
    )
  }

  if (showLanding) {
    return <LandingPage onStartChat={handleStartChat} />
  }

  return (
    <div className="h-screen flex flex-col bg-light-bg dark:bg-dark-bg transition-colors duration-300">
      <Navbar 
        onToggleHistory={() => setShowHistory(!showHistory)}
        onToggleMemory={() => setShowMemory(!showMemory)}
        onNewChat={handleNewChat}
        showHistory={showHistory}
        showMemory={showMemory}
      />
      
      <div className="flex-1 flex overflow-hidden">
        <ChatHistory
          chats={chats}
          currentChatId={currentChatId}
          onSelectChat={handleSelectChat}
          onDeleteChat={handleDeleteChat}
          onNewChat={handleNewChat}
          isOpen={showHistory}
          onClose={() => setShowHistory(false)}
        />

        <ChatArea
          messages={messages}
          onSendMessage={handleSendMessage}
        />

        <MemoryPanel
          memories={memories}
          isOpen={showMemory}
          onClose={() => setShowMemory(false)}
        />
      </div>
    </div>
  )
}
