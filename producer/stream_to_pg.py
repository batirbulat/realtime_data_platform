import json
import os

import psycopg
import requests

URL = "https://stream.wikimedia.org/v2/stream/recentchange"
HEADERS = {"User-Agent": "realtime-data-platform/0.1 (bulat2444@gmail.com)"}
BATCH_SIZE = 100

DSN = (
    "host=localhost port=5432 "
    f"dbname={os.getenv('POSTGRES_DB', 'stream')} "
    f"user={os.getenv('POSTGRES_USER', 'app')} "
    f"password={os.getenv('POSTGRES_PASSWORD', 'app')}"
)

INSERT_SQL = """
    INSERT INTO raw_recentchange
        (event_id, event_ts, wiki, event_type, title, user_name, is_bot, server_name)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (event_id) DO NOTHING
"""


def parse_event(raw: str) -> tuple:
    e = json.loads(raw)
    return (
        e["meta"]["id"],
        e["meta"]["dt"],
        e.get("wiki"),
        e.get("type"),
        e.get("title"),
        e.get("user"),
        e.get("bot"),
        e.get("server_name"),
    )


def main():
    batch = []
    with psycopg.connect(DSN) as conn:
        r = requests.get(URL, headers=HEADERS, stream=True, timeout=30)
        for line in r.iter_lines():
            if not line:
                continue
            text = line.decode()
            if not text.startswith("data: "):
                continue

            batch.append(parse_event(text.removeprefix("data: ")))

            if len(batch) >= BATCH_SIZE:
                with conn.cursor() as cur:
                    cur.executemany(INSERT_SQL, batch)
                conn.commit()
                print(f"inserted {len(batch)}")
                batch.clear()


if __name__ == "__main__":
    main()