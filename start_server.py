"""Start FinnacleDesk server on localhost"""
import uvicorn
import sys

if __name__ == "__main__":
    print("=" * 60)
    print("Starting FinnacleDesk Server")
    print("=" * 60)
    print("\nServer will be available at: http://127.0.0.1:8000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    try:
        uvicorn.run(
            "main:app",
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
        sys.exit(0)
