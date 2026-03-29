# Text-to-SQL AI Assistant - PRD

## Original Problem Statement
Build a complete full-stack AI-powered Text-to-SQL web application with a modern chat-based interface.

## Architecture
- **Frontend**: Streamlit (chat-style UI, dark theme)
- **Backend**: Python with LangChain
- **LLM**: Groq API (llama3-8b-8192)
- **Database**: SQLite

## User Personas
1. **Data Analyst**: Queries database using natural language without SQL knowledge
2. **Developer**: Uses the tool for quick data exploration
3. **Business User**: Extracts insights from data conversationally

## Core Requirements (Static)
- Natural language to SQL conversion
- SQL validation and safety checks
- LLM-based query evaluation
- Query execution and result display
- Data visualization (charts)
- Query history management
- CSV export functionality

## What's Been Implemented (Jan 2026)

### Core Features ✅
1. **Streamlit Chat UI** - Modern dark-themed chat interface
2. **Database Module** (`database.py`)
   - SQLite setup with customers/orders tables
   - Sample data pre-populated
   - Query execution with error handling
3. **LLM Chain** (`llm_chain.py`)
   - LangChain SQL Query Chain
   - Groq integration (llama3-8b-8192)
   - SQL generation and evaluation
4. **Validators** (`validators.py`)
   - SQL cleaning and formatting
   - Safety validation (blocks DROP, DELETE, etc.)
   - Syntax validation
5. **Main App** (`app.py`)
   - Chat-based query interface
   - Tabbed output (SQL, Results, Evaluation)
   - Sidebar with schema and examples
   - Query history with clear option
   - CSV export functionality
   - SQL templates
   - Plotly charts for numeric data

### Extra Features ✅
- CSV export for query results
- SQL query templates/snippets
- Dark theme (developer-friendly)

## Prioritized Backlog

### P0 (Blocking - User Action Required)
- [ ] User must add GROQ_API_KEY to `/app/backend/.env`

### P1 (High Priority - Future)
- [ ] Query history persistence (save to file/db)
- [ ] Multiple database support
- [ ] Custom table upload

### P2 (Nice to Have)
- [ ] Query suggestions based on history
- [ ] Schema visualization
- [ ] Query optimization hints

## Next Tasks
1. User adds Groq API key
2. Test full query flow
3. Verify all example queries work
4. Test CSV export functionality
