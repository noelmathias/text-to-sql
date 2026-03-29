"""
AI-Powered Text-to-SQL Application
A modern chat-based interface for querying databases using natural language.
Built with Streamlit, LangChain, and Groq LLM.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
from pathlib import Path

# Import local modules
from database import init_database, get_db_path, get_schema_info, execute_query
from llm_chain import create_sql_chain
from validators import clean_sql, validate_sql_safety, validate_sql_syntax, get_query_type, format_sql

# Page configuration
st.set_page_config(
    page_title="Text-to-SQL Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme and chat styling
st.markdown("""
<style>
    /* Dark theme base */
    .stApp {
        background-color: #0e1117;
    }
    
    /* Chat container styling */
    .chat-message {
        padding: 1rem;
        border-radius: 0.75rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    
    .user-message {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d5a87 100%);
        border-left: 4px solid #4da6ff;
        margin-left: 2rem;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #1a1a2e 0%, #252540 100%);
        border-left: 4px solid #7c3aed;
        margin-right: 2rem;
    }
    
    .message-header {
        font-size: 0.75rem;
        color: #a0aec0;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .message-content {
        color: #e2e8f0;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    
    /* SQL code block */
    .sql-block {
        background-color: #1e1e2e;
        border: 1px solid #313244;
        border-radius: 0.5rem;
        padding: 1rem;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        font-size: 0.85rem;
        overflow-x: auto;
        margin: 0.5rem 0;
    }
    
    /* Evaluation badge */
    .eval-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    
    .eval-success {
        background-color: #065f46;
        color: #6ee7b7;
    }
    
    .eval-warning {
        background-color: #78350f;
        color: #fbbf24;
    }
    
    /* Sidebar styling */
    .sidebar .stMarkdown h3 {
        color: #a78bfa;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%);
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(124, 58, 237, 0.4);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background-color: #1a1a2e;
        padding: 0.5rem;
        border-radius: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        color: #a0aec0;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #7c3aed !important;
        color: white !important;
    }
    
    /* DataFrame styling */
    .stDataFrame {
        border-radius: 0.5rem;
        overflow: hidden;
    }
    
    /* Input styling */
    .stTextInput > div > div > input {
        background-color: #1a1a2e;
        border: 1px solid #313244;
        color: #e2e8f0;
        border-radius: 0.5rem;
    }
    
    /* Example query button */
    .example-btn {
        background-color: #252540;
        border: 1px solid #313244;
        color: #a0aec0;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        cursor: pointer;
        width: 100%;
        text-align: left;
        margin-bottom: 0.5rem;
        transition: all 0.2s ease;
    }
    
    .example-btn:hover {
        background-color: #313244;
        color: #e2e8f0;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #252540 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1.5rem;
        border: 1px solid #313244;
    }
    
    .main-header h1 {
        background: linear-gradient(135deg, #7c3aed 0%, #4da6ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2rem;
        margin: 0;
    }
    
    /* Spinner styling */
    .thinking-indicator {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        color: #a78bfa;
        font-style: italic;
    }
    
    /* Schema display */
    .schema-box {
        background-color: #1a1a2e;
        border: 1px solid #313244;
        border-radius: 0.5rem;
        padding: 1rem;
        font-size: 0.85rem;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #252540 100%);
        border: 1px solid #313244;
        border-radius: 0.75rem;
        padding: 1rem;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #7c3aed;
    }
    
    .metric-label {
        font-size: 0.75rem;
        color: #a0aec0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    if 'sql_chain' not in st.session_state:
        st.session_state.sql_chain = None
    if 'db_initialized' not in st.session_state:
        st.session_state.db_initialized = False


def render_sidebar():
    """Render the sidebar with schema and example queries."""
    with st.sidebar:
        st.markdown("### 🗄️ Database Schema")
        st.markdown(get_schema_info())
        
        st.markdown("---")
        st.markdown("### 💡 Example Queries")
        
        example_queries = [
            "Show all customers",
            "List all orders with customer names",
            "Total spending per customer",
            "Who spent the most?",
            "Show customers from Bangalore",
            "Average order amount",
            "Orders above ₹5000",
            "Count orders per city"
        ]
        
        for query in example_queries:
            if st.button(f"📝 {query}", key=f"example_{query}", use_container_width=True):
                st.session_state.pending_query = query
                st.rerun()
        
        st.markdown("---")
        st.markdown("### 📋 SQL Templates")
        
        templates = {
            "Basic Select": "SELECT * FROM table_name",
            "With Condition": "SELECT * FROM table WHERE column = value",
            "With Join": "SELECT * FROM t1 JOIN t2 ON t1.id = t2.id",
            "Aggregation": "SELECT column, COUNT(*) FROM table GROUP BY column",
            "Ordering": "SELECT * FROM table ORDER BY column DESC"
        }
        
        selected_template = st.selectbox("Choose template:", list(templates.keys()))
        if st.button("📋 Copy Template", use_container_width=True):
            st.code(templates[selected_template], language="sql")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.query_history = []
                st.rerun()
        with col2:
            if st.button("🔄 Reset DB", use_container_width=True):
                db_path = Path(get_db_path())
                if db_path.exists():
                    os.remove(db_path)
                init_database()
                st.success("Database reset!")
                st.rerun()


def render_header():
    """Render the main header."""
    st.markdown("""
    <div class="main-header">
        <h1>🔍 Text-to-SQL Assistant</h1>
        <p style="color: #a0aec0; margin-top: 0.5rem;">
            Ask questions in natural language and get SQL queries with results
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_query_result(entry: dict, index: int):
    """Render a single query result entry."""
    # User message
    st.markdown(f"""
    <div class="chat-message user-message">
        <div class="message-header">
            <span>👤 You</span>
            <span>•</span>
            <span>{entry.get('timestamp', '')}</span>
        </div>
        <div class="message-content">{entry['question']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Assistant response
    with st.container():
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <div class="message-header">
                <span>🤖 SQL Assistant</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Create tabs for organized output
        tab1, tab2, tab3 = st.tabs(["📝 SQL Query", "📊 Results & Chart", "✅ Evaluation"])
        
        with tab1:
            st.code(entry.get('sql', 'No SQL generated'), language="sql")
            query_type = get_query_type(entry.get('sql', ''))
            st.caption(f"Query Type: {query_type}")
        
        with tab2:
            if entry.get('results') is not None and len(entry.get('results', [])) > 0:
                df = pd.DataFrame(entry['results'], columns=entry.get('columns', []))
                
                # Display dataframe
                st.dataframe(df, use_container_width=True)
                
                # Export to CSV
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"query_result_{index}.csv",
                    mime="text/csv",
                    key=f"download_{index}"
                )
                
                # Try to create a chart if data is suitable
                if len(df.columns) >= 2:
                    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
                    non_numeric_cols = df.select_dtypes(exclude=['int64', 'float64']).columns.tolist()
                    
                    if numeric_cols and non_numeric_cols:
                        try:
                            fig = px.bar(
                                df,
                                x=non_numeric_cols[0],
                                y=numeric_cols[0],
                                title=f"{numeric_cols[0]} by {non_numeric_cols[0]}",
                                color_discrete_sequence=['#7c3aed']
                            )
                            fig.update_layout(
                                plot_bgcolor='rgba(0,0,0,0)',
                                paper_bgcolor='rgba(0,0,0,0)',
                                font_color='#e2e8f0',
                                title_font_color='#a78bfa'
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        except Exception:
                            pass
            elif entry.get('error'):
                st.error(f"❌ Error: {entry['error']}")
            else:
                st.info("No results returned")
        
        with tab3:
            is_valid = entry.get('eval_valid', True)
            eval_reason = entry.get('eval_reason', 'Not evaluated')
            
            if is_valid:
                st.success(f"✅ Valid: {eval_reason}")
            else:
                st.warning(f"⚠️ Warning: {eval_reason}")
            
            # Safety check
            safety_status = entry.get('safety_status', 'Not checked')
            st.caption(f"Safety: {safety_status}")


def process_query(question: str, sql_chain) -> dict:
    """Process a natural language query and return results."""
    result = {
        'question': question,
        'timestamp': datetime.now().strftime("%H:%M:%S"),
        'sql': None,
        'columns': None,
        'results': None,
        'error': None,
        'eval_valid': True,
        'eval_reason': '',
        'safety_status': ''
    }
    
    try:
        # Generate SQL
        with st.spinner("🧠 Generating SQL query..."):
            raw_sql = sql_chain.generate_sql(question)
            cleaned_sql = clean_sql(raw_sql)
            result['sql'] = cleaned_sql
        
        # Safety validation
        is_safe, safety_msg = validate_sql_safety(cleaned_sql)
        result['safety_status'] = safety_msg
        
        if not is_safe:
            result['error'] = f"Safety check failed: {safety_msg}"
            result['eval_valid'] = False
            result['eval_reason'] = safety_msg
            return result
        
        # LLM-based evaluation
        with st.spinner("🔍 Evaluating query correctness..."):
            is_valid, eval_reason = sql_chain.evaluate_sql(question, cleaned_sql)
            result['eval_valid'] = is_valid
            result['eval_reason'] = eval_reason
        
        # Execute query
        with st.spinner("⚡ Executing query..."):
            columns, rows, error = execute_query(cleaned_sql)
            
            if error:
                result['error'] = error
            else:
                result['columns'] = columns
                result['results'] = rows
        
    except Exception as e:
        result['error'] = str(e)
        result['eval_valid'] = False
        result['eval_reason'] = f"Error: {str(e)}"
    
    return result


def main():
    """Main application entry point."""
    init_session_state()
    
    # Initialize database
    if not st.session_state.db_initialized:
        init_database()
        st.session_state.db_initialized = True
    
    # Initialize SQL chain
    if st.session_state.sql_chain is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key or api_key.strip() == "":
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1a1a2e 0%, #252540 100%); 
                        border: 1px solid #7c3aed; border-radius: 1rem; padding: 2rem; 
                        margin: 2rem auto; max-width: 600px; text-align: center;">
                <h2 style="color: #a78bfa; margin-bottom: 1rem;">🔑 API Key Required</h2>
                <p style="color: #e2e8f0; margin-bottom: 1.5rem;">
                    To use this application, you need to configure your Groq API key.
                </p>
                <div style="background: #1e1e2e; border-radius: 0.5rem; padding: 1rem; text-align: left;">
                    <p style="color: #a0aec0; font-size: 0.9rem; margin-bottom: 0.5rem;">
                        <strong>Step 1:</strong> Get your API key from 
                        <a href="https://console.groq.com/keys" target="_blank" style="color: #4da6ff;">console.groq.com/keys</a>
                    </p>
                    <p style="color: #a0aec0; font-size: 0.9rem; margin-bottom: 0.5rem;">
                        <strong>Step 2:</strong> Add it to <code style="background: #313244; padding: 0.2rem 0.5rem; border-radius: 0.25rem;">/app/backend/.env</code>
                    </p>
                    <code style="display: block; background: #313244; padding: 0.75rem; border-radius: 0.25rem; color: #6ee7b7; margin-top: 0.5rem;">
                        GROQ_API_KEY=gsk_your_api_key_here
                    </code>
                    <p style="color: #a0aec0; font-size: 0.9rem; margin-top: 1rem;">
                        <strong>Step 3:</strong> Restart the application
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.stop()
        
        try:
            st.session_state.sql_chain = create_sql_chain(get_db_path())
        except Exception as e:
            st.error(f"Failed to initialize LLM: {str(e)}")
            st.stop()
    
    # Render components
    render_sidebar()
    render_header()
    
    # Check for pending query from example buttons
    pending_query = st.session_state.get('pending_query', None)
    if pending_query:
        del st.session_state.pending_query
    
    # Main chat interface
    st.markdown("### 💬 Chat with your Database")
    
    # Query input
    query_input = st.chat_input(
        placeholder="Ask a question about your data...",
        key="query_input"
    )
    
    # Process query (from input or example)
    current_query = pending_query or query_input
    
    if current_query:
        result = process_query(current_query, st.session_state.sql_chain)
        st.session_state.query_history.append(result)
    
    # Display query history (most recent at bottom)
    if st.session_state.query_history:
        for i, entry in enumerate(st.session_state.query_history):
            render_query_result(entry, i)
    else:
        # Welcome message
        st.markdown("""
        <div style="text-align: center; padding: 3rem; color: #a0aec0;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
            <h3 style="color: #e2e8f0;">Welcome to Text-to-SQL Assistant</h3>
            <p>Type a question about your data or select an example query from the sidebar to get started.</p>
            <p style="font-size: 0.85rem; margin-top: 1rem;">
                Try asking: "Show all customers" or "Who spent the most?"
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Statistics footer
    if st.session_state.query_history:
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)
        
        total_queries = len(st.session_state.query_history)
        successful = sum(1 for q in st.session_state.query_history if q.get('results') is not None)
        failed = sum(1 for q in st.session_state.query_history if q.get('error'))
        validated = sum(1 for q in st.session_state.query_history if q.get('eval_valid', False))
        
        with col1:
            st.metric("Total Queries", total_queries)
        with col2:
            st.metric("Successful", successful)
        with col3:
            st.metric("Failed", failed)
        with col4:
            st.metric("Validated", validated)


if __name__ == "__main__":
    main()
