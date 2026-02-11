@echo off
echo ============================================
echo COMPLETE CHAT STORAGE TEST
echo ============================================
echo.
echo This script will:
echo 1. Check MongoDB connection
echo 2. Show current database state
echo 3. Test the history endpoint
echo 4. Provide next steps
echo.
echo ============================================
pause

cd backend

echo.
echo [1/4] Testing MongoDB Connection...
echo ----------------------------------------
python -c "from app.db.mongo import conversations_col; conversations_col.database.client.admin.command('ping'); print('✓ MongoDB Connected')" 2>nul && (
    echo SUCCESS: MongoDB is connected
) || (
    echo FAILED: Cannot connect to MongoDB
    echo Please start MongoDB and try again
    pause
    exit /b 1
)

echo.
echo [2/4] Checking Database Contents...
echo ----------------------------------------
python -c "from app.db.mongo import conversations_col, turns_col, memories_col; print(f'Conversations: {conversations_col.count_documents({})}'); print(f'Turns: {turns_col.count_documents({})}'); print(f'Memories: {memories_col.count_documents({})}')"

echo.
echo [3/4] Testing History Endpoint...
echo ----------------------------------------
echo (Make sure backend is running on port 8000)
python test_history_endpoint.py

echo.
echo [4/4] Instructions...
echo ----------------------------------------
echo.
echo If you see "0 Turns" above:
echo   1. Start the backend: run_full.bat
echo   2. Start the frontend: cd frontend ^&^& npm run dev
echo   3. Send a message in the chat
echo   4. Run this script again
echo.
echo If you see turns but refresh doesn't work:
echo   1. Open browser console (F12)
echo   2. Refresh the page
echo   3. Look for [API] and [ChatContainer] messages
echo   4. Check for any errors
echo   5. Check Network tab for /conversation/history request
echo.
echo If history endpoint fails:
echo   1. Make sure backend is running
echo   2. Check backend logs for errors
echo   3. Verify port 8000 is not blocked
echo.
echo ============================================
echo Test Complete!
echo ============================================
pause
