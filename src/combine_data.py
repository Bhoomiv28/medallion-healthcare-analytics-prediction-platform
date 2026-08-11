import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/hospital_deterioration_ml_ready")
OUTPUT_DIR = Path("data/raw")
OUTPUT_FILE = OUTPUT_DIR / "healthcare_vitals_raw.csv"

files = sorted(DATA_DIR.glob("*.csv"))

print(f"Found {len(files)} CSV files")

dataframes = []

for file in files:
    print(f"Reading: {file.name}")
    df = pd.read_csv(file)
    dataframes.append(df)

combined_df = pd.concat(dataframes, ignore_index=True)

combined_df.to_csv(OUTPUT_FILE, index=False)

print("\n" + "=" * 60)
print("COMBINATION COMPLETE")
print("=" * 60)

print(f"Total rows: {len(combined_df)}")
print(f"Total columns: {len(combined_df.columns)}")
print(f"Saved to: {OUTPUT_FILE}")