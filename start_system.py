#!/usr/bin/env python3
"""
PA Filtering System Startup Script
==================================

This script starts both the backend API server and the frontend development server.
"""

import subprocess
import sys
import time
import os
import signal
import threading
from pathlib import Path

def run_backend():
    """Start the FastAPI backend server."""
    print("🚀 Starting Backend API Server...")
    try:
        subprocess.run([sys.executable, "backend_api.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Backend server stopped")
    except Exception as e:
        print(f"❌ Backend error: {e}")

def run_frontend():
    """Start the React frontend development server."""
    print("🎨 Starting Frontend Development Server...")
    try:
        os.chdir("silent-whisper-core")
        subprocess.run(["npm", "run", "dev"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Frontend server stopped")
    except Exception as e:
        print(f"❌ Frontend error: {e}")

def main():
    """Main startup function."""
    print("🎯 PA Filtering System Startup")
    print("=" * 50)
    print("📡 Backend API: http://localhost:8000")
    print("🌐 Frontend UI: http://localhost:5173")
    print("📚 API Docs: http://localhost:8000/docs")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("voice_classifier_gpu.py").exists():
        print("❌ Error: voice_classifier_gpu.py not found")
        print("Please run this script from the project root directory")
        sys.exit(1)
    
    if not Path("silent-whisper-core").exists():
        print("❌ Error: silent-whisper-core directory not found")
        print("Please ensure the frontend is cloned in the correct location")
        sys.exit(1)
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    time.sleep(3)
    
    # Start frontend
    try:
        run_frontend()
    except KeyboardInterrupt:
        print("\n👋 Shutting down PA Filtering System...")
        sys.exit(0)

if __name__ == "__main__":
    main()
