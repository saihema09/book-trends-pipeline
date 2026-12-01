import sys
import psycopg2
import pyarrow.dataset as ds

week = sys.argv[1]

conn = psycopg2.connect(host="localhost", port=5432, dbname="taxi",
                        user="taxi", password="taxi")
conn.autocommit = False
cur = conn.cursor()

cur.execute("CREATE SCHEMA IF NOT EXISTS books")
cur.execute("""
    CREATE TABLE IF NOT EXISTS books.silver_books (
        work_id text,
        title text,
        first_publish_date text,
        author_keys text,
        subject_count int,
        week text,
        PRIMARY KEY (work_id, week)
    )""")
cur.execute("""
    CREATE TABLE IF NOT EXISTS books.gold_author_trends (
        author_key text,
        week text,
        books_trending int,
        titles text,
        PRIMARY KEY (author_key, week)
    )""")

# Idempotent: remove this week's rows before inserting
cur.execute("DELETE FROM books.silver_books WHERE week = %s", (week,))
cur.execute("DELETE FROM books.gold_author_trends WHERE week = %s", (week,))

silver = ds.dataset(f"data/silver/week={week}").to_table().to_pylist()
for r in silver:
    cur.execute("""INSERT INTO books.silver_books
        (work_id, title, first_publish_date, author_keys, subject_count, week)
        VALUES (%s, %s, %s, %s, %s, %s)""",
        (r["work_id"], r["title"], r["first_publish_date"],
         r["author_keys"], r["subject_count"], r["week"]))

gold = ds.dataset(f"data/gold/author_trends/week={week}").to_table().to_pylist()
for r in gold:
    cur.execute("""INSERT INTO books.gold_author_trends
        (author_key, week, books_trending, titles)
        VALUES (%s, %s, %s, %s)""",
        (r["author_key"], r["week"], r["books_trending"], r["titles"]))

conn.commit()
conn.close()
print(f"Loaded silver_books: {len(silver)}, gold_author_trends: {len(gold)}")
