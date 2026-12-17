
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "digital_twin.db")


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Company registration table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            company_id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Machine registration table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS machines (
            machine_id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER NOT NULL,
            machine_name TEXT NOT NULL,
            machine_type TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (company_id) REFERENCES companies(company_id)
        )
    """)

    # Machine prediction history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id INTEGER NOT NULL,
            machine_status TEXT NOT NULL,
            failure_probability REAL,
            prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            input_data TEXT,
            FOREIGN KEY (machine_id) REFERENCES machines(machine_id)
        )
    """)

    # Database migration:
    # Add input_data column to existing databases if missing
    cursor.execute("PRAGMA table_info(predictions)")
    columns = [column[1] for column in cursor.fetchall()]

    if "input_data" not in columns:
        cursor.execute("""
            ALTER TABLE predictions
            ADD COLUMN input_data TEXT
        """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database and tables created successfully!")
