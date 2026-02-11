import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, Sparkles } from './Icons'
import ThemeToggle from './ThemeToggle'

export default function LandingPage({ onStartChat }) {
  const [input, setInput] = useState('')
  const [isTransitioning, setIsTransitioning] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim()) {
      setIsTransitioning(true)
      setTimeout(() => {
        onStartChat(input.trim())
      }, 600)
    }
  }

  return (
    <AnimatePresence>
      {!isTransitioning && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          transition={{ duration: 0.5 }}
          className="min-h-screen relative overflow-hidden flex flex-col"
        >
          {/* Top Navbar */}
          <nav className="relative z-20 flex items-center justify-between px-6 py-4">
            {/* Logo */}
            <motion.div
              initial={{ y: -20, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              transition={{ delay: 0.1, duration: 0.6 }}
              className="flex items-center gap-3"
            >
              <img 
                src="/logo.png" 
                alt="Atlas AI Logo" 
                className="w-10 h-10 object-contain rounded-full"
              />
              <span className="text-xl font-bold tracking-tight text-gray-900 dark:text-white">Atlas AI</span>
            </motion.div>

            {/* Theme Toggle */}
            <motion.div
              initial={{ y: -20, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              transition={{ delay: 0.1, duration: 0.6 }}
            >
              <ThemeToggle />
            </motion.div>
          </nav>

          {/* Gradient Background */}
          <div className="absolute inset-0 bg-gradient-to-br from-pink-50/50 via-white to-orange-50/30 dark:from-pink-950/10 dark:via-dark-bg dark:to-orange-950/10 transition-colors duration-300" />
          
          {/* Radial Glow Effects */}
          <div className="absolute top-0 left-1/4 w-[500px] h-[500px] bg-gradient-radial from-pink-200/20 via-transparent to-transparent blur-3xl dark:from-pink-500/10" />
          <div className="absolute bottom-0 right-1/4 w-[500px] h-[500px] bg-gradient-radial from-orange-200/20 via-transparent to-transparent blur-3xl dark:from-orange-500/10" />
          
          {/* Content */}
          <div className="relative z-10 flex-1 flex items-center justify-center px-4 py-12">
            <div className="w-full max-w-3xl mx-auto space-y-12">
              {/* Hero Heading */}
              <motion.div
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.2, duration: 0.6 }}
                className="text-center space-y-6"
              >
                <h1 className="text-6xl md:text-7xl lg:text-8xl font-display font-bold text-gray-900 dark:text-dark-text leading-tight tracking-tight">
                  Chat with your
                  <br />
                  memory.
                </h1>
                
                <p className="text-lg md:text-xl font-sans text-gray-600 dark:text-dark-muted max-w-2xl mx-auto font-medium">
                  An AI assistant that remembers everything about you, forever.
                </p>
              </motion.div>

              {/* Floating Input */}
              <motion.div
                initial={{ y: 30, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.3, duration: 0.6 }}
                className="space-y-4"
              >
                <form onSubmit={handleSubmit} className="relative">
                  <div className="relative group">
                    <input
                      type="text"
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      placeholder="Ask me anything..."
                      autoFocus
                      className="w-full px-8 py-6 pr-16 bg-white/80 dark:bg-dark-surface/80 backdrop-blur-xl border border-gray-200/50 dark:border-dark-border/50 rounded-full shadow-2xl shadow-gray-200/50 dark:shadow-black/20 focus:outline-none focus:ring-2 focus:ring-purple-400/30 dark:focus:ring-purple-500/30 focus:border-transparent transition-all duration-300 text-gray-900 dark:text-dark-text text-lg placeholder-gray-400 dark:placeholder-dark-muted group-hover:shadow-3xl group-hover:shadow-gray-300/50 dark:group-hover:shadow-black/30"
                    />
                    <button
                      type="submit"
                      disabled={!input.trim()}
                      className="absolute right-3 top-1/2 -translate-y-1/2 p-4 bg-gradient-to-r from-purple-500 to-blue-500 text-white rounded-full hover:shadow-lg hover:shadow-purple-500/30 hover:scale-105 transition-all duration-300 disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:scale-100 disabled:hover:shadow-none"
                    >
                      <Send className="w-5 h-5" />
                    </button>
                  </div>
                </form>

                {/* Helper Text */}
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: 0.5, duration: 0.6 }}
                  className="text-center text-sm text-gray-500 dark:text-dark-muted"
                >
                  Start a conversation and I'll remember it forever
                </motion.p>
              </motion.div>

              {/* Feature Pills */}
              <motion.div
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.6, duration: 0.6 }}
                className="flex flex-wrap justify-center gap-3"
              >
                {[
                  'Long-term memory',
                  'Context aware',
                  'Personalized responses'
                ].map((feature, i) => (
                  <div
                    key={i}
                    className="px-5 py-2.5 bg-white/60 dark:bg-dark-surface/60 backdrop-blur-sm rounded-full text-sm text-gray-700 dark:text-dark-text border border-gray-200/50 dark:border-dark-border/50 shadow-sm"
                  >
                    {feature}
                  </div>
                ))}
              </motion.div>
            </div>
          </div>

          {/* Bottom Fade */}
          <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-white/50 dark:from-dark-bg/50 to-transparent pointer-events-none" />
        </motion.div>
      )}
    </AnimatePresence>
  )
}
