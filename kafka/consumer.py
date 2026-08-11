import json
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "patient-vitals",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="healthcare-consumer",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)

print("Waiting for patient vital data...\n")

count = 0

for message in consumer:

    data = message.value

    count += 1

    print(
        f"Record {count} | "
        f"HR: {data.get('heart_rate')} | "
        f"SpO2: {data.get('spo2_pct')} | "
        f"Risk: {data.get('sepsis_risk_score')}"
    )

    if count >= 20:
        break

consumer.close()

print("\nConsumer finished.")