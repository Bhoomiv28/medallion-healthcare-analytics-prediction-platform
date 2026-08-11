import json
import time
import pandas as pd

from kafka import KafkaProducer


# ============================================================
# CONFIG
# ============================================================

KAFKA_SERVER = "localhost:9092"
TOPIC = "healthcare-vitals"

DATA_PATH = (
    "data/silver/cleaned_vitals/"
    "patient_vitals_silver.csv"
)


# ============================================================
# KAFKA PRODUCER
# ============================================================

producer = KafkaProducer(
    bootstrap_servers=KAFKA_SERVER,
    value_serializer=lambda value:
        json.dumps(value).encode("utf-8")
)


# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(DATA_PATH)

print(f"Loaded {len(df):,} records")


# ============================================================
# SEND RECORDS
# ============================================================

print("\nStarting real-time healthcare stream...")
print("Press CTRL+C to stop.\n")


try:

    for index, row in df.iterrows():

        record = row.to_dict()

        # Convert NaN values to None
        record = {
            key: (
                None
                if pd.isna(value)
                else value
            )
            for key, value in record.items()
        }

        producer.send(
            TOPIC,
            value=record
        )

        print(
            f"Sent record {index + 1}: "
            f"HR={record.get('heart_rate')} | "
            f"SpO2={record.get('spo2_pct')} | "
            f"Risk={record.get('sepsis_risk_score')}"
        )

        time.sleep(0.5)


except KeyboardInterrupt:

    print("\nProducer stopped.")


finally:

    producer.flush()
    producer.close()