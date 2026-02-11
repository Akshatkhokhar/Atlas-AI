@echo off
echo ============================================
echo Testing MongoDB Chat Storage
echo ============================================
echo.

cd backend

echo Checking database connection and current data...
echo.
python test_chat_storage.py

echo.
echo ============================================
echo Test complete!
echo.
echo Next steps:
echo 1. Start the backend: run_full.bat
echo 2. Start the frontend: cd frontend ^&^& npm run dev
echo 3. Send some messages in the chat
echo 4. Run this script again to verify storage
echo ============================================
pause
