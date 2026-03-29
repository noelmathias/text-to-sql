#!/usr/bin/env python3
"""
Backend Testing for Text-to-SQL Application
Tests database module and validators module functionality.
"""
import sys
import os
import sqlite3
from pathlib import Path

# Add backend directory to path
sys.path.append('/app/backend')

from database import init_database, get_db_path, get_schema_info, execute_query, get_table_names
from validators import clean_sql, validate_sql_safety, validate_sql_syntax, get_query_type, format_sql

class TextToSQLTester:
    def __init__(self):
        self.tests_run = 0
        self.tests_passed = 0
        self.db_path = None

    def run_test(self, name, test_func):
        """Run a single test"""
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            success = test_func()
            if success:
                self.tests_passed += 1
                print(f"✅ Passed")
            else:
                print(f"❌ Failed")
            return success
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False

    def test_database_initialization(self):
        """Test database initialization"""
        try:
            # Initialize database
            self.db_path = init_database()
            
            # Check if database file exists
            if not Path(self.db_path).exists():
                print("Database file not created")
                return False
            
            # Check if tables exist
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check customers table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='customers'")
            if not cursor.fetchone():
                print("Customers table not found")
                conn.close()
                return False
            
            # Check orders table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='orders'")
            if not cursor.fetchone():
                print("Orders table not found")
                conn.close()
                return False
            
            # Check sample data
            cursor.execute("SELECT COUNT(*) FROM customers")
            customer_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM orders")
            order_count = cursor.fetchone()[0]
            
            conn.close()
            
            if customer_count < 3:
                print(f"Expected at least 3 customers, found {customer_count}")
                return False
            
            if order_count < 3:
                print(f"Expected at least 3 orders, found {order_count}")
                return False
            
            print(f"Database initialized with {customer_count} customers and {order_count} orders")
            return True
            
        except Exception as e:
            print(f"Database initialization failed: {str(e)}")
            return False

    def test_get_db_path(self):
        """Test get_db_path function"""
        try:
            path = get_db_path()
            if not path or not isinstance(path, str):
                print("get_db_path returned invalid path")
                return False
            
            if not path.endswith('text_to_sql.db'):
                print(f"Expected path to end with 'text_to_sql.db', got: {path}")
                return False
            
            print(f"Database path: {path}")
            return True
        except Exception as e:
            print(f"get_db_path failed: {str(e)}")
            return False

    def test_get_schema_info(self):
        """Test get_schema_info function"""
        try:
            schema = get_schema_info()
            
            if not schema or not isinstance(schema, str):
                print("get_schema_info returned invalid schema")
                return False
            
            # Check if schema contains expected table information
            required_elements = ['customers', 'orders', 'id', 'name', 'city', 'customer_id', 'amount', 'date']
            for element in required_elements:
                if element not in schema:
                    print(f"Schema missing expected element: {element}")
                    return False
            
            print("Schema information contains all expected elements")
            return True
        except Exception as e:
            print(f"get_schema_info failed: {str(e)}")
            return False

    def test_execute_query(self):
        """Test execute_query function"""
        try:
            # Test valid SELECT query
            columns, rows, error = execute_query("SELECT * FROM customers")
            
            if error:
                print(f"Valid query failed: {error}")
                return False
            
            if not columns or not isinstance(columns, list):
                print("execute_query returned invalid columns")
                return False
            
            if not isinstance(rows, list):
                print("execute_query returned invalid rows")
                return False
            
            expected_columns = ['id', 'name', 'city']
            if columns != expected_columns:
                print(f"Expected columns {expected_columns}, got {columns}")
                return False
            
            if len(rows) < 3:
                print(f"Expected at least 3 rows, got {len(rows)}")
                return False
            
            print(f"Query executed successfully: {len(rows)} rows returned")
            
            # Test invalid query
            columns, rows, error = execute_query("SELECT * FROM nonexistent_table")
            if not error:
                print("Invalid query should have returned an error")
                return False
            
            print("Invalid query correctly returned error")
            return True
            
        except Exception as e:
            print(f"execute_query test failed: {str(e)}")
            return False

    def test_get_table_names(self):
        """Test get_table_names function"""
        try:
            tables = get_table_names()
            
            if not isinstance(tables, list):
                print("get_table_names returned invalid type")
                return False
            
            expected_tables = ['customers', 'orders']
            for table in expected_tables:
                if table not in tables:
                    print(f"Expected table '{table}' not found in {tables}")
                    return False
            
            print(f"Found expected tables: {tables}")
            return True
        except Exception as e:
            print(f"get_table_names failed: {str(e)}")
            return False

    def test_clean_sql(self):
        """Test clean_sql function"""
        try:
            # Test markdown removal
            sql_with_markdown = "```sql\nSELECT * FROM customers\n```"
            cleaned = clean_sql(sql_with_markdown)
            expected = "SELECT * FROM customers"
            
            if cleaned != expected:
                print(f"Expected '{expected}', got '{cleaned}'")
                return False
            
            # Test whitespace normalization
            sql_with_spaces = "SELECT   *    FROM   customers"
            cleaned = clean_sql(sql_with_spaces)
            expected = "SELECT * FROM customers"
            
            if cleaned != expected:
                print(f"Expected '{expected}', got '{cleaned}'")
                return False
            
            print("SQL cleaning works correctly")
            return True
        except Exception as e:
            print(f"clean_sql test failed: {str(e)}")
            return False

    def test_validate_sql_safety(self):
        """Test validate_sql_safety function"""
        try:
            # Test safe query
            is_safe, message = validate_sql_safety("SELECT * FROM customers")
            if not is_safe:
                print(f"Safe query marked as unsafe: {message}")
                return False
            
            # Test unsafe queries
            unsafe_queries = [
                "DROP TABLE customers",
                "DELETE FROM customers",
                "UPDATE customers SET name = 'test'",
                "INSERT INTO customers VALUES (1, 'test', 'test')"
            ]
            
            for query in unsafe_queries:
                is_safe, message = validate_sql_safety(query)
                if is_safe:
                    print(f"Unsafe query marked as safe: {query}")
                    return False
            
            # Test multiple statements
            is_safe, message = validate_sql_safety("SELECT * FROM customers; DROP TABLE customers;")
            if is_safe:
                print("Multiple statements should be blocked")
                return False
            
            # Test comments
            is_safe, message = validate_sql_safety("SELECT * FROM customers -- comment")
            if is_safe:
                print("Comments should be blocked")
                return False
            
            print("SQL safety validation works correctly")
            return True
        except Exception as e:
            print(f"validate_sql_safety test failed: {str(e)}")
            return False

    def test_validate_sql_syntax(self):
        """Test validate_sql_syntax function"""
        try:
            # Test valid syntax
            is_valid, issues = validate_sql_syntax("SELECT * FROM customers")
            if not is_valid:
                print(f"Valid syntax marked as invalid: {issues}")
                return False
            
            # Test invalid syntax
            is_valid, issues = validate_sql_syntax("SELECT * customers")  # Missing FROM
            if is_valid:
                print("Invalid syntax marked as valid")
                return False
            
            # Test unbalanced parentheses
            is_valid, issues = validate_sql_syntax("SELECT * FROM customers WHERE (name = 'test'")
            if is_valid:
                print("Unbalanced parentheses should be detected")
                return False
            
            print("SQL syntax validation works correctly")
            return True
        except Exception as e:
            print(f"validate_sql_syntax test failed: {str(e)}")
            return False

    def test_get_query_type(self):
        """Test get_query_type function"""
        try:
            test_cases = [
                ("SELECT * FROM customers", "SELECT"),
                ("SELECT * FROM customers JOIN orders ON customers.id = orders.customer_id", "SELECT with JOIN"),
                ("SELECT city, COUNT(*) FROM customers GROUP BY city", "SELECT with GROUP BY"),
                ("SELECT COUNT(*) FROM customers", "SELECT with Aggregation"),
                ("INSERT INTO customers VALUES (1, 'test', 'test')", "INSERT"),
                ("UPDATE customers SET name = 'test'", "UPDATE"),
                ("DELETE FROM customers", "DELETE")
            ]
            
            for sql, expected_type in test_cases:
                actual_type = get_query_type(sql)
                if actual_type != expected_type:
                    print(f"Expected '{expected_type}' for '{sql}', got '{actual_type}'")
                    return False
            
            print("Query type detection works correctly")
            return True
        except Exception as e:
            print(f"get_query_type test failed: {str(e)}")
            return False

    def test_format_sql(self):
        """Test format_sql function"""
        try:
            sql = "SELECT * FROM customers WHERE city = 'Bangalore' ORDER BY name"
            formatted = format_sql(sql)
            
            # Check if formatting adds newlines appropriately
            if 'SELECT' not in formatted or 'FROM' not in formatted:
                print("Formatted SQL missing keywords")
                return False
            
            print("SQL formatting works correctly")
            return True
        except Exception as e:
            print(f"format_sql test failed: {str(e)}")
            return False

def main():
    """Main test runner"""
    print("🚀 Starting Text-to-SQL Backend Tests")
    print("=" * 50)
    
    tester = TextToSQLTester()
    
    # Database module tests
    print("\n📊 Testing Database Module")
    print("-" * 30)
    tester.run_test("Database Initialization", tester.test_database_initialization)
    tester.run_test("Get Database Path", tester.test_get_db_path)
    tester.run_test("Get Schema Info", tester.test_get_schema_info)
    tester.run_test("Execute Query", tester.test_execute_query)
    tester.run_test("Get Table Names", tester.test_get_table_names)
    
    # Validators module tests
    print("\n🔒 Testing Validators Module")
    print("-" * 30)
    tester.run_test("Clean SQL", tester.test_clean_sql)
    tester.run_test("Validate SQL Safety", tester.test_validate_sql_safety)
    tester.run_test("Validate SQL Syntax", tester.test_validate_sql_syntax)
    tester.run_test("Get Query Type", tester.test_get_query_type)
    tester.run_test("Format SQL", tester.test_format_sql)
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())