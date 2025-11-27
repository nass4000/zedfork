import webbrowser
import uvicorn
import os
import sys
from threading import Timer

def open_browser():
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    # Add the current directory to sys.path
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

    print("Starting Zed API Kit...")
    print("Opening browser at http://localhost:8000")

    Timer(1.5, open_browser).start()

    # Import app here to avoid circular imports or side effects
    from zed_api_kit.main import app
    uvicorn.run(app, host="127.0.0.1", port=8000)
