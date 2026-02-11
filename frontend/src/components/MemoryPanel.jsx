import { motion, AnimatePresence } from 'framer-motion'
import { X, Brain } from './Icons'

const typeColors = {
  fact: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-300',
  preference: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300',
  constraint: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
  commitment: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300',
}

export default function MemoryPanel({ memories, isOpen, onClose }) {
  return (
    <>
      {/* Mobile Overlay */}
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="lg:hidden fixed inset-0 bg-black/50 z-40"
          />
        )}
      </AnimatePresence>

      {/* Sidebar */}
      <motion.aside
        initial={false}
        animate={{ x: isOpen ? 0 : '100%' }}
        className="lg:animate-none fixed lg:relative z-50 lg:z-0 right-0 w-80 h-full bg-white dark:bg-dark-surface border-l border-gray-200 dark:border-dark-border shadow-lg lg:shadow-none flex flex-col transition-colors duration-300"
      >
        {/* Header */}
        <div className="p-4 border-b border-gray-200 dark:border-dark-border bg-gray-50 dark:bg-dark-bg">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Brain className="w-5 h-5 text-purple-600 dark:text-purple-400" />
              <h2 className="font-semibold text-gray-900 dark:text-dark-text">Memory</h2>
            </div>
            <button
              onClick={onClose}
              className="lg:hidden p-1 hover:bg-gray-200 dark:hover:bg-dark-surface rounded transition-colors"
            >
              <X className="w-5 h-5 text-gray-600 dark:text-dark-text" />
            </button>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse shadow-sm shadow-green-500/50" />
            <span className="text-xs text-gray-600 dark:text-dark-muted font-medium">Live</span>
          </div>
        </div>

        {/* Memory List */}
        <div className="flex-1 overflow-y-auto p-4 bg-white dark:bg-dark-surface">
          {memories.length === 0 ? (
            <div className="h-full flex items-center justify-center">
              <div className="text-center space-y-2">
                <Brain className="w-12 h-12 mx-auto text-gray-300 dark:text-dark-border" />
                <p className="text-sm text-gray-500 dark:text-dark-muted font-medium">No memories yet</p>
                <p className="text-xs text-gray-400 dark:text-dark-muted">
                  Start chatting to build memory
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              {memories.map((memory) => (
                <motion.div
                  key={memory.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="p-3 bg-gray-50 dark:bg-dark-bg rounded-lg border border-gray-200 dark:border-dark-border hover:shadow-md hover:border-gray-300 dark:hover:border-dark-border transition-all"
                >
                  {/* Type Badge */}
                  <div className="flex items-center justify-between mb-2">
                    <span className={`text-xs px-2 py-0.5 rounded-full font-medium shadow-sm ${typeColors[memory.type] || typeColors.fact}`}>
                      {memory.type}
                    </span>
                    <span className="text-xs text-gray-500 dark:text-dark-muted font-medium">
                      {Math.round(memory.confidence * 100)}%
                    </span>
                  </div>

                  {/* Key */}
                  <p className="text-sm font-semibold text-gray-900 dark:text-dark-text mb-1">
                    {memory.key.replace(/_/g, ' ')}
                  </p>

                  {/* Value */}
                  <p className="text-sm text-gray-700 dark:text-dark-text/80 mb-2">
                    {memory.value}
                  </p>

                  {/* Metadata */}
                  <div className="flex items-center gap-3 text-xs text-gray-500 dark:text-dark-muted">
                    {memory.last_used_turn && (
                      <span>Used: Turn {memory.last_used_turn}</span>
                    )}
                    {memory.origin_turn && (
                      <span>Origin: Turn {memory.origin_turn}</span>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </motion.aside>
    </>
  )
}
