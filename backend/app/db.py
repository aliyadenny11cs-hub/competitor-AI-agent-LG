import os
import json
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

_conn = None

def get_conn():
    global _conn
    if _conn is None:
        if not DATABASE_URL:
            return None
        import psycopg
        _conn = psycopg.connect(DATABASE_URL, autocommit=True)
    return _conn

def init_db():
    conn = get_conn()
    if conn is None:
        return False
    with conn.cursor() as cur:
        cur.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id SERIAL PRIMARY KEY,
            company TEXT NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW(),
            result JSONB NOT NULL
        );
        """)
    return True

@contextmanager
def cursor():
    conn = get_conn()
    if conn is None:
        yield None
        return
    with conn.cursor() as cur:
        yield cur

def save_search(company: str, result: dict) -> int | None:
    conn = get_conn()
    if conn is None:
        return None
    with conn.cursor() as cur:
        cur.execute("INSERT INTO searches (company, result) VALUES (%s, %s) RETURNING id", (company, json.dumps(result)))
        row = cur.fetchone()
        return row[0] if row else None

def list_searches(limit: int = 20):
    conn = get_conn()
    if conn is None:
        return []
    with conn.cursor() as cur:
        cur.execute("SELECT id, company, created_at, result FROM searches ORDER BY created_at DESC LIMIT %s", (limit,))
        rows = cur.fetchall()
    out = []
    for r in rows:
        out.append({"id": r[0], "company": r[1], "created_at": str(r[2]), "result": r[3]})
    return out