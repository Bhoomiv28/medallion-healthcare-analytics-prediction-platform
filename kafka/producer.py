import json
import time
import pandas as pd
from kafka import KafkaProducer

DATA_FILE = "data/silver/cleaned_vitals/patient_vitals_silver.csv"

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda x: json.dumps(x).encode("utf-8")
)

df = pd.read_csv(DATA_FILE)

print(f"Loaded {len(df)} records")

for index, row in df.head(1000).iterrows():

    data = row.where(pd.notnull(row), None).to_dict()

    producer.send(
        "patient-vitals",
        value=data
    )

    print(f"Sent record {index + 1}")

    time.sleep(0.05)

producer.flush()
producer.close()

print("Producer completed!")