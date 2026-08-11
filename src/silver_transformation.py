import pandas as pd
from pathlib import Path

INPUT_FILE = Path("data/bronze/patient_vitals/patient_vitals_bronze.csv")
OUTPUT_DIR = Path("data/silver/cleaned_vitals")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("Original rows:", len(df))

# Remove exact duplicates
df = df.drop_duplicates()

# Numeric columns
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
    "comorbidity_index"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Basic physiological validation
df = df[
    (df["heart_rate"].isna()) |
    (df["heart_rate"].between(20, 250))
]

df = df[
    (df["respiratory_rate"].isna()) |
    (df["respiratory_rate"].between(5, 80))
]

df = df[
    (df["spo2_pct"].isna()) |
    (df["spo2_pct"].between(50, 100))
]

df = df[
    (df["temperature_c"].isna()) |
    (df["temperature_c"].between(25, 45))
]

df = df[
    (df["systolic_bp"].isna()) |
    (df["systolic_bp"].between(50, 250))
]

df = df[
    (df["diastolic_bp"].isna()) |
    (df["diastolic_bp"].between(20, 150))
]

# Save Silver
output_file = OUTPUT_DIR / "patient_vitals_silver.csv"

df.to_csv(output_file, index=False)

print("\nSILVER TRANSFORMATION COMPLETE")
print("Clean rows:", len(df))
print("Removed rows:", "calculate below")

print("Output:", output_file)