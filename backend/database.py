"""
Database setup module for Text-to-SQL application.
Creates SQLite database with customers and orders tables.
"""
import sqlite3
import os
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "text_to_sql.db"


def get_db_path() -> str:
    """Get the database file path."""
    return str(DATABASE_PATH)


def init_database():
    """Initialize the SQLite database with sample data."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create customers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT NOT NULL
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')
    
    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] == 0:
        # Insert sample customers
        customers = [
            (1, 'Rahul', 'Bangalore'),
            (2, 'Ankit', 'Mumbai'),
            (3, 'Priya', 'Bangalore'),
        ]
        cursor.executemany("INSERT INTO customers (id, name, city) VALUES (?, ?, ?)", customers)
        
        # Insert sample orders
        orders = [
            (1, 1, 5000.0, '2024-01-15'),  # Rahul's first order
            (2, 1, 3000.0, '2024-02-20'),  # Rahul's second order
            (3, 2, 7000.0, '2024-01-25'),  # Ankit's order
        ]
        cursor.executemany("INSERT INTO orders (id, customer_id, amount, date) VALUES (?, ?, ?, ?)", orders)
        
        conn.commit()
    
    conn.close()
    return DATABASE_PATH


def get_schema_info() -> str:
    """Get formatted schema information for display."""
    schema = """
📊 **Database Schema**

**customers** table:
- `id` (INTEGER) - Primary Key
- `name` (TEXT) - Customer name
- `city` (TEXT) - Customer city

**orders** table:
- `id` (INTEGER) - Primary Key
- `customer_id` (INTEGER) - Foreign Key → customers.id
- `amount` (REAL) - Order amount
- `date` (TEXT) - Order date

**Sample Data:**
- Rahul (Bangalore) → Orders: ₹5000, ₹3000
- Ankit (Mumbai) → Orders: ₹7000
- Priya (Bangalore) → No orders yet
"""
    return schema


def execute_query(sql: str) -> tuple:
    """
    Execute a SQL query and return results.
    
    Returns:
        tuple: (columns, rows, error_message)
    """
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute(sql)
        
        columns = [description[0] for description in cursor.description] if cursor.description else []
        rows = cursor.fetchall()
        
        return columns, rows, None
    except Exception as e:
        return None, None, str(e)
    finally:
        if conn:
            conn.close()


def get_table_names() -> list:
    """Get list of table names in the database."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tables


if __name__ == "__main__":
    init_database()
    print(f"Database initialized at: {DATABASE_PATH}")
