# backend/train_ml_model.py
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

ML_TRAINING_FILE = "ml_training_data.csv"
MODEL_FILE = "ml_ransom_iforest.pkl"
SCALER_FILE = "ml_feature_scaler.pkl"

def train_model():
    df = pd.read_csv(ML_TRAINING_FILE)
    feature_cols = ["entropy", "size", "files_modified_last_10s"]
    X = df[feature_cols]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(
        n_estimators=200,
        contamination=0.03,
        random_state=42,
    )
    model.fit(X_scaled)

    joblib.dump(model, MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)

    print("✅ Model saved to", MODEL_FILE)
    print("✅ Scaler saved to", SCALER_FILE)

if __name__ == "__main__":
    train_model()
