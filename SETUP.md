# Atlas AI - Setup Guide

## ✅ API Configuration Status

**Your OpenRouter API key is WORKING!**
- API Key: Verified ✅
- Model: openai/gpt-4o-mini ✅
- Connection: Successful ✅
- Database: MongoDB (localhost:27017) ✅

---

## Quick Start

### 1. Start MongoDB
Make sure MongoDB is running and accessible at `mongodb://localhost:27017`
- Use MongoDB Compass to verify connection
- Database name: `long_form_memory`

### 2. Start Backend
```powershell
cd backend
.\run_full.bat
```

### 3. Start Frontend (New Terminal)
```powershell
cd frontend
npm run dev
```

### 4. Open Browser
http://localhost:5173

---

## Configuration

### Backend (.env file) - CONFIGURED ✅
```env
OPENROUTER_API_KEY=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
OPENROUTER_MODEL=openai/gpt-4o-mini
MONGO_URI=mongodb://localhost:27017
```

**Note:** You're using OpenRouter (not direct OpenAI). This is configured and working!

---

## Database Storage

### Chat History Persistence ✅
Your chat history is now stored in MongoDB:
- **Conversations**: Stored in `conversations` collection
- **Messages**: Each message (user + assistant) stored in `turns` collection
- **Memories**: Long-term memories stored in `memories` collection

### Test Database Storage
```powershell
.\TEST_DATABASE_STORAGE.bat
```

This will show:
- Current conversations
- Message history
- Stored memories
- Option to clear data

### Verify in MongoDB Compass
1. Connect to `mongodb://localhost:27017`
2. Open database: `long_form_memory`
3. Check collections:
   - `conversations` - User conversations
   - `turns` - Individual messages
   - `memories` - Extracted memories

---

## Testing

### Test Database Connection
```powershell
cd backend
python test_chat_storage.py
```

### Test API Connection
```powershell
cd backend
python test_direct.py
```

Expected: ✅ SUCCESS! message

### Test Full System
```powershell
cd backend
python diagnose_system.py
```

---

## Troubleshooting

### Chat history not persisting?
1. Verify MongoDB is running
2. Check MongoDB Compass connection
3. Run `TEST_DATABASE_STORAGE.bat` to verify
4. Check backend logs for database errors

### Backend won't start?
```powershell
cd backend
pip install -r requirements.txt
```

### Frontend won't start?
```powershell
cd frontend
npm install
```

### Still getting errors?
Check backend terminal for detailed error messages

---

## Features

- ✅ Real AI chat (GPT-4o-mini via OpenRouter)
- ✅ Memory extraction
- ✅ Conflict resolution
- ✅ Context-aware responses
- ✅ **Persistent chat history in MongoDB**
- ✅ **Conversation history loads on page refresh**
- ✅ Demo Mode for presentations

---

## URLs

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Health Check: http://localhost:8000/health
- Conversation History: http://localhost:8000/conversation/history?user_id=demo_user
- Active Memories: http://localhost:8000/memory/active?user_id=demo_user

---

## Next Steps

1. **Verify MongoDB:** Open MongoDB Compass and connect to localhost:27017
2. **Start backend:** `cd backend && .\run_full.bat`
3. **Start frontend:** `cd frontend && npm run dev`
4. **Open browser:** http://localhost:5173
5. **Start chatting!** Your messages will be saved to MongoDB
6. **Refresh page:** Your chat history will reload from the database

Your system is ready to go! 🚀

---

## Database Schema

### Conversations Collection
```json
{
  "_id": "uuid",
  "user_id": "demo_user",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

### Turns Collection
```json
{
  "_id": "uuid",
  "conversation_id": "uuid",
  "role": "user|assistant",
  "content": "message text",
  "timestamp": "timestamp",
  "memories_used": ["memory_ids"],
  "memories_extracted": 0
}
```

### Memories Collection
```json
{
  "_id": "uuid",
  "user_id": "demo_user",
  "type": "fact|preference|...",
  "key": "memory_key",
  "value": "memory_value",
  "confidence": 0.9,
  "is_active": true,
  "origin_turn": 1,
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```
