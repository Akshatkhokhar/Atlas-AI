import { useState } from 'react'
import { motion } from 'framer-motion'
import { Send } from './Icons'

export default function LandingView({ onStartChat }) {
  const [input, setInput] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim()) {
      onStartChat(input.trim())
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.5 }}
      className="relative z-10 min-h-screen flex flex-col items-center justify-center px-4"
    >
      <div className="max-w-3xl w-full space-y-12">
        {/* Logo & Brand */}
        <motion.div
          initial={{ y: -20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.2, duration: 0.6 }}
          className="text-center space-y-2"
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-white/60 backdrop-blur-sm rounded-full border border-purple-100/50 shadow-sm">
            <div className="w-2 h-2 bg-gradient-to-r from-purple-500 to-blue-500 rounded-full animate-pulse" />
            <span className="text-sm font-medium text-gray-700">Atlas AI</span>
          </div>
        </motion.div>

        {/* Hero Heading */}
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.3, duration: 0.6 }}
          className="text-center space-y-4"
        >
          <h1 className="text-5xl md:text-7xl font-bold bg-gradient-to-r from-gray-900 via-purple-900 to-gray-900 bg-clip-text text-transparent leading-tight">
            Chat with your
            <br />
            AI Memory
          </h1>
          <p className="text-lg md:text-xl text-gray-600 max-w-2xl mx-auto">
            An intelligent assistant that remembers everything about you
          </p>
        </motion.div>

        {/* Floating Input */}
        <motion.form
          initial={{ y: 30, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.4, duration: 0.6 }}
          onSubmit={handleSubmit}
          className="relative"
        >
          <div className="relative group">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask me anything..."
              autoFocus
              className="w-full px-6 py-5 pr-14 bg-white/80 backdrop-blur-md border border-gray-200/50 rounded-full shadow-lg shadow-purple-100/50 focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-transparent transition-all duration-300 text-gray-800 placeholder-gray-400 group-hover:shadow-xl group-hover:shadow-purple-100/60"
            />
            <button
              type="submit"
              disabled={!input.trim()}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-3 bg-gradient-to-r from-purple-500 to-blue-500 text-white rounded-full hover:shadow-lg hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </motion.form>

        {/* Feature Pills */}
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.5, duration: 0.6 }}
          className="flex flex-wrap justify-center gap-3"
        >
          {['Remembers preferences', 'Learns from context', 'Personalized responses'].map((feature, i) => (
            <div
              key={i}
              className="px-4 py-2 bg-white/50 backdrop-blur-sm rounded-full text-sm text-gray-600 border border-gray-200/50"
            >
              {feature}
            </div>
          ))}
        </motion.div>
      </div>
    </motion.div>
  )
}
