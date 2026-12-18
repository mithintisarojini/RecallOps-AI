import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "recallops.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()

    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            service TEXT NOT NULL,
            environment TEXT NOT NULL,
            error_logs TEXT NOT NULL,
            description TEXT,
            severity TEXT DEFAULT 'Unknown',
            status TEXT DEFAULT 'Open',
            root_cause TEXT,
            analysis TEXT,
            memory_analysis TEXT,
            baseline_analysis TEXT,
            retrieved_memories TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            resolved_at TEXT
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT NOT NULL,
            actual_root_cause TEXT NOT NULL,
            successful_fix TEXT,
            failed_attempts TEXT,
            verified INTEGER DEFAULT 0,
            retained INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        CREATE TABLE IF NOT EXISTS memory_operations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT,
            operation TEXT NOT NULL,
            status TEXT NOT NULL,
            details TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)

        conn.commit()
        print("RecallOps database initialized successfully.")

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
