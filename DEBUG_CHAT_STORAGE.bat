@echo off
echo ============================================
echo DEBUG: Chat Storage Issue
echo ============================================
echo.

cd backend

echo Step 1: Checking MongoDB Connection...
echo ----------------------------------------
python -c "from app.db.mongo import conversations_col, turns_col; print('MongoDB Connected:', conversations_col.database.client.admin.command('ping'))"
echo.

echo Step 2: Checking Conversations in Database...
echo ----------------------------------------
python -c "from app.db.mongo import conversations_col; convs = list(conversations_col.find()); print(f'Conversations found: {len(convs)}'); [print(f\"  - ID: {c['_id']}, User: {c['user_id']}\") for c in convs]"
echo.

echo Step 3: Checking Turns in Database...
echo ----------------------------------------
python -c "from app.db.mongo import turns_col; turns = list(turns_col.find()); print(f'Turns found: {len(turns)}'); [print(f\"  - [{t['role']}] {t['content'][:50]}...\") for t in turns[:10]]"
echo.

echo Step 4: Testing History Endpoint...
echo ----------------------------------------
python test_history_endpoint.py
echo.

echo ============================================
echo Debug complete!
echo.
echo Next steps:
echo 1. Check the output above
echo 2. If no turns found, send a message in the chat
echo 3. Run this script again to verify storage
echo 4. Check browser console (F12) for frontend errors
echo ============================================
pause
