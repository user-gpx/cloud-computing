# benchmark.py
import time
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# 1️⃣ Pandas 单机测试
pdf = pd.read_csv("douban_movies.csv")
start = time.time()
top10_pd = pdf.sort_values("rating_score", ascending=False).head(10)
end = time.time()
print(f"Pandas Top-10耗时: {end - start:.2f}s")

# 2️⃣ PySpark 单 executor
spark = SparkSession.builder.appName("Benchmark").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
PATH = "file:///opt/spark/work/douban_movies.csv"
df = spark.read.csv(PATH, header=True, inferSchema=True)

start = time.time()
top10_spark1 = df.orderBy(F.desc("rating_score")).limit(10)
top10_spark1.collect()
end = time.time()
print(f"PySpark 1 executor Top-10耗时: {end - start:.2f}s")

# 3️⃣ PySpark 2 executor（executorInstances=2）同样逻辑
# 可在 sparkapplication.yaml 中修改 executor.instances=2 提交作业
start = time.time()
top10_spark2 = df.orderBy(F.desc("rating_score")).limit(10)
top10_spark2.collect()
end = time.time()
print(f"PySpark 2 executor Top-10耗时: {end - start:.2f}s")

spark.stop()