"""
LangChain SQL Query Chain with Groq LLM integration.
"""
import os
import re
from typing import Optional, Tuple
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_classic.chains import create_sql_query_chain
from langchain_core.prompts import PromptTemplate

# Load environment variables
load_dotenv()

# Custom prompt template for SQL generation
SQL_PROMPT_TEMPLATE = """You are a SQL expert. Given a natural language question, generate a valid SQLite query.

Database Schema:
{table_info}

Rules:
1. Output ONLY the SQL query, nothing else
2. Do not include any explanations or markdown formatting
3. Do not include ```sql or ``` markers
4. Use proper SQL syntax for SQLite
5. Support SELECT, JOIN, GROUP BY, ORDER BY, and aggregations
6. Never generate DROP, DELETE, UPDATE, INSERT, or ALTER statements

Question: {input}

SQL Query:"""


class SQLChain:
    """LangChain SQL Query Chain wrapper."""
    
    def __init__(self, db_path: str):
        """Initialize the SQL chain with database and LLM."""
        self.db_path = db_path
        self.db_uri = f"sqlite:///{db_path}"
        self.db = SQLDatabase.from_uri(self.db_uri)
        self.llm = None
        self.chain = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the Groq LLM."""
        api_key = os.environ.get("GROQ_API_KEY")
        
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set")
        
        self.llm = ChatGroq(
            model="llama3-8b-8192",
            api_key=api_key,
            temperature=0,
            max_retries=2,
        )
        
        # Create custom prompt
        prompt = PromptTemplate.from_template(SQL_PROMPT_TEMPLATE)
        
        # Create the SQL query chain
        self.chain = create_sql_query_chain(
            llm=self.llm,
            db=self.db,
            prompt=prompt,
            k=10  # Return top 10 rows
        )
    
    def generate_sql(self, question: str) -> str:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: Natural language question
            
        Returns:
            Generated SQL query
        """
        if not self.chain:
            raise RuntimeError("SQL chain not initialized")
        
        response = self.chain.invoke({"question": question})
        return self._clean_sql(response)
    
    def _clean_sql(self, sql: str) -> str:
        """Clean and format the generated SQL."""
        # Remove markdown code blocks
        sql = re.sub(r'```sql\s*', '', sql)
        sql = re.sub(r'```\s*', '', sql)
        
        # Remove leading/trailing whitespace
        sql = sql.strip()
        
        # Remove any "SQL Query:" prefix
        sql = re.sub(r'^SQL Query:\s*', '', sql, flags=re.IGNORECASE)
        
        # Remove any "Answer:" or explanation prefixes
        sql = re.sub(r'^Answer:\s*', '', sql, flags=re.IGNORECASE)
        
        return sql
    
    def evaluate_sql(self, question: str, sql: str) -> Tuple[bool, str]:
        """
        Evaluate SQL query correctness using LLM.
        
        Args:
            question: Original natural language question
            sql: Generated SQL query
            
        Returns:
            Tuple of (is_valid, reason)
        """
        evaluation_prompt = f"""Given the user question and database schema, verify if the SQL query is correct and valid.

Database Schema:
{self.db.get_table_info()}

User Question: {question}

Generated SQL Query: {sql}

Evaluate if:
1. The SQL query correctly answers the user's question
2. The SQL syntax is valid
3. The table and column names are correct
4. The query logic is sound

Respond with ONLY one of these formats:
- "YES: [brief reason why it's correct]"
- "NO: [brief reason why it's incorrect]"
"""
        
        try:
            response = self.llm.invoke(evaluation_prompt)
            result = response.content.strip()
            
            if result.upper().startswith("YES"):
                reason = result[4:].strip(": ").strip()
                return True, reason if reason else "Query appears correct"
            else:
                reason = result[3:].strip(": ").strip() if result.upper().startswith("NO") else result
                return False, reason if reason else "Query may have issues"
        except Exception as e:
            return True, f"Evaluation skipped: {str(e)}"
    
    def get_table_info(self) -> str:
        """Get database table information."""
        return self.db.get_table_info()
    
    def get_usable_tables(self) -> list:
        """Get list of usable table names."""
        return self.db.get_usable_table_names()


def create_sql_chain(db_path: str) -> Optional[SQLChain]:
    """
    Factory function to create SQL chain.
    
    Args:
        db_path: Path to SQLite database
        
    Returns:
        SQLChain instance or None if initialization fails
    """
    try:
        return SQLChain(db_path)
    except Exception as e:
        print(f"Error creating SQL chain: {e}")
        return None
