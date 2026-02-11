import { motion } from 'framer-motion'

export default function MessageBubble({ message, index }) {
  const isUser = message.role === 'user'

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{
        duration: 0.4,
        delay: index * 0.1,
        ease: [0.25, 0.46, 0.45, 0.94]
      }}
      className={`flex items-start gap-4 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}
    >
      {/* Avatar */}
      {!isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-2xl flex items-center justify-center shadow-light-md overflow-hidden">
          <img 
            src="/logo.png" 
            alt="Atlas AI" 
            className="w-full h-full object-cover"
          />
        </div>
      )}

      {/* Message Bubble */}
      <div
        className={`max-w-[75%] px-6 py-4 rounded-3xl ${
          isUser
            ? 'bg-gradient-to-br from-purple-500 via-purple-600 to-blue-600 text-white rounded-tr-md shadow-light-lg'
            : 'bg-light-surface dark:bg-dark-surface text-light-text dark:text-dark-text border border-light-border dark:border-dark-border rounded-tl-md shadow-light-md hover:shadow-light-lg transition-all duration-300'
        }`}
      >
        <p className="text-[15px] leading-relaxed whitespace-pre-wrap break-words">
          {message.content}
        </p>
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex-shrink-0 w-10 h-10 rounded-2xl bg-gradient-to-br from-slate-600 to-slate-800 flex items-center justify-center shadow-light-md">
          <span className="text-white text-sm font-semibold">U</span>
        </div>
      )}
    </motion.div>
  )
}
