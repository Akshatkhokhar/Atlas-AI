@echo off
echo ============================================================
echo Starting Backend in SIMPLE MODE
echo ============================================================
echo No OpenAI API key required
echo Works immediately
echo Perfect for UI demo
echo ============================================================
echo.
echo Backend will start at: http://localhost:8000
echo Frontend should connect to: http://localhost:8000
echo.
echo Press CTRL+C to stop
echo ============================================================
echo.

python -m uvicorn app.main_simple:app --host 0.0.0.0 --port 8000 --reload
