"""
SQL validation and safety checking module.
"""
import re
from typing import Tuple, List


# Dangerous SQL keywords that should be blocked
BLOCKED_KEYWORDS = [
    'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'TRUNCATE',
    'CREATE', 'GRANT', 'REVOKE', 'EXEC', 'EXECUTE', 'ATTACH',
    'DETACH', 'PRAGMA', 'VACUUM', 'REINDEX'
]

# Allowed SQL keywords for SELECT queries
ALLOWED_KEYWORDS = [
    'SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT', 'RIGHT', 'INNER', 'OUTER',
    'ON', 'AND', 'OR', 'NOT', 'IN', 'LIKE', 'BETWEEN', 'IS', 'NULL',
    'GROUP', 'BY', 'HAVING', 'ORDER', 'ASC', 'DESC', 'LIMIT', 'OFFSET',
    'AS', 'DISTINCT', 'COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'CASE',
    'WHEN', 'THEN', 'ELSE', 'END', 'UNION', 'ALL', 'EXCEPT', 'INTERSECT',
    'CAST', 'COALESCE', 'NULLIF', 'IFNULL', 'IIF', 'TOTAL', 'CROSS'
]


def clean_sql(sql: str) -> str:
    """
    Clean SQL query by removing markdown formatting and extra whitespace.
    
    Args:
        sql: Raw SQL string
        
    Returns:
        Cleaned SQL string
    """
    # Remove markdown code blocks
    sql = re.sub(r'```sql\s*', '', sql)
    sql = re.sub(r'```\s*', '', sql)
    
    # Remove backticks around identifiers
    sql = re.sub(r'`', '', sql)
    
    # Remove leading/trailing whitespace
    sql = sql.strip()
    
    # Normalize multiple spaces to single space
    sql = re.sub(r'\s+', ' ', sql)
    
    # Remove any "SQL Query:" prefix
    sql = re.sub(r'^SQL Query:\s*', '', sql, flags=re.IGNORECASE)
    
    return sql


def validate_sql_safety(sql: str) -> Tuple[bool, str]:
    """
    Validate SQL query for safety (only allow SELECT queries).
    
    Args:
        sql: SQL query to validate
        
    Returns:
        Tuple of (is_safe, message)
    """
    sql_upper = sql.upper().strip()
    
    # Check if it starts with SELECT
    if not sql_upper.startswith('SELECT'):
        return False, "Only SELECT queries are allowed"
    
    # Check for blocked keywords
    for keyword in BLOCKED_KEYWORDS:
        # Use word boundary to avoid false positives (e.g., "SELECTED")
        pattern = r'\b' + keyword + r'\b'
        if re.search(pattern, sql_upper):
            return False, f"Blocked keyword detected: {keyword}"
    
    # Check for multiple statements (SQL injection prevention)
    if ';' in sql and sql.strip().count(';') > 1:
        return False, "Multiple SQL statements are not allowed"
    
    # Check for comments that might hide malicious code
    if '--' in sql or '/*' in sql:
        return False, "SQL comments are not allowed"
    
    return True, "Query is safe to execute"


def validate_sql_syntax(sql: str) -> Tuple[bool, List[str]]:
    """
    Basic SQL syntax validation.
    
    Args:
        sql: SQL query to validate
        
    Returns:
        Tuple of (is_valid, list of issues)
    """
    issues = []
    sql_upper = sql.upper().strip()
    
    # Check for SELECT
    if 'SELECT' not in sql_upper:
        issues.append("Missing SELECT keyword")
    
    # Check for FROM
    if 'FROM' not in sql_upper:
        issues.append("Missing FROM keyword")
    
    # Check for balanced parentheses
    if sql.count('(') != sql.count(')'):
        issues.append("Unbalanced parentheses")
    
    # Check for balanced quotes
    single_quotes = sql.count("'")
    if single_quotes % 2 != 0:
        issues.append("Unbalanced single quotes")
    
    double_quotes = sql.count('"')
    if double_quotes % 2 != 0:
        issues.append("Unbalanced double quotes")
    
    return len(issues) == 0, issues


def get_query_type(sql: str) -> str:
    """
    Determine the type of SQL query.
    
    Args:
        sql: SQL query
        
    Returns:
        Query type string
    """
    sql_upper = sql.upper().strip()
    
    if sql_upper.startswith('SELECT'):
        if 'JOIN' in sql_upper:
            return "SELECT with JOIN"
        elif 'GROUP BY' in sql_upper:
            return "SELECT with GROUP BY"
        elif any(agg in sql_upper for agg in ['COUNT(', 'SUM(', 'AVG(', 'MIN(', 'MAX(']):
            return "SELECT with Aggregation"
        else:
            return "SELECT"
    elif sql_upper.startswith('INSERT'):
        return "INSERT"
    elif sql_upper.startswith('UPDATE'):
        return "UPDATE"
    elif sql_upper.startswith('DELETE'):
        return "DELETE"
    else:
        return "Unknown"


def format_sql(sql: str) -> str:
    """
    Format SQL query for better readability.
    
    Args:
        sql: SQL query
        
    Returns:
        Formatted SQL string
    """
    # Keywords to put on new lines
    keywords = ['SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT JOIN', 'RIGHT JOIN',
                'INNER JOIN', 'OUTER JOIN', 'GROUP BY', 'HAVING', 'ORDER BY',
                'LIMIT', 'OFFSET', 'UNION', 'EXCEPT', 'INTERSECT']
    
    formatted = sql
    
    for keyword in keywords:
        # Add newline before keyword (case insensitive)
        pattern = r'\s+' + keyword + r'\s+'
        replacement = '\n' + keyword + ' '
        formatted = re.sub(pattern, replacement, formatted, flags=re.IGNORECASE)
    
    return formatted.strip()
