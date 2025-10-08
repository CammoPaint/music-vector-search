import sqlite3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Default Chinook database path from environment
DEFAULT_DB_PATH = os.getenv("DB_PATH", r"C:\Users\cameron.moses\AppData\Roaming\DBeaverData\workspace6\.metadata\sample-database-sqlite-1\Chinook.db")

def create_connection(db_file=None):
    """Create a database connection to the SQLite database specified by db_file.
    If no db_file is provided, uses the default Chinook database path."""
    if db_file is None:
        db_file = DEFAULT_DB_PATH
    
    conn = None
    try:
        conn = sqlite3.connect(db_file)
        print(f"SUCCESS: Connected to database: {db_file}")
        return conn
    except sqlite3.Error as e:
        print(f"ERROR: Error connecting to database: {e}")
        return None

def close_connection(conn):
    """Close the database connection."""
    if conn:
        conn.close()
        print("INFO: Database connection closed")