import os

# ============================================================
# WINDOWS / SPARK CONFIG
# ============================================================

os.environ.pop("HADOOP_HOME", None) 
os.environ.pop("hadoop.home.dir", None) 
os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

# ============================================================
# IMPORTS
# ============================================================

from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col

from pyspark.sql.types import (
    StructType,
    StructField,
    DoubleType,
    StringType
)

# ============================================================
# SPARK SESSION
# ============================================================

spark = (
    SparkSession.builder
    .appName("HealthcareKafkaStreaming")
    .master("local[2]")
    .config("spark.driver.host", "127.0.0.1")
    .config("spark.driver.bindAddress", "127.0.0.1")
    .config(
        "spark.jars.packages",
        "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.1"
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("========================================")
print("SPARK STARTED:", spark.version)
print("========================================")

# ============================================================
# HEALTHCARE DATA SCHEMA
# ============================================================

schema = StructType([

    StructField("hour_from_admission", DoubleType(), True),
    StructField("heart_rate", DoubleType(), True),
    StructField("respiratory_rate", DoubleType(), True),
    StructField("spo2_pct", DoubleType(), True),
    StructField("temperature_c", DoubleType(), True),

    StructField("systolic_bp", DoubleType(), True),
    StructField("diastolic_bp", DoubleType(), True),

    StructField("oxygen_device", StringType(), True),
    StructField("oxygen_flow", DoubleType(), True),

    StructField("mobility_score", DoubleType(), True),
    StructField("nurse_alert", DoubleType(), True),

    StructField("wbc_count", DoubleType(), True),
    StructField("lactate", DoubleType(), True),
    StructField("creatinine", DoubleType(), True),
    StructField("crp_level", DoubleType(), True),
    StructField("hemoglobin", DoubleType(), True),

    StructField("sepsis_risk_score", DoubleType(), True),

    StructField("age", DoubleType(), True),
    StructField("gender", StringType(), True),

    StructField("comorbidity_index", DoubleType(), True),
    StructField("admission_type", StringType(), True),

    StructField("deterioration_next_12h", DoubleType(), True)
])

# ============================================================
# READ KAFKA STREAM
# ============================================================

kafka_stream = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "localhost:9092")
    .option("subscribe", "patient-vitals")
    .option("startingOffsets", "earliest")
    .load()
)

print("Kafka stream connected.")

# ============================================================
# PARSE JSON
# ============================================================

parsed_stream = (
    kafka_stream
    .select(
        from_json(
            col("value").cast("string"),
            schema
        ).alias("data")
    )
    .select("data.*")
)

# ============================================================
# OUTPUT TO CONSOLE
# ============================================================

query = (
    parsed_stream
    .writeStream
    .format("console")
    .outputMode("append")
    .option("truncate", False)
    .option("numRows", 10)
    .start()
)

print("========================================")
print("KAFKA -> SPARK STREAMING STARTED")
print("Topic: patient-vitals")
print("Waiting for healthcare data...")
print("========================================")

query.awaitTermination()