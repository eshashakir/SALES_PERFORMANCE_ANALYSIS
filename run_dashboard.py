#!/usr/bin/env python3
"""
Quick launcher script for Sales Performance Analysis Dashboard
Runs both FastAPI backend and Streamlit frontend
"""

import os
import subprocess
import sys
import time
import webbrowser
from threading import Thread

def run_backend():
    """Run FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n⏹️ Backend stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend failed: {e}")

def run_frontend():
    """Run Streamlit frontend"""
    print("🌐 Starting Streamlit frontend...")
    time.sleep(3)  # Wait for backend to start
    try:
        # Use streamlit directly to avoid virtual environment issues
        subprocess.run(["streamlit", "run", "streamlit_app.py"], check=True)
    except KeyboardInterrupt:
        print("\n⏹️ Frontend stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend failed: {e}")
        print("💡 Try running manually: streamlit run streamlit_app.py")

def main():
    """Main function to run both services"""
    print("🎯 Sales Performance Analysis Dashboard Launcher")
    print("=" * 50)
    
    # Check if required files exist
    required_files = ["main.py", "streamlit_app.py", "requirements.txt"]
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Required file not found: {file}")
            return
    
    print("✅ All required files found")
    print("\n📋 Starting services...")
    print("- Backend API: http://localhost:8000")
    print("- Frontend Dashboard: http://localhost:8501")
    print("\n⚠️ Press Ctrl+C to stop both services")
    print("\n" + "=" * 50)
    
    # Start backend in a separate thread
    backend_thread = Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to start
    time.sleep(5)
    print("🌐 Dashboard will be available at: http://localhost:8501")
    print("   Please open this URL in your browser once Streamlit starts")
    print("   (Streamlit will automatically open the browser when ready)")
    
    # Run frontend in main thread
    try:
        run_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Stopping all services...")

if __name__ == "__main__":
    main()