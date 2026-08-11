import json
import joblib

from kafka import KafkaConsumer


# ============================================================
# CONFIG
# ============================================================

KAFKA_SERVER = "localhost:9092"
TOPIC = "healthcare-vitals"

MODEL_PATH = "models/deterioration_model.pkl"


# ============================================================
# LOAD MODEL
# ============================================================

model = joblib.load(MODEL_PATH)

print("ML model loaded successfully.")


# ============================================================
# CONSUMER
# ============================================================

consumer = KafkaConsumer(
    TOPIC,
    bootstrap_servers=KAFKA_SERVER,
    auto_offset_reset="latest",
    enable_auto_commit=True,
    group_id="healthcare-analytics",
    value_deserializer=lambda value:
        json.loads(value.decode("utf-8"))
)


print("Waiting for real-time healthcare data...\n")


# ============================================================
# FEATURE ORDER
# ============================================================

FEATURES = [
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
# PROCESS STREAM
# ============================================================

for message in consumer:

    data = message.value

    try:

        values = [
            float(data.get(feature, 0) or 0)
            for feature in FEATURES
        ]

        prediction = model.predict(
            [values]
        )[0]

        probability = model.predict_proba(
            [values]
        )[0][1]


        # ================================================
        # RISK LEVEL
        # ================================================

        if probability >= 0.70:
            risk = "HIGH"

        elif probability >= 0.40:
            risk = "MEDIUM"

        else:
            risk = "LOW"


        # ================================================
        # OUTPUT
        # ================================================

        print("\n" + "=" * 60)

        print("REAL-TIME PATIENT ANALYSIS")

        print("=" * 60)

        print(
            f"Heart Rate      : "
            f"{data.get('heart_rate')}"
        )

        print(
            f"SpO2            : "
            f"{data.get('spo2_pct')}"
        )

        print(
            f"Respiratory Rate: "
            f"{data.get('respiratory_rate')}"
        )

        print(
            f"Lactate         : "
            f"{data.get('lactate')}"
        )

        print(
            f"Sepsis Risk     : "
            f"{data.get('sepsis_risk_score')}"
        )

        print("-" * 60)

        print(
            f"Prediction      : "
            f"{'DETERIORATION' if prediction == 1 else 'STABLE'}"
        )

        print(
            f"Probability     : "
            f"{probability:.2%}"
        )

        print(
            f"Risk Level      : "
            f"{risk}"
        )

        if risk == "HIGH":

            print(
                "🚨 ALERT: HIGH RISK PATIENT"
            )

        print("=" * 60)


    except Exception as e:

        print(
            f"Processing error: {e}"
        )