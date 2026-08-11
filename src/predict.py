import pandas as pd
import joblib

MODEL_PATH = "models/deterioration_model.pkl"

model = joblib.load(MODEL_PATH)

sample = pd.DataFrame([{
    "heart_rate": 125,
    "respiratory_rate": 28,
    "spo2_pct": 89,
    "temperature_c": 38.5,
    "systolic_bp": 90,
    "diastolic_bp": 60,
    "oxygen_flow": 5,
    "mobility_score": 2,
    "wbc_count": 15,
    "lactate": 3.5,
    "creatinine": 1.8,
    "crp_level": 120,
    "hemoglobin": 11,
    "sepsis_risk_score": 0.85,
    "age": 68,
    "comorbidity_index": 4
}])

prediction = model.predict(sample)[0]
probability = model.predict_proba(sample)[0][1]

print("\n================================")
print("PATIENT PREDICTION")
print("================================")

print(
    "Deterioration:",
    "YES" if prediction == 1 else "NO"
)

print(
    f"Probability: {probability:.2%}"
)

if probability >= 0.70:
    risk = "HIGH"
elif probability >= 0.40:
    risk = "MEDIUM"
else:
    risk = "LOW"

print(f"Risk Level: {risk}")