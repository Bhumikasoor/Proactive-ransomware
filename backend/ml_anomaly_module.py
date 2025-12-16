# backend/ml_anomaly_module.py

import csv
import os
from datetime import datetime

import joblib
import numpy as np

# ================================================================
# BASE PATHS
# ================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ML_TRAINING_FILE = os.path.join(BASE_DIR, "ml_training_data.csv")   # data collection
MODEL_FILE       = os.path.join(BASE_DIR, "ml_ransom_iforest.pkl") # trained model
SCALER_FILE      = os.path.join(BASE_DIR, "ml_feature_scaler.pkl") # scaler for model

# Globals (filled after load_ml_artifacts() runs)
ml_model = None
ml_scaler = None


# ================================================================
# 1. LOG FEATURES FOR ML TRAINING
# ================================================================
def log_features_for_ml(
    file_path: str,
    entropy: float,
    size: int,
    files_modified_last_10s: int,
    rule_level: str,
    label: str = "normal",
) -> None:
    """
    Logs one row of feature values into ml_training_data.csv.
    """
    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "file_path": file_path,
        "entropy": entropy,
        "size": size,
        "files_modified_last_10s": files_modified_last_10s,
        "rule_level": rule_level,
        "label": label,
    }

    file_exists = os.path.exists(ML_TRAINING_FILE)

    with open(ML_TRAINING_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


# ================================================================
# 2. LOAD ML ARTIFACTS (MODEL + SCALER)
# ================================================================
def load_ml_artifacts(model_path: str = MODEL_FILE, scaler_path: str = SCALER_FILE):
    """
    Load the ML model and scaler from disk.
    Called once at backend startup.
    """
    global ml_model, ml_scaler

    try:
        ml_model = joblib.load(model_path)
        ml_scaler = joblib.load(scaler_path)
        print("[ML] Model and scaler loaded successfully.")
    except Exception as e:
        print(f"[ML] Could not load ML artifacts: {e}")
        ml_model = None
        ml_scaler = None


# ================================================================
# 3. GET ML ANOMALY SCORE FOR ONE FILE
# ================================================================
def get_ml_anomaly(entropy: float, size: int, files_modified_last_10s: int):
    """
    Returns:
        - is_anomaly (bool)
        - ml_score  (float)

    If ML model is not loaded, we use a fallback rule:
        entropy >= 7.8  → anomaly (score = -1.0)
        else            → normal (score = 0.0)
    """
    # Fallback mode (no trained model)
    if ml_model is None or ml_scaler is None:
        if entropy is not None and entropy >= 7.8:
            return True, -1.0
        return False, 0.0

    # Normal mode (with trained IsolationForest)
    X = np.array([[entropy, size, files_modified_last_10s]], dtype=float)
    X_scaled = ml_scaler.transform(X)

    # IsolationForest: -1 = anomaly, 1 = normal
    pred = ml_model.predict(X_scaled)[0]
    score = float(ml_model.decision_function(X_scaled)[0])

    is_anomaly = (pred == -1)
    return is_anomaly, score


# ================================================================
# 4. COMBINE RULE ENGINE + ML PREDICTION
# ================================================================
def combine_levels(rule_level: str, is_anomaly: bool) -> str:
    """
    Combines your rule-engine output with ML anomaly.

    Priority logic:
        - If rule says "danger" → ALWAYS danger
        - If rule is "suspicious" AND ML is anomaly → danger
        - If rule is "suspicious" OR ML is anomaly → suspicious
        - Otherwise → safe
    """
    if rule_level == "danger" or (rule_level == "suspicious" and is_anomaly):
        return "danger"
    elif rule_level == "suspicious" or is_anomaly:
        return "suspicious"
    else:
        return "safe"
