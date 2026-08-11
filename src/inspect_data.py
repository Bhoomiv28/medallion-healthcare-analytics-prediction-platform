import pandas as pd
from pathlib import Path

DATA_DIR = Path("data/raw/hospital_deterioration_ml_ready")

files = list(DATA_DIR.glob("*.csv"))

print("=" * 60)
print("HEALTHCARE DATASET INSPECTION")
print("=" * 60)

print(f"Number of CSV files: {len(files)}")

df = pd.read_csv(files[0])

print("\nFirst file:")
print(files[0].name)

print("\nShape:")
print(df.shape)

print("\nColumns:")
for column in df.columns:
    print("-", column)

print("\nFirst 5 rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())