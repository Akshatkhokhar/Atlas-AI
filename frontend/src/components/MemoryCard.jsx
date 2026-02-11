export default function MemoryCard({ memory, demoMode }) {
  const { type, key, value, confidence, is_active, origin_turn, last_used_turn } = memory

  const getTypeColor = (type) => {
    const colors = {
      preference: 'bg-blue-100 text-blue-800 border-blue-200',
      constraint: 'bg-red-100 text-red-800 border-red-200',
      commitment: 'bg-green-100 text-green-800 border-green-200',
      fact: 'bg-purple-100 text-purple-800 border-purple-200',
    }
    return colors[type] || 'bg-gray-100 text-gray-800 border-gray-200'
  }

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'bg-green-500'
    if (confidence >= 0.6) return 'bg-yellow-500'
    return 'bg-orange-500'
  }

  return (
    <div
      className={`border rounded-lg p-3 ${
        is_active
          ? 'bg-white border-gray-200'
          : 'bg-gray-50 border-gray-200 opacity-60'
      }`}
    >
      {/* Header with type badge */}
      <div className="flex items-start justify-between gap-2 mb-2">
        <span
          className={`text-xs font-medium px-2 py-1 rounded border ${getTypeColor(
            type
          )}`}
        >
          {type}
        </span>
        {!is_active && (
          <span className="text-xs text-gray-500 italic">inactive</span>
        )}
      </div>

      {/* Key */}
      <div className="mb-2">
        <p className="text-xs text-gray-500 font-medium">{key}</p>
      </div>

      {/* Value */}
      <div className="mb-3">
        <p className="text-sm text-gray-800">{value}</p>
      </div>

      {/* Confidence bar */}
      <div className="space-y-1 mb-3">
        <div className="flex items-center justify-between">
          <span className="text-xs text-gray-500">Confidence</span>
          <span className="text-xs font-medium text-gray-700">
            {Math.round(confidence * 100)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-1.5">
          <div
            className={`h-1.5 rounded-full ${getConfidenceColor(confidence)}`}
            style={{ width: `${confidence * 100}%` }}
          ></div>
        </div>
      </div>

      {/* Demo Mode: Show turn information */}
      {demoMode && (
        <div className="pt-3 border-t border-gray-200 space-y-1">
          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-500">Origin turn:</span>
            <span className="font-medium text-gray-700">{origin_turn || 'N/A'}</span>
          </div>
          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-500">Last used:</span>
            <span className="font-medium text-gray-700">{last_used_turn || 'N/A'}</span>
          </div>
        </div>
      )}
    </div>
  )
}
