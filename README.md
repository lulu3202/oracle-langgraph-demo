# Oracle LangGraph Demo

![LangGraph](https://img.shields.io/badge/LangGraph-1.0.3-blue)
![Python](https://img.shields.io/badge/Python-3.10+-green)
![Oracle](https://img.shields.io/badge/Oracle-23ai/26ai-red)

An MVP demo built using **LangGraph** that intelligently orchestrates between **Retrieval-Augmented Generation (RAG)** and **Oracle SQL** paths based on user queries. The application uses an LLM-based router (OpenAI GPT-4o-mini) for query routing and includes full **LangSmith tracing** for observability.

## 🎯 Features

- **🤖 LLM-Based Router**: Uses OpenAI GPT-4o-mini to intelligently classify and route queries
- **📚 RAG Path**: Returns relevant snippets from a local knowledge base using sentence-transformers embeddings and cosine similarity search
- **🗄️ SQL Path**: Executes SQL queries against an Oracle database (via SQLcl MCP) and returns results from the `support_tickets` table
- **📊 LangSmith Tracing**: Full observability of all agent decisions and actions
- **🎨 Streamlit UI**: Interactive web interface for testing queries
- **🧪 Unit & Integration Tests**: Comprehensive test coverage

## Project Structure

```
oracle-langgraph-demo
├── app.py                      # Streamlit web UI (main entry point)
├── run_streamlit.sh            # Script to launch the Streamlit app
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── langgraph.json              # LangGraph configuration
├── src/
│   ├── __init__.py
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── orchestrator.py    # LangGraph orchestrator
│   │   └── state.py            # State management (TypedDict)
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── router.py           # LLM-based query router
│   │   ├── rag_agent.py        # RAG agent with embeddings
│   │   └── sql_agent.py        # SQL agent with Oracle client
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── embeddings.py       # Sentence transformers embeddings
│   │   └── vector_store.py     # In-memory vector store
│   ├── database/
│   │   ├── __init__.py
│   │   └── oracle_client.py    # Oracle database interface
│   ├── mcp/
│   │   ├── __init__.py
│   │   └── sqlcl_client.py     # SQLcl MCP wrapper
│   └── utils/
│       ├── __init__.py
│       └── config.py            # Configuration (Pydantic)
├── data/
│   └── knowledge_base.md        # RAG knowledge base
├── tests/
│   ├── __init__.py
│   ├── test_rag_agent.py        # RAG agent tests
│   ├── test_sql_agent.py        # SQL agent tests
│   └── test_integration.py      # End-to-end tests
└── test_mcp_connection.py       # Database connection test utility
```

## Features
- **LLM-Based Router**: Uses OpenAI GPT-4o-mini to intelligently route queries to RAG or SQL paths
- **RAG Path**: Returns snippets from a local knowledge base when the similarity score exceeds a defined threshold
- **SQL Path**: Executes SQL queries against a local Oracle database and returns relevant rows from the `support_tickets` table
- **LangSmith Tracing**: Full observability of all agent decisions and actions

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.10 or higher** ([Download](https://www.python.org/downloads/))
- **Docker Desktop** ([Download](https://www.docker.com/products/docker-desktop))
- **Oracle SQLcl** ([Download](https://www.oracle.com/database/sqldeveloper/technologies/sqlcl/download/))
  - After downloading, extract SQLcl and note the path to the `sql` executable
  - Add SQLcl to your PATH or remember the full path (e.g., `/Users/username/Downloads/sqlcl/bin/sql`)
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))
- **LangSmith API Key** ([Sign up here](https://smith.langchain.com/))

## 🚀 Quick Start (From Fresh Clone)

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd oracle-langgraph-demo
```

### Step 2: Set Up Python Environment

```bash
# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows

# Install all dependencies
pip install -r requirements.txt
```

### Step 3: Set Up Oracle Database

```bash
# Pull the Oracle 23ai/26ai Free container (first time only)
docker pull container-registry.oracle.com/database/free:latest

# Run the Oracle container
# IMPORTANT: Replace YOUR_PASSWORD with a secure password of your choice
docker run -d \
  --name oracle26ai \
  -p 1521:1521 \
  -e ORACLE_PWD=YOUR_PASSWORD \
  container-registry.oracle.com/database/free:latest

# Wait for the database to be ready (this takes 5-10 minutes)
# Monitor the logs until you see "DATABASE IS READY TO USE!"
docker logs -f oracle26ai
```

**Important Notes:**
- ⚠️ **Replace `YOUR_PASSWORD`** with a password of your choice
- 💡 For quick demos, you can use a simple password like `DemoPass123`
- 🔒 **Never use simple passwords in production environments**
- 📝 **Remember this password** - you'll need it in the next steps
- Press `Ctrl+C` to stop following the logs once the database is ready

### Step 4: Create the Support Tickets Table

Once the Oracle database is ready, create the required table and sample data:

```bash
# Connect to the database using SQLcl
# Replace YOUR_PASSWORD with the password you set in Step 3
sql system/YOUR_PASSWORD@localhost:1521/FREEPDB1
```

Then execute the following SQL commands:

```sql
-- Create the support_tickets table
CREATE TABLE support_tickets (
    ticket_id NUMBER PRIMARY KEY,
    customer_name VARCHAR2(100),
    issue_description VARCHAR2(500),
    status VARCHAR2(20),
    created_date DATE
);

-- Insert sample data
INSERT INTO support_tickets VALUES (1, 'John Doe', 'Cannot connect to database', 'OPEN', SYSDATE-5);
INSERT INTO support_tickets VALUES (2, 'Jane Smith', 'Slow query performance', 'IN_PROGRESS', SYSDATE-3);
INSERT INTO support_tickets VALUES (3, 'Bob Johnson', 'Installation failed', 'CLOSED', SYSDATE-10);
INSERT INTO support_tickets VALUES (4, 'Alice Williams', 'Need help with backup', 'OPEN', SYSDATE-1);
INSERT INTO support_tickets VALUES (5, 'Charlie Brown', 'Memory usage too high', 'CLOSED', SYSDATE-7);
COMMIT;

-- Verify the data
SELECT * FROM support_tickets;

-- Exit SQLcl
exit
```

### Step 5: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your favorite editor
# nano .env
# OR
# code .env
```

Update the following values in `.env`:

```env
# Required: Add your OpenAI API key
OPENAI_API_KEY=sk-proj-your-actual-key-here

# Required: Add your LangSmith API key
LANGSMITH_API_KEY=lsv2_pt_your-actual-key-here

# Required: Update with the password you set in Step 3
# Format: username/password@host:port/service_name
ORACLE_CONNECTION_STRING=system/YOUR_PASSWORD@localhost:1521/FREEPDB1

# Optional: Customize your LangSmith project name
LANGSMITH_PROJECT=oracle-langgraph-demo
```

**Important**: Make sure the password in `ORACLE_CONNECTION_STRING` matches the password you used when creating the Docker container in Step 3.

### Step 6: Verify SQLcl Configuration

Ensure SQLcl is accessible. You have two options:

**Option A: Add SQLcl to your PATH** (recommended)

```bash
# Add to your shell profile (~/.zshrc or ~/.bashrc)
export PATH="/path/to/sqlcl/bin:$PATH"

# Reload your shell
source ~/.zshrc  # or ~/.bashrc
```

**Option B: Update the .env file with the full path**

```env
SQLCL_PATH=/path/to/sqlcl/bin/sql
```

## 🎮 Running the Application

### Streamlit Web UI

```bash
# Make sure your virtual environment is activated
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows

Run directly with Streamlit
streamlit run app.py

The Streamlit app will automatically open in your browser at **http://localhost:8501**

### ✨ Streamlit App Features

- **📝 Interactive Query Input**: Type any question or SQL-related query
- **🎯 Real-time Routing**: See which agent (RAG or SQL) handles your query
- **📊 Visual Metrics**: View similarity scores, processing time, and result counts
- **💬 Response Display**: Get formatted, easy-to-read responses
- **📜 Query History**: Review past queries and rerun them
- **🎨 Sample Queries**: Quick-start buttons for common queries

### What to Expect

When you submit a query, the app will:

1. **Route the Query**: The LLM router (GPT-4o-mini) decides whether to use RAG or SQL
2. **Show the Route**: A colored badge indicates which agent was selected
3. **Display Metrics**: Processing time, similarity scores, or result counts
4. **Show the Response**: Formatted answer from the selected agent
5. **Save to History**: Query is saved for easy rerun

**Example Queries:**
- 🗄️ SQL: "Show me open support tickets", "Find tickets for John Doe"
- 📚 RAG: "What is Oracle Database?", "What are the key features?"


### **Test LangSmith Tracing**

```bash
# Open LangSmith in your browser
open https://smith.langchain.com
```

1. Navigate to your project (name from `.env`)
2. ✅ Verify: You see traces for your queries
3. ✅ Verify: Each trace shows the LLM router decision
4. ✅ Verify: Traces show the agent execution (RAG or SQL)

```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.


---

**Built with ❤️ using LangGraph, Oracle Database, and OpenAI**