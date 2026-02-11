@echo off
echo ============================================================
echo CLEAN RESTART - Forcing .env reload
echo ============================================================
echo.
echo This will:
echo 1. Clear Python cache
echo 2. Reload .env file
echo 3. Start backend with OpenRouter API
echo.
echo ============================================================
echo.

echo Cleaning Python cache...
if exist __pycache__ rmdir /s /q __pycache__
if exist app\__pycache__ rmdir /s /q app\__pycache__
if exist app\clients\__pycache__ rmdir /s /q app\clients\__pycache__
if exist app\services\__pycache__ rmdir /s /q app\services\__pycache__
if exist app\models\__pycache__ rmdir /s /q app\models\__pycache__
if exist app\db\__pycache__ rmdir /s /q app\db\__pycache__
if exist app\utils\__pycache__ rmdir /s /q app\utils\__pycache__

echo.
echo Starting backend with fresh configuration...
echo.
echo Backend will start at: http://localhost:8000
echo Using OpenRouter API with model: openai/gpt-4o-mini
echo.
echo Press CTRL+C to stop
echo ============================================================
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
