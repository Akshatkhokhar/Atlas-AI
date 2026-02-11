@echo off
echo ============================================================
echo Starting Backend in FULL MODE (Real AI)
echo ============================================================
echo Requires: Valid OpenAI API key in .env file
echo Features: Real AI responses, Memory extraction, Full system
echo ============================================================
echo.
echo Backend will start at: http://localhost:8000
echo Frontend should connect to: http://localhost:8000
echo.
echo Press CTRL+C to stop
echo ============================================================
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
