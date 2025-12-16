import subprocess
import time
import os

# ==============================
# PATHS
# ==============================
ROOT_DIR = os.path.abspath(os.getcwd())
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")

processes = []  # store tuples (name, popen)


def start_process(name: str, cmd: list, cwd: str, use_shell: bool = False, delay: float = 0):
    """
    Starts a subprocess and stores it for cleanup.
    """
    print(f"\n🚀 Starting {name} ...")
    print(f"   ➤ Command: {cmd}")
    print(f"   ➤ Location: {cwd}")

    try:
        p = subprocess.Popen(cmd, cwd=cwd, shell=use_shell)
        processes.append((name, p))
        time.sleep(delay)
        return p
    except Exception as e:
        print(f"❌ Error starting {name}: {e}")
        return None


def stop_all_processes():
    """
    Gracefully stops all running child processes.
    """
    print("\n🛑 Stopping all running processes...")

    # Attempt graceful shutdown first
    for name, p in processes:
        if p and p.poll() is None:
            print(f"🔻 Terminating {name}...")
            try:
                p.terminate()
            except Exception as e:
                print(f"⚠ Could not terminate {name}: {e}")

    time.sleep(2)

    # Force kill remaining ones
    for name, p in processes:
        if p and p.poll() is None:
            print(f"💀 Force killing {name}...")
            try:
                p.kill()
            except Exception as e:
                print(f"⚠ Could not kill {name}: {e}")

    print("✅ All processes closed successfully.")



# ====================================================
# MAIN LAUNCHER
# ====================================================
if __name__ == "__main__":
    print("====================================================")
    print(" 🚀 PROACTIVE RANSOMWARE EARLY WARNING SYSTEM - LAUNCH")
    print("====================================================")

    print(f"\n📂 Root Directory  : {ROOT_DIR}")
    print(f"📂 Backend Folder  : {BACKEND_DIR}")
    print(f"📂 Frontend Folder : {FRONTEND_DIR}")

    # 1️⃣ Start Folder Watcher
    start_process(
        name="Folder Watcher",
        cmd=["python", "folder_watcher.py"],
        cwd=BACKEND_DIR,
        delay=2,
    )

    # 2️⃣ Start Flask Backend
    start_process(
        name="Flask Backend",
        cmd=["python", "main.py"],
        cwd=BACKEND_DIR,
        delay=3,
    )

    # 3️⃣ Start React Frontend
    start_process(
        name="React Frontend",
        cmd=["npm", "start"],
        cwd=FRONTEND_DIR,
        use_shell=True,
    )

    print("\n✨ System fully launched!")
    print("   • Folder Watcher Running")
    print("   • Flask Backend Running")
    print("   • React Dashboard Running")
    print("\nPress CTRL + C at any time to shutdown everything.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⌨ CTRL+C detected.")
        stop_all_processes()
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        stop_all_processes()
