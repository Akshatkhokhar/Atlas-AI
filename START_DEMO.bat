@echo off
echo ============================================================
echo Starting AI Memory Chat System - DEMO MODE
echo ============================================================
echo.
echo This will start:
echo 1. Backend (Simple Mode - No API key needed)
echo 2. Frontend (React + Vite)
echo.
echo ============================================================
echo.

echo Starting Backend...
cd backend
start cmd /k ".\run_simple.bat"
timeout /t 5 /nobreak > nul

echo.
echo Starting Frontend...
cd ..\frontend
start cmd /k "npm run dev"

echo.
echo ============================================================
echo Both servers are starting in separate windows!
echo ============================================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Wait a few seconds, then open: http://localhost:5173
echo.
echo Press any key to exit this window...
pause > nul
