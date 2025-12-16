# backend/folder_watcher.py

import time
import os
import json
from datetime import datetime

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Your entropy module
from entropy_mointer import classify_file

# Your ML helper module
from ml_anomaly_module import (
    log_features_for_ml,
    load_ml_artifacts,
    get_ml_anomaly,
    combine_levels,
)

# -------------------------------------------------------
# PATHS
# -------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WATCH_FOLDER = os.path.join(BASE_DIR, "test_files")
RESULTS_PATH = os.path.join(BASE_DIR, "entropy_results.json")


# -------------------------------------------------------
# COUNT RECENTLY MODIFIED FILES
# -------------------------------------------------------
def count_recent_modifications(folder: str, window_seconds: int = 10) -> int:
    now = time.time()
    count = 0

    if not os.path.exists(folder):
        return 0

    for fname in os.listdir(folder):
        fpath = os.path.join(folder, fname)
        if not os.path.isfile(fpath):
            continue
        try:
            mtime = os.path.getmtime(fpath)
        except OSError:
            continue
        if now - mtime <= window_seconds:
            count += 1

    return count


# -------------------------------------------------------
# MAIN SCAN FUNCTION
# -------------------------------------------------------
def analyze_and_write_results():
    print("🔍 Running full scan...")

    results = []
    files_modified_last_10s = count_recent_modifications(WATCH_FOLDER, 10)

    if not os.path.exists(WATCH_FOLDER):
        print(f"⚠️ Folder missing: {WATCH_FOLDER}")
        with open(RESULTS_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
        return

    for fname in os.listdir(WATCH_FOLDER):
        if not fname.lower().endswith(".txt"):
            continue

        fpath = os.path.join(WATCH_FOLDER, fname)

        try:
            with open(fpath, "rb") as f:
                data = f.read()
        except:
            continue

        base = classify_file(data, fname)

        entropy = float(base.get("entropy", 0.0))
        size = int(base.get("size", 0))
        rule_level = base.get("level", "safe")

        is_anomaly, ml_score = get_ml_anomaly(
            entropy=entropy,
            size=size,
            files_modified_last_10s=files_modified_last_10s,
        )

        final_level = combine_levels(rule_level, is_anomaly)

        # Save CSV features
        log_features_for_ml(
            file_path=fpath,
            entropy=entropy,
            size=size,
            files_modified_last_10s=files_modified_last_10s,
            rule_level=rule_level,
            label="normal",
        )

        entry = {
            "file_name": base.get("file_name") or fname,
            "file_path": os.path.abspath(fpath),
            "size": size,
            "entropy": round(entropy, 4),

            "rule_level": rule_level,
            "level": rule_level,

            "ml_anomaly": bool(is_anomaly),
            "ml_score": float(ml_score),

            "final_level": final_level,

            "quarantined": bool(base.get("quarantined", False)),
            "quarantine_path": base.get("quarantine_path"),

            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }

        results.append(entry)

    try:
        with open(RESULTS_PATH, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"✅ Updated JSON with {len(results)} entries.")
    except Exception as e:
        print("❌ Error writing JSON:", e)


# -------------------------------------------------------
# WATCHDOG HANDLER
# -------------------------------------------------------
class WatcherHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".txt"):
            print(f"🆕 File created: {os.path.basename(event.src_path)}")
            analyze_and_write_results()

    def on_modified(self, event):
        if not event.is_directory and event.src_path.lower().endswith(".txt"):
            print(f"✏️ File modified: {os.path.basename(event.src_path)}")
            analyze_and_write_results()


# -------------------------------------------------------
# MAIN
# -------------------------------------------------------
if __name__ == "__main__":
    print(f"👀 Watching folder: {WATCH_FOLDER}")

    load_ml_artifacts()

    analyze_and_write_results()

    handler = WatcherHandler()
    observer = Observer()
    observer.schedule(handler, WATCH_FOLDER, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()
