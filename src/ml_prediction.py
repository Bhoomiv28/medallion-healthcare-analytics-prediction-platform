
import pandas as pd
import joblib
from pathlib import Path

# ============================================================
# PATHS
# ============================================================

MODEL = "models/deterioration_model.pkl"

INPUT = "data/silver/cleaned_vitals/patient_vitals_silver.csv"

OUTPUT_DIR = Path("data/gold/patient_risk")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = OUTPUT_DIR / "ml_predictions.csv"

# ============================================================
# LOAD MODEL
# ============================================================

print("Loading trained model...")

model = joblib.load(MODEL)

# ============================================================
# LOAD SILVER DATA
# ============================================================

print("Loading Silver dataset...")

df = pd.read_csv(INPUT)

print(f"Rows: {len(df):,}")

# ============================================================
# FEATURES
# Must exactly match prediction_model.py
# ============================================================

features = [
    "heart_rate",
    "respiratory_rate",
    "spo2_pct",
    "temperature_c",
    "systolic_bp",
    "diastolic_bp",
    "oxygen_flow",
    "mobility_score",
    "wbc_count",
    "lactate",
    "creatinine",
    "crp_level",
    "hemoglobin",
    "sepsis_risk_score",
    "age",
    "comorbidity_index"
]

# ============================================================
# PREPARE FEATURES
# ============================================================

X = df[features].copy()

for col in features:
    X[col] = pd.to_numeric(X[col], errors="coerce")

# Handle missing values
X = X.fillna(X.median())

# ============================================================
# PREDICTION
# ============================================================

print("Generating predictions...")

df["prediction"] = model.predict(X)

df["risk_probability"] = model.predict_proba(X)[:, 1]

# ============================================================
# RISK LEVEL
# ============================================================

df["risk_level"] = pd.cut(
    df["risk_probability"],
    bins=[-0.01, 0.30, 0.60, 1.0],
    labels=["LOW", "MEDIUM", "HIGH"]
)

# ============================================================
# SAVE
# ============================================================

df.to_csv(OUTPUT, index=False)

# ============================================================
# SUMMARY
# ============================================================

print("\n======================================")
print("ML PREDICTION COMPLETE")
print("======================================")

print("\nRisk distribution:")
print(df["risk_level"].value_counts())

print("\nPrediction distribution:")
print(df["prediction"].value_counts())

print(f"\nSaved to: {OUTPUT}")