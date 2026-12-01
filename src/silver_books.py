import sys, json, pathlib
from pyspark.sql import SparkSession, functions as F

week = sys.argv[1]
bronze_dir = pathlib.Path(f"data/bronze/week={week}")

rows = []
for f in bronze_dir.glob("*.json"):
    d = json.loads(f.read_text(encoding="utf-8"))
    authors = [a["author"]["key"] for a in d.get("authors", []) if "author" in a]
    rows.append({
        "work_id": d["key"].split("/")[-1],
        "title": d.get("title", "").strip(),
        "first_publish_date": d.get("first_publish_date"),
        "author_keys": ",".join(authors),
        "subject_count": len(d.get("subjects", [])),
        "week": week,
    })

spark = (SparkSession.builder.appName("book-silver")
         .master("local[*]").getOrCreate())
spark.sparkContext.setLogLevel("WARN")

df = spark.createDataFrame(rows)
df = spark.createDataFrame(rows)
rejected = df.filter(F.col("title") == "")
silver = (df
    .filter(F.col("title") != "")
    .dropDuplicates(["work_id"])
    .withColumn("title", F.initcap(F.col("title"))))

rejected.write.mode("overwrite").json(f"data/quality/rejected/week={week}")
print(f"Rejected rows (no title): {rejected.count()}")

out = f"data/silver/week={week}"
silver.write.mode("overwrite").parquet(out)

print(f"Bronze files: {len(rows)}")
print(f"Silver rows: {silver.count()}")
spark.stop()
