import os
from dotenv import load_dotenv
import psycopg

load_dotenv()

HOST = os.getenv("PG_HOST", "127.0.0.1")
PORT = os.getenv("PG_PORT", "5432")
DB   = os.getenv("PG_DB", "supply_chain_db")
USER = os.getenv("PG_USER", "postgres")
PWD  = os.getenv("PG_PASSWORD")
SCHEMA = os.getenv("PG_SCHEMA", "sc")

def main():
    if not PWD:
        raise ValueError("PG_PASSWORD is missing in .env")

    conn_str = f"host={HOST} port={PORT} dbname={DB} user={USER} password={PWD}"
    with psycopg.connect(conn_str) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print("✅ Connected!")
            print(cur.fetchone()[0])

            cur.execute("SHOW search_path;")
            print("search_path (before):", cur.fetchone()[0])

            cur.execute(f"SET search_path TO {SCHEMA};")
            cur.execute("SELECT current_schema();")
            print("current_schema:", cur.fetchone()[0])

if __name__ == "__main__":
    main()