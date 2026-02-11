import { useState, useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import MessageBubble from './MessageBubble'
import ChatInput from './ChatInput'

export default function ChatArea({ messages, onSendMessage }) {
  const [isTyping, setIsTyping] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (content) => {
    setIsTyping(true)
    await onSendMessage(content)
    setIsTyping(false)
  }

  return (
    <div className="flex-1 flex flex-col bg-white dark:bg-dark-bg transition-colors duration-300">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto bg-gradient-to-b from-gray-50/50 to-white dark:from-dark-bg dark:to-dark-bg">
        {messages.length === 0 ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center space-y-4 px-4">
              <div className="w-20 h-20 mx-auto rounded-3xl flex items-center justify-center shadow-light-xl overflow-hidden">
                <img 
                  src="/logo.png" 
                  alt="Atlas AI" 
                  className="w-full h-full object-cover"
                />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900 dark:text-dark-text mb-2">
                  Start a conversation
                </h2>
                <p className="text-gray-600 dark:text-dark-muted">
                  I'll remember everything we discuss
                </p>
              </div>
            </div>
          </div>
        ) : (
          <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
            {messages.map((message, index) => (
              <MessageBubble
                key={message.id}
                message={message}
                index={index}
              />
            ))}
            
            {isTyping && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="flex items-start gap-3"
              >
                <div className="flex-shrink-0 w-10 h-10 rounded-2xl flex items-center justify-center shadow-light-md overflow-hidden">
                  <img 
                    src="/logo.png" 
                    alt="Atlas AI" 
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="bg-white dark:bg-dark-surface rounded-3xl rounded-tl-sm px-5 py-3 shadow-md border border-gray-200 dark:border-dark-border">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-gray-400 dark:bg-dark-muted rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-gray-400 dark:bg-dark-muted rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-gray-400 dark:bg-dark-muted rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </motion.div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area */}
      <ChatInput onSend={handleSend} isTyping={isTyping} />
    </div>
  )
}
