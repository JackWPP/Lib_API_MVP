import sqlite3
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_PATH = os.getenv("DB_PATH", "scoutmind.db")

def init_database():
    """Initialize the SQLite database with the intel_logs table"""

    # Remove existing database if it exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed existing database: {DB_PATH}")

    # Create new database connection
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create intel_logs table
    cursor.execute("""
    CREATE TABLE intel_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        competitor TEXT,
        product TEXT,
        event_type TEXT,
        sentiment TEXT,
        description TEXT,
        source TEXT
    )
    """)

    # Create index for better query performance
    cursor.execute("CREATE INDEX idx_competitor ON intel_logs(competitor)")
    cursor.execute("CREATE INDEX idx_event_type ON intel_logs(event_type)")
    cursor.execute("CREATE INDEX idx_sentiment ON intel_logs(sentiment)")
    cursor.execute("CREATE INDEX idx_date ON intel_logs(date)")

    conn.commit()
    conn.close()

    print(f"Database initialized successfully: {DB_PATH}")

def get_connection():
    """Get database connection"""
    if not os.path.exists(DB_PATH):
        init_database()

    return sqlite3.connect(DB_PATH)

if __name__ == "__main__":
    init_database()