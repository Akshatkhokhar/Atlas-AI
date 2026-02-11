import { useState } from 'react'
import MemoryTooltip from './MemoryTooltip'

export default function Message({ message, demoMode }) {
  const [showMemoryDetails, setShowMemoryDetails] = useState(false)
  const isUser = message.role === 'user'
  const isError = message.isError
  const hasMemory = !isUser && message.memoryUsed && message.memoryUsed.length > 0

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className="relative max-w-[70%]">
        <div
          className={`rounded-lg px-4 py-3 ${
            isUser
              ? 'bg-blue-600 text-white'
              : isError
              ? 'bg-red-50 text-red-800 border border-red-200'
              : demoMode && hasMemory
              ? 'bg-purple-50 text-gray-800 border-2 border-purple-300'
              : 'bg-white text-gray-800 border border-gray-200'
          }`}
        >
          <p className="text-sm whitespace-pre-wrap break-words">
            {message.content}
          </p>
          
          {hasMemory && (
            <div className="mt-2 pt-2 border-t border-gray-200">
              <button
                onClick={() => setShowMemoryDetails(!showMemoryDetails)}
                onMouseEnter={() => demoMode && setShowMemoryDetails(true)}
                onMouseLeave={() => !demoMode && setShowMemoryDetails(false)}
                className="flex items-center gap-1.5 text-xs text-gray-500 hover:text-gray-700 transition-colors"
              >
                <span className="text-base">🧠</span>
                <span>Used {message.memoryUsed.length} memory{message.memoryUsed.length > 1 ? 'ies' : ''}</span>
              </button>
            </div>
          )}

          {demoMode && hasMemory && (
            <div className="mt-2 pt-2 border-t border-purple-200">
              <div className="flex items-center gap-1.5 text-xs text-purple-700 italic">
                <span>✨</span>
                <span>Memory applied silently</span>
              </div>
            </div>
          )}
        </div>

        {hasMemory && showMemoryDetails && (
          <MemoryTooltip 
            memoryIds={message.memoryUsed}
            onClose={() => setShowMemoryDetails(false)}
            demoMode={demoMode}
          />
        )}
      </div>
    </div>
  )
}
