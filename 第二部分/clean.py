from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("DataCleaning").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

PATH = "file:///opt/spark/work/douban_movies.csv"

# 读取 CSV：multiLine 解决 summary 中换行导致错行的问题
df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "false")
    .option("multiLine", "true")
    .option("escape", '"')
    .option("quote", '"')
    .csv(PATH)
)

# 空字符串转 NULL
for c in df.columns:
    df = df.withColumn(
        c,
        F.when(F.trim(F.col(c)) == "", None).otherwise(F.col(c))
    )

print("\n=== Schema ===")
df.printSchema()

print("\n=== 前 5 行 ===")
df.show(5, truncate=False)

total = df.count()
print(f"\n清洗前行数：{total}")

print("\n=== 各字段缺失值比例 ===")
for c in df.columns:
    missing = df.filter(F.col(c).isNull()).count()
    print(f"{c}: {missing} / {total} = {missing / total * 100:.2f}%")

# -------------------------------
# 策略1：dropna
# 字段：rating_score
# 原因：评分字段用于统计分析，缺失或非法值会影响均值、标准差等结果，因此删除
# 先转 double，非法字符串会变成 null
df1 = df.withColumn("rating_score", F.col("rating_score").cast("double"))
df1 = df1.dropna(subset=["rating_score"])

# -------------------------------
# 策略2：fillna
# 字段：title
# 原因：标题缺失比例较高，直接删除会损失大量数据，因此用 Unknown 填充
df2 = df1.fillna({"title": "Unknown"})

# 其他数值字段转类型，方便统计
df2 = (
    df2
    .withColumn("year", F.col("year").cast("int"))
    .withColumn("rating_count", F.col("rating_count").cast("int"))
    .withColumn("collect_count", F.col("collect_count").cast("int"))
)

final = df2.count()

print("\n=== 清洗前后行数对比 ===")
print(f"清洗前：{total}")
print(f"清洗后：{final}")
print(f"删除行数：{total - final} ({(total - final) / total * 100:.2f}%)")

print("\n=== 清洗后 Schema ===")
df2.printSchema()

print("\n=== 数值字段基本统计 ===")
df2.select(
    "year",
    "rating_score",
    "rating_count",
    "collect_count"
).describe().show()

print("\n=== 清洗后前 5 行 ===")
df2.show(5, truncate=False)

spark.stop()