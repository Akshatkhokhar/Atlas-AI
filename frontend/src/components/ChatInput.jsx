import { useState } from 'react'
import { Send } from './Icons'

export default function ChatInput({ onSend, isTyping }) {
  const [input, setInput] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim() && !isTyping) {
      onSend(input.trim())
      setInput('')
    }
  }

  return (
    <div className="p-4 bg-white dark:bg-dark-bg border-t border-gray-200 dark:border-dark-border transition-colors duration-300">
      <div className="max-w-3xl mx-auto">
        <form onSubmit={handleSubmit}>
          {/* Enhanced wrapper with better light mode styling */}
          <div className="relative flex items-center gap-2 px-6 py-4 bg-gray-50 dark:bg-dark-bg border-2 border-gray-200 dark:border-dark-border rounded-full shadow-sm transition-all duration-300 focus-within:border-purple-500 dark:focus-within:border-purple-500 focus-within:ring-4 focus-within:ring-purple-500/10 hover:shadow-md hover:border-gray-300 dark:hover:border-dark-border">
            {/* Transparent input - no border, no outline */}
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              disabled={isTyping}
              className="flex-1 bg-transparent border-none outline-none text-gray-900 dark:text-dark-text placeholder-gray-500 dark:placeholder-dark-muted disabled:opacity-50 disabled:cursor-not-allowed"
            />
            
            {/* Send button */}
            <button
              type="submit"
              disabled={!input.trim() || isTyping}
              className="flex-shrink-0 p-3 bg-gradient-to-r from-purple-500 to-blue-500 text-white rounded-full hover:shadow-lg hover:shadow-purple-500/30 hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 disabled:hover:shadow-none"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
