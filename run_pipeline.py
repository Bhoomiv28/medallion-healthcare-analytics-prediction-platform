import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# ============================================================
# PIPELINE STEPS
# ============================================================

steps = [
    ("Silver Transformation", ROOT / "src" / "silver_transformation.py"),
    ("Gold Transformation", ROOT / "src" / "gold_transformation.py"),
    ("ML Model Training", ROOT / "src" / "prediction_model.py"),
    ("ML Predictions", ROOT / "src" / "ml_prediction.py"),
]

# ============================================================
# EXPECTED OUTPUTS
# ============================================================

expected_outputs = [
    ROOT / "data" / "silver" / "cleaned_vitals" /
    "patient_vitals_silver.csv",

    ROOT / "data" / "gold" / "clinical_kpis" /
    "clinical_kpis.csv",

    ROOT / "data" / "gold" / "alerts" /
    "clinical_alerts.csv",

   ROOT / "data" / "gold" / "patient_risk" /
    "ml_predictions.csv",

    ROOT / "models" / "deterioration_model.pkl",

    ROOT / "models" / "feature_importance.csv",
]

# ============================================================
# HEADER
# ============================================================

print("\n" + "=" * 60)
print("       HEALTHCARE ANALYTICS PIPELINE")
print("=" * 60)

# ============================================================
# RUN PIPELINE
# ============================================================

for name, script in steps:

    print(f"\n>>> Running: {name}")
    print("-" * 60)

    if not script.exists():
        print(f"❌ Script not found: {script}")
        sys.exit(1)

    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT
    )

    if result.returncode != 0:
        print(f"\n❌ Pipeline stopped at: {name}")
        sys.exit(result.returncode)

    print(f"✅ {name} completed successfully")

# ============================================================
# OUTPUT VALIDATION
# ============================================================

print("\n" + "=" * 60)
print("             OUTPUT VALIDATION")
print("=" * 60)

all_outputs_exist = True

for output in expected_outputs:

    if output.exists():
        size_mb = output.stat().st_size / (1024 * 1024)
        print(f"✅ {output.relative_to(ROOT)} ({size_mb:.2f} MB)")
    else:
        print(f"❌ MISSING: {output.relative_to(ROOT)}")
        all_outputs_exist = False

# ============================================================
# FINAL STATUS
# ============================================================

print("\n" + "=" * 60)

if all_outputs_exist:
    print("✅ PIPELINE COMPLETED SUCCESSFULLY")
    print("✅ ALL EXPECTED OUTPUTS VERIFIED")
else:
    print("❌ PIPELINE COMPLETED WITH MISSING OUTPUTS")
    sys.exit(1)

print("=" * 60)

