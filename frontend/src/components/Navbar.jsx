import { Menu, Plus, Brain, MessageSquare } from './Icons'
import ThemeToggle from './ThemeToggle'
import ProfileDropdown from './ProfileDropdown'

export default function Navbar({ onToggleHistory, onToggleMemory, onNewChat, showHistory, showMemory }) {
  return (
    <nav className="h-16 border-b border-light-border dark:border-dark-border bg-light-surface dark:bg-dark-surface shadow-light-sm flex items-center justify-between px-6 transition-colors duration-300">
      <div className="flex items-center gap-4">
        {/* Mobile menu toggle */}
        <button
          onClick={onToggleHistory}
          className="lg:hidden p-2.5 hover:bg-light-accent dark:hover:bg-dark-bg rounded-xl transition-colors"
        >
          <Menu className="w-5 h-5 text-light-text dark:text-dark-text" />
        </button>

        {/* Logo */}
        <div className="flex items-center gap-3">
          <img 
            src="/logo.png" 
            alt="Atlas AI Logo" 
            className="w-9 h-9 object-contain rounded-full shadow-light-sm"
          />
          <span className="font-bold text-light-text dark:text-white tracking-tight text-lg">Atlas AI</span>
        </div>

        {/* Desktop Controls */}
        <div className="hidden lg:flex items-center gap-2">
          {/* Chat History Button */}
          <button
            onClick={onToggleHistory}
            className={`flex items-center gap-2 px-4 py-2 text-sm rounded-xl transition-all ${
              showHistory
                ? 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 shadow-light-sm'
                : 'bg-light-accent dark:bg-dark-bg hover:bg-purple-50 dark:hover:bg-dark-border text-light-text dark:text-dark-text'
            }`}
          >
            <MessageSquare className="w-4 h-4" />
            <span className="font-medium">Chats</span>
          </button>

          {/* Memory Button */}
          <button
            onClick={onToggleMemory}
            className={`flex items-center gap-2 px-4 py-2 text-sm rounded-xl transition-all ${
              showMemory
                ? 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 shadow-light-sm'
                : 'bg-light-accent dark:bg-dark-bg hover:bg-purple-50 dark:hover:bg-dark-border text-light-text dark:text-dark-text'
            }`}
          >
            <Brain className="w-4 h-4" />
            <span className="font-medium">Memory</span>
          </button>

          {/* New Chat Button */}
          <button
            onClick={onNewChat}
            className="flex items-center gap-2 px-4 py-2 text-sm bg-gradient-to-r from-purple-500 to-blue-600 hover:from-purple-600 hover:to-blue-700 text-white rounded-xl transition-all shadow-light-sm hover:shadow-light-md"
          >
            <Plus className="w-4 h-4" />
            <span className="font-semibold">New Chat</span>
          </button>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {/* Memory toggle - Mobile */}
        <button
          onClick={onToggleMemory}
          className="lg:hidden p-2.5 hover:bg-light-accent dark:hover:bg-dark-bg rounded-xl transition-colors"
        >
          <Brain className="w-5 h-5 text-light-text dark:text-dark-text" />
        </button>

        {/* Theme Toggle */}
        <ThemeToggle />

        {/* Profile Dropdown */}
        <ProfileDropdown />
      </div>
    </nav>
  )
}
