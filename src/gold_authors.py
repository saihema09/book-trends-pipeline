import sys
from pyspark.sql import SparkSession, functions as F

week = sys.argv[1]

spark = (SparkSession.builder.appName("book-gold")
         .master("local[*]").getOrCreate())
spark.sparkContext.setLogLevel("WARN")

silver = spark.read.parquet(f"data/silver/week={week}")

gold = (silver
    .withColumn("author_key", F.explode(F.split(F.col("author_keys"), ",")))
    .filter(F.col("author_key") != "")
    .groupBy("author_key", "week")
    .agg(F.count("work_id").alias("books_trending"),
         F.collect_list("title").alias("titles"))
    .withColumn("titles", F.array_join(F.col("titles"), "; ")))

out = f"data/gold/author_trends/week={week}"
gold.write.mode("overwrite").parquet(out)

print(f"Gold author rows: {gold.count()}")
spark.stop()
