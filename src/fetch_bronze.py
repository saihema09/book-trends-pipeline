import json, sys, time, pathlib
from datetime import date
import requests

HEADERS = {"User-Agent": "book-trends-project/1.0 chitlurihemasai99@gmail.com"}
WORK_IDS = ["OL15626917W", "OL27448W", "OL1168083W", "OL45883W", "OL82563W"]

week = sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()
out_dir = pathlib.Path(f"data/bronze/week={week}")
out_dir.mkdir(parents=True, exist_ok=True)

for work_id in WORK_IDS:
    url = f"https://openlibrary.org/works/{work_id}.json"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    (out_dir / f"{work_id}.json").write_text(resp.text, encoding="utf-8")
    print(f"saved {work_id}")
    time.sleep(1)  # be polite to the API

print(f"Bronze written to {out_dir}")
