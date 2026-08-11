import pandas as pd
from pathlib import Path
from datetime import datetime

INPUT_FILE = Path("data/raw/healthcare_vitals_raw.csv")
OUTPUT_DIR = Path("data/bronze/patient_vitals")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Reading raw healthcare data...")

df = pd.read_csv(INPUT_FILE)

# Bronze = raw data + ingestion metadata
df["ingestion_timestamp"] = datetime.now()

output_file = OUTPUT_DIR / "patient_vitals_bronze.csv"

df.to_csv(output_file, index=False)

print("\nBRONZE INGESTION COMPLETE")
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")
print(f"Output: {output_file}")