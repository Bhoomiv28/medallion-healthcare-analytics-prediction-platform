from pyspark.sql import SparkSession
import os

os.environ["SPARK_LOCAL_IP"] = "127.0.0.1"

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("TestSpark")
    .config("spark.driver.host", "127.0.0.1")
    .config("spark.driver.bindAddress", "127.0.0.1")
    .config("spark.driver.port", "4041")
    .getOrCreate()
)

print("SPARK STARTED:", spark.version)

spark.range(5).show()

spark.stop()