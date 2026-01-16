"""
Database Setup and Schema Definition
WHY: Centralized schema management ensures consistency and makes future migrations easier
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'esd_data.db')


def get_connection():
    """
    Get database connection with row factory for dict-like access
    WHY: Row factory allows accessing columns by name, improving code readability
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """
    Initialize database schema with proper constraints and indexing
    WHY: Creating schema programmatically ensures reproducibility and version control
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Table 1: Ionizer Master Data (static attributes)
    # WHY separate table: Normalizes data, prevents duplication of static attributes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ionizers (
            ionizer_id TEXT PRIMARY KEY,
            location TEXT,
            model TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')
    
    # Table 2: Ionizer Measurements (time-series data)
    # WHY separate table: Allows unlimited historical records per ionizer
    # WHY composite unique constraint: Prevents duplicate entries for same ionizer/month
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ionizer_measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ionizer_id TEXT NOT NULL,
            measurement_date TEXT NOT NULL,
            frequency TEXT NOT NULL CHECK(frequency IN ('Monthly', 'Quarterly', 'Annually')),
            decay_positive REAL NOT NULL,
            decay_negative REAL NOT NULL,
            balance_positive REAL NOT NULL,
            balance_negative REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (ionizer_id) REFERENCES ionizers(ionizer_id) ON DELETE CASCADE,
            UNIQUE(ionizer_id, measurement_date, frequency)
        )
    ''')
    
    # Index for fast querying by ionizer and date range
    # WHY: Reports will frequently query by ionizer_id and date range
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_measurements_ionizer_date 
        ON ionizer_measurements(ionizer_id, measurement_date DESC)
    ''')
    
    # Index for frequency-based queries
    # WHY: Users will filter reports by frequency (Monthly/Quarterly/Annually)
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_measurements_frequency 
        ON ionizer_measurements(frequency, measurement_date DESC)
    ''')
    
    # Table 3: Specification Limits (configurable thresholds)
    # WHY: Separating specs allows easy updates without code changes
    # WHY: Supports different specs per frequency (e.g., monthly vs quarterly limits)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS specification_limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            parameter TEXT NOT NULL,
            frequency TEXT NOT NULL,
            min_limit REAL,
            max_limit REAL,
            unit TEXT,
            updated_at TEXT NOT NULL,
            UNIQUE(item_type, parameter, frequency)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized successfully at {DB_PATH}")


def seed_specification_limits():
    """
    Insert default specification limits for ionizer parameters
    WHY: Based on ANSI/ESD S20.20 and industry standards
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    specs = [
        # Decay time specs (seconds) - must neutralize within this time
        ('Ionizer', 'decay_positive', 'Monthly', 0.0, 10.0, 'seconds'),
        ('Ionizer', 'decay_negative', 'Monthly', 0.0, 10.0, 'seconds'),
        ('Ionizer', 'decay_positive', 'Quarterly', 0.0, 10.0, 'seconds'),
        ('Ionizer', 'decay_negative', 'Quarterly', 0.0, 10.0, 'seconds'),
        ('Ionizer', 'decay_positive', 'Annually', 0.0, 10.0, 'seconds'),
        ('Ionizer', 'decay_negative', 'Annually', 0.0, 10.0, 'seconds'),
        
        # Balance specs (volts) - residual voltage after neutralization
        ('Ionizer', 'balance_positive', 'Monthly', -50.0, 50.0, 'volts'),
        ('Ionizer', 'balance_negative', 'Monthly', -50.0, 50.0, 'volts'),
        ('Ionizer', 'balance_positive', 'Quarterly', -50.0, 50.0, 'volts'),
        ('Ionizer', 'balance_negative', 'Quarterly', -50.0, 50.0, 'volts'),
        ('Ionizer', 'balance_positive', 'Annually', -50.0, 50.0, 'volts'),
        ('Ionizer', 'balance_negative', 'Annually', -50.0, 50.0, 'volts'),
    ]
    
    for item_type, param, freq, min_val, max_val, unit in specs:
        cursor.execute('''
            INSERT OR REPLACE INTO specification_limits 
            (item_type, parameter, frequency, min_limit, max_limit, unit, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (item_type, param, freq, min_val, max_val, unit, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    print("Specification limits seeded successfully")


if __name__ == '__main__':
    # Run this file directly to initialize the database
    init_database()
    seed_specification_limits()