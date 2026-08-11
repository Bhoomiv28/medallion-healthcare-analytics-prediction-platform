import pandas as pd
from pathlib import Path

# ============================================================
# PATHS
# ============================================================

SILVER_PATH = Path(
    "data/silver/cleaned_vitals/patient_vitals_silver.csv"
)

GOLD_DIR = Path("data/gold")
GOLD_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOAD SILVER
# ============================================================

print("Loading Silver data...")

df = pd.read_csv(SILVER_PATH)

print(f"Silver rows: {len(df):,}")
print(f"Silver columns: {len(df.columns)}")


# ============================================================
# BASIC TYPE CONVERSION
# ============================================================

numeric_columns = [
    "hour_from_admission",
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
    "comorbidity_index",
    "deterioration_next_12h"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")


# ============================================================
# GOLD 1 — PATIENT RISK
# ============================================================

risk_columns = [
    "sepsis_risk_score",
    "lactate",
    "heart_rate",
    "respiratory_rate",
    "spo2_pct",
    "systolic_bp"
]

risk_df = df[risk_columns].copy()

risk_df["risk_score"] = (
    risk_df["sepsis_risk_score"].fillna(0) * 0.5
    + risk_df["lactate"].fillna(0) * 10
    + risk_df["heart_rate"].fillna(0) / 20
    + risk_df["respiratory_rate"].fillna(0) / 5
    + (100 - risk_df["spo2_pct"].fillna(100)) * 2
    + (100 - risk_df["systolic_bp"].fillna(100)).clip(lower=0)
)

df["calculated_risk_score"] = risk_df["risk_score"]

df["risk_level"] = pd.cut(
    df["calculated_risk_score"],
    bins=[-float("inf"), 50, 100, float("inf")],
    labels=["LOW", "MEDIUM", "HIGH"]
)


# ============================================================
# GOLD 2 — VITAL STATUS
# ============================================================

df["vital_status"] = "STABLE"

df.loc[
    (df["spo2_pct"] < 92)
    | (df["heart_rate"] > 120)
    | (df["respiratory_rate"] > 25),
    "vital_status"
] = "CRITICAL"

df.loc[
    (
        (df["spo2_pct"] >= 92)
        & (df["spo2_pct"] < 95)
    )
    | (
        (df["heart_rate"] >= 100)
        & (df["heart_rate"] <= 120)
    )
    | (
        (df["respiratory_rate"] >= 20)
        & (df["respiratory_rate"] <= 25)
    ),
    "vital_status"
] = "WARNING"


# ============================================================
# GOLD 3 — HIGH RISK PATIENT-HOUR RECORDS
# ============================================================

high_risk = df[
    (df["risk_level"] == "HIGH")
    | (df["vital_status"] == "CRITICAL")
    | (df["deterioration_next_12h"] == 1)
].copy()

high_risk_path = GOLD_DIR / "high_risk_patients.csv"

high_risk.to_csv(
    high_risk_path,
    index=False
)


# ============================================================
# GOLD 4 — RISK SUMMARY
# ============================================================

risk_summary = (
    df.groupby("risk_level", observed=False)
    .agg(
        records=("risk_level", "size"),
        avg_sepsis_risk=("sepsis_risk_score", "mean"),
        avg_heart_rate=("heart_rate", "mean"),
        avg_spo2=("spo2_pct", "mean"),
        avg_lactate=("lactate", "mean")
    )
    .reset_index()
)

risk_summary_path = GOLD_DIR / "risk_summary.csv"

risk_summary.to_csv(
    risk_summary_path,
    index=False
)


# ============================================================
# GOLD 5 — CLINICAL KPI SUMMARY
# ============================================================

kpis = pd.DataFrame({
    "metric": [
        "total_records",
        "high_risk_records",
        "critical_records",
        "warning_records",
        "stable_records",
        "deterioration_events",
        "average_sepsis_risk",
        "average_spo2",
        "average_heart_rate",
        "average_lactate"
    ],
    "value": [
        len(df),
        len(df[df["risk_level"] == "HIGH"]),
        len(df[df["vital_status"] == "CRITICAL"]),
        len(df[df["vital_status"] == "WARNING"]),
        len(df[df["vital_status"] == "STABLE"]),
        int(df["deterioration_next_12h"].sum()),
        df["sepsis_risk_score"].mean(),
        df["spo2_pct"].mean(),
        df["heart_rate"].mean(),
        df["lactate"].mean()
    ]
})

kpi_path = GOLD_DIR / "clinical_kpis.csv"

kpis.to_csv(
    kpi_path,
    index=False
)


# ============================================================
# GOLD 6 — AGE GROUP ANALYTICS
# ============================================================

df["age_group"] = pd.cut(
    df["age"],
    bins=[0, 18, 40, 60, 80, 120],
    labels=[
        "0-18",
        "19-40",
        "41-60",
        "61-80",
        "81+"
    ]
)

age_summary = (
    df.groupby("age_group", observed=False)
    .agg(
        records=("age", "size"),
        avg_risk=("sepsis_risk_score", "mean"),
        deterioration_events=(
            "deterioration_next_12h",
            "sum"
        )
    )
    .reset_index()
)

age_summary.to_csv(
    GOLD_DIR / "age_group_summary.csv",
    index=False
)


# ============================================================
# GOLD 7 — OXYGEN DEVICE ANALYTICS
# ============================================================

oxygen_summary = (
    df.groupby("oxygen_device", dropna=False)
    .agg(
        records=("oxygen_device", "size"),
        avg_spo2=("spo2_pct", "mean"),
        avg_risk=("sepsis_risk_score", "mean"),
        deterioration_events=(
            "deterioration_next_12h",
            "sum"
        )
    )
    .reset_index()
)

oxygen_summary.to_csv(
    GOLD_DIR / "oxygen_device_summary.csv",
    index=False
)


# ============================================================
# GOLD 8 — ADMISSION TYPE ANALYTICS
# ============================================================

admission_summary = (
    df.groupby("admission_type", dropna=False)
    .agg(
        records=("admission_type", "size"),
        avg_risk=("sepsis_risk_score", "mean"),
        avg_lactate=("lactate", "mean"),
        deterioration_events=(
            "deterioration_next_12h",
            "sum"
        )
    )
    .reset_index()
)

admission_summary.to_csv(
    GOLD_DIR / "admission_type_summary.csv",
    index=False
)


# ============================================================
# COMPLETE
# ============================================================

print("\n======================================")
print("GOLD TRANSFORMATION COMPLETE")
print("======================================")

print(f"Gold directory: {GOLD_DIR}")
print(f"High-risk records: {len(high_risk):,}")
print(f"Risk summary: {risk_summary_path}")
print(f"KPI summary: {kpi_path}")
print("Age summary: data/gold/age_group_summary.csv")
print("Oxygen summary: data/gold/oxygen_device_summary.csv")
print("Admission summary: data/gold/admission_type_summary.csv")