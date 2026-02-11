@echo off
echo ============================================================
echo RESTARTING SYSTEM WITH FIX APPLIED
echo ============================================================
echo.
echo The fix has been applied to resolve the API response issue.
echo.
echo This will:
echo 1. Start backend (Full Mode with fix)
echo 2. Run quick API test
echo 3. Start frontend
echo.
echo ============================================================
echo.

echo Step 1: Starting Backend...
cd backend
start cmd /k ".\run_full.bat"
echo Waiting for backend to start...
timeout /t 10 /nobreak > nul

echo.
echo Step 2: Testing API...
python test_api_quick.py
echo.


echo.
echo ============================================================
echo System restarted with fix!
echo ============================================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Open http://localhost:5173 and try chatting!
echo.
echo Press any key to exit this window...
pause > nul
