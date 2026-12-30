
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"

def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Database not found. Run ETL pipeline first."
        )

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("PRAGMA foreign_keys = ON")

        # Create database tables and indexes
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema)

        print("Database schema created successfully.")

        # Read analytical queries
        sql_text = QUERIES_PATH.read_text(encoding="utf-8")

        # Split queries using semicolon
        statements = [
            statement.strip()
            for statement in sql_text.split(";")
            if statement.strip()
            and not all(
                line.strip().startswith("--")
                for line in statement.splitlines()
                if line.strip()
            )
        ]

        for index, statement in enumerate(statements, start=1):

            if not statement.upper().startswith("SELECT"):
                continue

            cursor = conn.execute(statement)
            rows = cursor.fetchall()

            print(f"\nQUERY {index}")
            print("Rows returned:", len(rows))

            for row in rows[:10]:
                print(row)

    print("\nSQL execution completed.")

if __name__ == "__main__":
    main()
