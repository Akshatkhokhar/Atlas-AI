"""
Start the backend in simple mode (no OpenAI API key required)
Run: python start_simple.py
"""
import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("Starting Backend in SIMPLE MODE")
    print("=" * 60)
    print("✅ No OpenAI API key required")
    print("✅ Works immediately")
    print("✅ Perfect for UI demo")
    print("=" * 60)
    print("\nBackend will start at: http://localhost:8000")
    print("Frontend should connect to: http://localhost:8000")
    print("\nPress CTRL+C to stop")
    print("=" * 60)
    print()

    uvicorn.run("app.main_simple:app", host="0.0.0.0", port=8000, reload=True)
