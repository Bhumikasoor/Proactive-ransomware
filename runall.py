import subprocess
import time
import os

# Paths
backend_path = os.path.join(os.getcwd(), "backend")
frontend_path = os.path.join(os.getcwd(), "frontend")

# Start folder_watcher.py
print("🚀 Starting Folder Watcher...")
watcher = subprocess.Popen(["python", "folder_watcher.py"], cwd=backend_path)

# Wait a little before starting Flask
time.sleep(2)

# Start Flask backend
print("⚙️ Starting Flask backend (main.py)...")
backend = subprocess.Popen(["python", "main.py"], cwd=backend_path)

# Wait before starting React frontend
time.sleep(3)

# Start React frontend
print("🌐 Starting React frontend (npm start)...")
frontend = subprocess.Popen(["npm", "start"], cwd=frontend_path, shell=True)

try:
    watcher.wait()
    backend.wait()
    frontend.wait()
except KeyboardInterrupt:
    print("\n🛑 Shutting down all processes...")
    watcher.terminate()
    backend.terminate()
    frontend.terminate()
