import os
import json
import math
import shutil
import traceback

# ------------------ Paths & Config ------------------

INPUT_FOLDER = "test_files"               # folder to scan
OUTPUT_FILE = "entropy_results.json"      # JSON output

QUARANTINE_FOLDER = "quarantine"
SAFE_EXTENSIONS = {".txt", ".pdf", ".docx", ".xlsx", ".csv"}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QUARANTINE_PATH = os.path.join(BASE_DIR, QUARANTINE_FOLDER)

# create quarantine folder if not exists
os.makedirs(QUARANTINE_PATH, exist_ok=True)


# ------------------ Core Functions ------------------

def calculate_entropy(file_path):
    """Calculate Shannon entropy of a file (byte-level)."""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
    except Exception:
        return None

    if not data:
        return 0.0

    freq = [0] * 256
    for b in data:
        freq[b] += 1

    entropy = 0.0
    length = len(data)
    for count in freq:
        if count:
            p = float(count) / float(length)
            entropy -= p * math.log2(p)
    return entropy


def classify_entropy(entropy_value):
    """Map entropy value to a simple label."""
    if entropy_value is None:
        return "error"
    if entropy_value >= 7.8:
        return "danger"
    elif entropy_value >= 6.9:
        return "suspicious"
    else:
        return "safe"


def isolate_file(file_path):
    """
    Move a suspicious file to the quarantine folder.
    Returns new_path if file was moved successfully, else None.
    """
    try:
        _, ext = os.path.splitext(file_path)
        if ext.lower() not in SAFE_EXTENSIONS:
            print("⚠️ Not isolating (extension not in SAFE_EXTENSIONS):", file_path)
            return None

        file_name = os.path.basename(file_path)
        new_path = os.path.join(QUARANTINE_PATH, file_name)
        print("🚨 Moving to quarantine:", file_path, "->", new_path)
        shutil.move(file_path, new_path)
        return new_path
    except Exception:
        print(f"Error isolating {file_path}:\n{traceback.format_exc()}")
        return None


def analyze_files(folder_path):
    """Scan all files in folder, compute entropy, classify, and quarantine if needed."""
    results = []

    try:
        entries = sorted(os.listdir(folder_path))
    except FileNotFoundError:
        print(f"Folder not found: {folder_path}")
        return results

    for name in entries:
        # skip hidden files and directories
        if name.startswith("."):
            continue

        file_path = os.path.join(folder_path, name)
        if not os.path.isfile(file_path):
            continue

        try:
            size = os.path.getsize(file_path)
            entropy_val = calculate_entropy(file_path)
            level = classify_entropy(entropy_val)
            entropy_rounded = round(entropy_val, 4) if entropy_val is not None else None

            quarantined_path = None
            if level == "danger":
                print("🔥 DANGER detected for:", file_path, "entropy:", entropy_rounded)
                quarantined_path = isolate_file(file_path)
                print("   quarantine_path:", quarantined_path)

            results.append({
                "name": name,
                "size": size,
                "entropy": entropy_rounded,
                "level": level,
                "quarantined": bool(quarantined_path),
                "quarantine_path": quarantined_path
            })

        except Exception:
            print(f"Error analyzing {file_path}:\n{traceback.format_exc()}")
            results.append({
                "name": name,
                "size": None,
                "entropy": None,
                "level": "error",
                "quarantined": False,
                "quarantine_path": None
            })

    # sort: danger/high entropy at top
    results.sort(
        key=lambda r: (r["entropy"] is not None,
                       r["entropy"] if r["entropy"] is not None else -1),
        reverse=True
    )
    return results


def write_results(output_path, data):
    """Write results to JSON file."""
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    print(f"✅ Wrote {len(data)} entries to {output_path}")


# ------------------ Main ------------------

if __name__ == "__main__":
    input_folder = os.path.join(BASE_DIR, INPUT_FOLDER)
    output_file = os.path.join(BASE_DIR, OUTPUT_FILE)

    print("📂 Scanning folder:", input_folder)
    results = analyze_files(input_folder)
    write_results(output_file, results)
    print("🔍 Done. Check entropy_results.json and quarantine folder.")
