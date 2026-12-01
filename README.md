# Book Trends Pipeline (Open Library)

A Bronze, Silver, and Gold pipeline that collects a fixed set of Open Library works each week and builds author-level trend tables.

## Architecture

```mermaid
flowchart LR
    A[Open Library API] --> B[Bronze: raw JSON per work and week]
    B --> C[Silver: parsed, cleaned, deduplicated books]
    C --> D[Gold: books per author per week]
```

## Tech stack

- Python and requests (API calls)
- PySpark (Silver and Gold transformations)
- PostgreSQL (local prototype, `books` schema)
- Databricks Free Edition (Delta tables, MERGE on work and week)

## Layers

| Layer | Local table | Databricks table | What it holds |
|---|---|---|---|
| Bronze | data/bronze | `books_bronze` | Raw JSON text per work per week |
| Silver | `books.silver_books` | `books_silver` | One row per work per week |
| Gold | `books.gold_author_trends` | `authors_gold` | One row per author per week |

## Data quality

- Silver rejects works with no title and saves them to `data/quality/rejected/` with a count.
- Keys: `work_id` + `week` in Silver, `author_key` + `week` in Gold.

## Results (weeks 2026-12-01 and 2026-12-08)

| Layer | 2026-12-01 | 2026-12-08 |
|---|---|---|
| Bronze files | 5 | 5 |
| Silver rows | 4 (1 rejected) | 4 (1 rejected) |
| Gold rows | 4 | 4 |

Both platforms produce the same counts.

## How to run (local)

```bash
python src/fetch_bronze.py 2026-12-08
python src/silver_books.py 2026-12-08
python src/gold_authors.py 2026-12-08
python src/load_books.py 2026-12-08
```

## Limitations

- The data is a fixed sample of five works, not an official bestseller list. Open Library does not publish one.
- Both weeks contain the same works, so this shows the pipeline handles multiple weeks, not real trend changes.
- Runs are manual. There is no scheduler yet.

## Next steps

- Fetch works from Open Library search to build a larger list.
- Schedule weekly runs as a Databricks Job.
