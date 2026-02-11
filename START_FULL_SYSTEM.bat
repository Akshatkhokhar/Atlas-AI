@echo off
echo ============================================================
echo Starting AI Memory Chat System - FULL MODE (Real AI)
echo ============================================================
echo.
echo This will start:
echo 1. Backend (Full Mode - Real OpenAI API)
echo 2. Frontend (React + Vite)
echo.
echo Features:
echo - Real AI responses from GPT-4o-mini
echo - Full 5-phase memory system
echo - Memory extraction and conflict resolution
echo - Context-aware conversations
echo.
echo ============================================================
echo.

echo Starting Backend (Full Mode)...
cd backend
start cmd /k ".\run_full.bat"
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
echo Backend: http://localhost:8000 (Real AI)
echo Frontend: http://localhost:5173
echo.
echo Wait a few seconds, then open: http://localhost:5173
echo.
echo Using OpenAI API (gpt-4o-mini) - $5 credit
echo.
echo Press any key to exit this window...
pause > nul
