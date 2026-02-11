export default function Header({ demoMode, onToggleDemo }) {
  return (
    <header className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center gap-3">
          <h1 className="text-xl font-semibold text-gray-800">Atlas AI</h1>
          {demoMode && (
            <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs font-medium rounded-full border border-purple-200">
              Demo Mode
            </span>
          )}
        </div>
        
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-500">AI Assistant</span>
          
          {/* Demo Mode Toggle */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">Demo Mode</span>
            <button
              onClick={() => onToggleDemo(!demoMode)}
              className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                demoMode ? 'bg-purple-600' : 'bg-gray-300'
              }`}
            >
              <span
                className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                  demoMode ? 'translate-x-6' : 'translate-x-1'
                }`}
              />
            </button>
          </div>
        </div>
      </div>
    </header>
  )
}
