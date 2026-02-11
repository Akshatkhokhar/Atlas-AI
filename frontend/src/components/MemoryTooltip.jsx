import { useState, useEffect } from 'react'
import { getActiveMemories } from '../api/memory'

export default function MemoryTooltip({ memoryIds, onClose, demoMode }) {
  const [memories, setMemories] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    loadMemories()
  }, [memoryIds])

  const loadMemories = async () => {
    try {
      setIsLoading(true)
      const data = await getActiveMemories()
      
      // Filter to only show memories that were used
      const usedMemories = (data.memories || []).filter(memory => 
        memoryIds.includes(memory.id || memory.key)
      )
      
      setMemories(usedMemories)
    } catch (err) {
      console.error('Failed to load memory details:', err)
    } finally {
      setIsLoading(false)
    }
  }

  const getTypeColor = (type) => {
    const colors = {
      preference: 'bg-blue-100 text-blue-800 border-blue-200',
      constraint: 'bg-red-100 text-red-800 border-red-200',
      commitment: 'bg-green-100 text-green-800 border-green-200',
      fact: 'bg-purple-100 text-purple-800 border-purple-200',
    }
    return colors[type] || 'bg-gray-100 text-gray-800 border-gray-200'
  }

  return (
    <div className={`absolute left-0 top-full mt-2 ${demoMode ? 'w-80' : 'w-72'} bg-white border border-gray-300 rounded-lg shadow-lg z-10 p-3`}>
      <div className="flex items-center justify-between mb-2">
        <h4 className="text-xs font-semibold text-gray-700">Memories Used</h4>
        <button
          onClick={onClose}
          className="text-gray-400 hover:text-gray-600 text-sm"
        >
          ✕
        </button>
      </div>

      {isLoading && (
        <div className="text-xs text-gray-500 py-2">Loading...</div>
      )}

      {!isLoading && memories.length === 0 && (
        <div className="text-xs text-gray-500 py-2">
          Memory details not available
        </div>
      )}

      {!isLoading && memories.length > 0 && (
        <div className="space-y-2">
          {memories.map((memory, index) => (
            <div
              key={index}
              className="border border-gray-200 rounded p-2 bg-gray-50"
            >
              <div className="flex items-center gap-2 mb-1">
                <span
                  className={`text-xs font-medium px-2 py-0.5 rounded border ${getTypeColor(
                    memory.type
                  )}`}
                >
                  {memory.type}
                </span>
              </div>
              <p className="text-xs text-gray-600 mb-1">{memory.key}</p>
              <p className="text-xs text-gray-800 mb-2">{memory.value}</p>
              
              {demoMode && (
                <div className="flex items-center gap-3 text-xs text-gray-500 pt-2 border-t border-gray-200">
                  <div className="flex items-center gap-1">
                    <span className="font-medium">Origin:</span>
                    <span>Turn {memory.origin_turn || 'N/A'}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <span className="font-medium">Last used:</span>
                    <span>Turn {memory.last_used_turn || 'N/A'}</span>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
