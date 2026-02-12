import { motion, AnimatePresence } from 'framer-motion'
import { X, MessageSquare, Trash2 } from './Icons'

export default function ChatHistory({ chats, currentChatId, onSelectChat, onDeleteChat, onNewChat, isOpen, onClose }) {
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
        animate={{ x: isOpen ? 0 : '-100%' }}
        className="lg:animate-none lg:translate-x-0 fixed lg:relative z-50 lg:z-0 w-64 h-full bg-white dark:bg-dark-surface border-r border-gray-200 dark:border-dark-border shadow-lg lg:shadow-none flex flex-col transition-colors duration-300"
      >
        {/* Header */}
        <div className="p-4 border-b border-gray-200 dark:border-dark-border flex items-center justify-between bg-gray-50 dark:bg-dark-bg">
          <h2 className="font-semibold text-gray-900 dark:text-dark-text">Your Chats</h2>
          <button
            onClick={onClose}
            className="lg:hidden p-1 hover:bg-gray-200 dark:hover:bg-dark-surface rounded transition-colors"
          >
            <X className="w-5 h-5 text-gray-600 dark:text-dark-text" />
          </button>
        </div>

        {/* Chat List */}
        <div className="flex-1 overflow-y-auto p-2 bg-white dark:bg-dark-surface">
          {chats.length === 0 ? (
            <div className="p-4 text-center text-sm text-gray-500 dark:text-dark-muted">
              No chats yet
            </div>
          ) : (
            <div className="space-y-1">
              {chats.map((chat) => (
                <div
                  key={chat.id}
                  className={`group relative rounded-lg transition-all ${
                    chat.id === currentChatId
                      ? 'bg-purple-50 dark:bg-purple-900/20 border-2 border-purple-200 dark:border-purple-800 shadow-sm'
                      : 'hover:bg-gray-50 dark:hover:bg-dark-bg border-2 border-transparent'
                  }`}
                >
                  <button
                    onClick={() => {
                      onSelectChat(chat.id)
                      // Only close on mobile (below lg breakpoint)
                      if (window.innerWidth < 1024) {
                        onClose()
                      }
                    }}
                    className="w-full text-left p-3 pr-10"
                  >
                    <div className="flex items-start gap-2">
                      <MessageSquare className={`w-4 h-4 mt-0.5 flex-shrink-0 ${
                        chat.id === currentChatId 
                          ? 'text-purple-600 dark:text-purple-400' 
                          : 'text-gray-400 dark:text-dark-muted'
                      }`} />
                      <div className="flex-1 min-w-0">
                        <p className={`text-sm font-medium truncate ${
                          chat.id === currentChatId
                            ? 'text-purple-900 dark:text-purple-200'
                            : 'text-gray-900 dark:text-dark-text'
                        }`}>
                          {chat.title}
                        </p>
                        {chat.preview && (
                          <p className="text-xs text-gray-500 dark:text-dark-muted truncate mt-0.5">
                            {chat.preview}
                          </p>
                        )}
                      </div>
                    </div>
                  </button>
                  
                  {/* Delete Button */}
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      if (window.confirm('Delete this conversation?')) {
                        onDeleteChat(chat.id)
                      }
                    }}
                    className="absolute right-2 top-1/2 -translate-y-1/2 p-2 opacity-0 group-hover:opacity-100 hover:bg-red-100 dark:hover:bg-red-900/30 rounded transition-all"
                    title="Delete conversation"
                  >
                    <Trash2 className="w-4 h-4 text-red-600 dark:text-red-400" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* New Chat Button - Mobile */}
        <div className="p-4 border-t border-gray-200 dark:border-dark-border md:hidden bg-gray-50 dark:bg-dark-bg">
          <button
            onClick={() => {
              onNewChat()
              // Only close on mobile
              if (window.innerWidth < 1024) {
                onClose()
              }
            }}
            className="w-full py-2 px-4 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors text-sm font-medium shadow-md hover:shadow-lg"
          >
            New Chat
          </button>
        </div>
      </motion.aside>
    </>
  )
}
