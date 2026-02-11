# Atlas AI Frontend

A premium, minimalist React + Vite frontend for Atlas AI - an intelligent assistant with long-term memory.

## Features

- ChatGPT-like interface
- User messages on the right (blue)
- Assistant messages on the left (white)
- Text input with send button
- Responsive layout
- Tailwind CSS styling
- **API Integration** - Connected to backend
- **Loading states** - Shows "Thinking..." indicator
- **Error handling** - Displays errors gracefully
- **Memory Panel** - Right-side panel showing AI long-term memory
- **Memory Indicators** - Shows when memory influenced a response
- **Demo Mode** - Judge-friendly presentation mode

## Demo Mode

Toggle Demo Mode in the header to showcase the memory system:

### When Demo Mode is ON:
✅ Memory panel visible by default  
✅ Messages that used memory are highlighted (purple border)  
✅ "Memory applied silently" note on memory-influenced messages  
✅ Origin turn and last used turn displayed in memory cards  
✅ Tooltip auto-shows on hover  
✅ "Live" badge on memory panel  
✅ Purple theme accents throughout  

### When Demo Mode is OFF:
✅ Normal chat UI  
✅ Memory panel hidden  
✅ Subtle memory indicators only  
✅ Tooltip shows on click  
✅ Clean, minimal experience  

## Project Structure

```
frontend/
├── src/
│   ├── api/
│   │   ├── chat.js              # API client for chat
│   │   └── memory.js            # API client for memory
│   ├── components/
│   │   ├── Header.jsx           # Top header with demo toggle
│   │   ├── ChatContainer.jsx    # Main chat container with API logic
│   │   ├── MessageList.jsx      # Scrollable message list
│   │   ├── Message.jsx          # Individual message bubble
│   │   ├── MessageInput.jsx     # Input box with send button
│   │   ├── LoadingIndicator.jsx # Loading animation
│   │   ├── MemoryPanel.jsx      # Right-side memory panel
│   │   ├── MemoryCard.jsx       # Individual memory card
│   │   └── MemoryTooltip.jsx    # Tooltip showing used memories
│   ├── App.jsx                  # Root component with demo state
│   ├── main.jsx                 # Entry point
│   └── index.css                # Tailwind imports
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm run dev
```

3. Open browser at `http://localhost:3000`

## Backend API

The frontend connects to the backend at `http://localhost:8000`

**Chat Endpoint:** `POST /chat`

**Request:**
```json
{
  "message": "string"
}
```

**Response:**
```json
{
  "reply": "string",
  "memory_used": ["memory_id_1", "memory_id_2"]
}
```

**Memory Endpoint:** `GET /memory/active`

**Response:**
```json
{
  "memories": [
    {
      "id": "mem_123",
      "type": "preference|constraint|commitment|fact",
      "key": "string",
      "value": "string",
      "confidence": 0.9,
      "origin_turn": 1,
      "last_used_turn": 5,
      "is_active": true
    }
  ]
}
```

## Features Implemented

### Chat
✅ Send user message to backend  
✅ Display assistant reply in chat  
✅ Loading state with animated indicator  
✅ Error handling with user-friendly messages  
✅ Disabled input during API calls  
✅ Error messages displayed in chat  
✅ Auto-scroll to latest message  

### Memory Panel
✅ Right-side panel (320px width)  
✅ Memory cards with type badges  
✅ Color-coded memory types:
  - **Preference** - Blue
  - **Constraint** - Red
  - **Commitment** - Green
  - **Fact** - Purple
✅ Confidence displayed as progress bar  
✅ Inactive memories visually dimmed  
✅ View-only (no editing)  
✅ Auto-loads on mount  
✅ Shows origin_turn and last_used_turn in Demo Mode  

### Memory Indicators
✅ 🧠 icon badge on messages that used memory  
✅ Shows count of memories used  
✅ Hover/click to see memory details  
✅ Tooltip with full memory information  
✅ Clean and subtle UI  
✅ Only shown when memory was actually used  
✅ Purple highlight in Demo Mode  
✅ "Memory applied silently" note in Demo Mode  

### Demo Mode
✅ Toggle switch in header  
✅ Purple theme when active  
✅ "Demo Mode" badge in header  
✅ Memory panel visibility control  
✅ Enhanced visual storytelling  
✅ Turn information display  
✅ Auto-hover tooltips  
✅ Judge-ready presentation  

## Visual Storytelling

Demo Mode provides clear visual cues:
- **Purple borders** on memory-influenced messages
- **✨ "Memory applied silently"** note
- **Turn tracking** (origin and last used)
- **Live badge** on memory panel
- **Auto-revealing** tooltips on hover

## Build for Production

```bash
npm run build
```

## Tech Stack

- React 18
- Vite
- Tailwind CSS
- Fetch API for HTTP requests
- No external UI libraries (minimal approach)

## Demo Instructions

1. Start the app
2. Toggle "Demo Mode" in the header
3. Send messages to see memory in action
4. Hover over 🧠 badges to see which memories were used
5. Check the memory panel to see all stored memories
6. Notice the purple highlights and turn information

Perfect for showcasing the AI memory system to judges!




