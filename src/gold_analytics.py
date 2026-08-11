import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/silver/cleaned_vitals/patient_vitals_silver.csv")

GOLD_DIR = Path("data/gold")
RISK_DIR = GOLD_DIR / "patient_risk"
KPI_DIR = GOLD_DIR / "clinical_kpis"
ALERT_DIR = GOLD_DIR / "alerts"

RISK_DIR.mkdir(parents=True, exist_ok=True)
KPI_DIR.mkdir(parents=True, exist_ok=True)
ALERT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("Silver rows:", len(df))

# -----------------------------
# 1. Patient Risk Dataset
# -----------------------------

risk_columns = [
    "hour_from_admission",
    "heart_rate",
    "respiratory_rate",
    "spo2_pct",
    "temperature_c",
    "systolic_bp",
    "diastolic_bp",
    "oxygen_device",
    "oxygen_flow",
    "nurse_alert",
    "lactate",
    "creatinine",
    "crp_level",
    "sepsis_risk_score",
    "age",
    "comorbidity_index",
    "deterioration_next_12h"
]

risk_df = df[risk_columns].copy()

# Create a simple rule-based risk score for analytics/dashboard
risk_df["risk_score"] = (
    (risk_df["heart_rate"] > 100).astype(int) * 15
    + (risk_df["respiratory_rate"] > 22).astype(int) * 15
    + (risk_df["spo2_pct"] < 92).astype(int) * 20
    + (risk_df["temperature_c"] > 38).astype(int) * 10
    + (risk_df["systolic_bp"] < 90).astype(int) * 15
    + (risk_df["lactate"] > 2).astype(int) * 10
    + (risk_df["sepsis_risk_score"] > 0.5).astype(int) * 15
)

risk_df["risk_score"] = risk_df["risk_score"].clip(0, 100)

risk_df["risk_level"] = pd.cut(
    risk_df["risk_score"],
    bins=[-1, 30, 60, 100],
    labels=["LOW", "MEDIUM", "HIGH"]
)

risk_df.to_csv(
    RISK_DIR / "patient_risk.csv",
    index=False
)

# -----------------------------
# 2. Clinical KPIs
# -----------------------------

kpis = pd.DataFrame({
    "metric": [
        "total_records",
        "average_heart_rate",
        "average_spo2",
        "average_temperature",
        "average_respiratory_rate",
        "high_risk_records",
        "deterioration_records"
    ],
    "value": [
        len(df),
        df["heart_rate"].mean(),
        df["spo2_pct"].mean(),
        df["temperature_c"].mean(),
        df["respiratory_rate"].mean(),
        (risk_df["risk_level"] == "HIGH").sum(),
        df["deterioration_next_12h"].sum()
    ]
})

kpis.to_csv(
    KPI_DIR / "clinical_kpis.csv",
    index=False
)

# -----------------------------
# 3. Alerts
# -----------------------------

alerts = risk_df[
    (risk_df["risk_level"] == "HIGH") |
    (risk_df["nurse_alert"] == 1)
].copy()

alerts.to_csv(
    ALERT_DIR / "clinical_alerts.csv",
    index=False
)

print("\nGOLD LAYER COMPLETE")
print("Risk records:", len(risk_df))
print("High risk:", (risk_df["risk_level"] == "HIGH").sum())
print("Alerts:", len(alerts))
print("\nFiles created:")
print(RISK_DIR / "patient_risk.csv")
print(KPI_DIR / "clinical_kpis.csv")
print(ALERT_DIR / "clinical_alerts.csv")