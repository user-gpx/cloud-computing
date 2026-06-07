# analyze.py
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark = SparkSession.builder.appName("DataAnalysis").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

PATH = "file:///opt/spark/work/douban_movies.csv"
df = spark.read.csv(PATH, header=True, inferSchema=True)

# 注册临时表
df.createOrReplaceTempView("movies")

# 1️⃣ GROUP BY 聚合：每年电影数量
year_count = df.groupBy("year").count().orderBy("year")
year_count.show(10)

# 2️⃣ Top-N：评分最高前10电影
top10 = df.orderBy(F.desc("rating_score")).select("title", "rating_score").limit(10)
top10.show(truncate=False)

# 3️⃣ 时间维度趋势分析（按年份平均评分）
trend = df.groupBy("year").agg(F.avg("rating_score").alias("avg_rating")).orderBy("year")
trend.show(10)

# 4️⃣ 窗口函数示例：按导演统计电影数量排名
window = Window.partitionBy("directors").orderBy(F.desc("rating_score"))
df_with_rank = df.withColumn("rank", F.row_number().over(window))
df_with_rank.select("title", "directors", "rating_score", "rank").show(10)

spark.stop()