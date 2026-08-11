import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib


INPUT_FILE = Path("data/silver/cleaned_vitals/patient_vitals_silver.csv")
MODEL_DIR = Path("models")

MODEL_DIR.mkdir(exist_ok=True)

df = pd.read_csv(INPUT_FILE)

target = "deterioration_next_12h"

features = [
    "heart_rate",
    "respiratory_rate",
    "spo2_pct",
    "temperature_c",
    "systolic_bp",
    "diastolic_bp",
    "oxygen_flow",
    "mobility_score",
    "nurse_alert",
    "wbc_count",
    "lactate",
    "creatinine",
    "crp_level",
    "hemoglobin",
    "sepsis_risk_score",
    "age",
    "gender",
    "comorbidity_index",
    "admission_type"
]

X = df[features]
y = df[target]

categorical = [
    "gender",
    "admission_type"
]

numeric = [
    col for col in features
    if col not in categorical
]

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric),
    ("categorical", categorical_pipeline, categorical)
])

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1,
    class_weight="balanced"
)

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("model", model)
])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training model...")

pipeline.fit(X_train, y_train)

predictions = pipeline.predict(X_test)

print("\nMODEL RESULTS")
print("=" * 50)
print("Accuracy:", accuracy_score(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

joblib.dump(
    pipeline,
    MODEL_DIR / "deterioration_model.pkl"
)

print("\nModel saved:")
print("models/deterioration_model.pkl")