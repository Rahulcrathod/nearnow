"""
NearNow Application Launcher
Starts the FastAPI backend and serves the interactive Leaflet frontend.
Windows-safe encoding and automatic port fallback.
"""

import sys
import os
import socket
import webbrowser
import threading
import time

# Ensure safe console encoding on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

try:
    import uvicorn
    import fastapi
except ImportError:
    print("Dependencies not found. Installing fastapi and uvicorn...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn"])

def find_available_port(start_port=8000, max_tries=15):
    for port in range(start_port, start_port + max_tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    return 8000

def open_browser(port):
    time.sleep(1.2)
    url = f"http://127.0.0.1:{port}"
    print(f"\n[*] NearNow is live! Opening {url} in your browser...")
    webbrowser.open(url)

if __name__ == "__main__":
    port = find_available_port(8000)

    print("=" * 65)
    print("NearNow - What's Happening Around Me? (Bengaluru Edition)")
    print("Location-based discovery for temporary & local activities")
    print(f"Serving at: http://127.0.0.1:{port}")
    print(f"API Docs:   http://127.0.0.1:{port}/docs")
    print("=" * 65)
    
    # Launch browser automatically in a background thread
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()
    
    uvicorn.run("backend.app:app", host="127.0.0.1", port=port, reload=False)
