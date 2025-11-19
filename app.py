"""
Streamlit UI for Oracle LangGraph Demo
Interactive interface to test LLM-based routing between RAG and SQL agents
"""

import streamlit as st
from src.graph.orchestrator import orchestrator_graph
from src.graph.state import OrchestratorState
import time

# Page configuration
st.set_page_config(
    page_title="Oracle LangGraph Demo",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF0000;
        text-align: center;
        padding: 1rem 0;
    }
    .route-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        font-size: 1.2rem;
        margin: 1rem 0;
    }
    .route-sql {
        background-color: #e3f2fd;
        color: #1976d2;
    }
    .route-rag {
        background-color: #f3e5f5;
        color: #7b1fa2;
    }
    .metric-card {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []

# Header
st.markdown('<div class="main-header">🤖 Oracle LangGraph Demo</div>', unsafe_allow_html=True)
st.markdown("### LLM-Powered Intelligent Query Router")
st.markdown("---")

# Database status check
try:
    from src.mcp.sqlcl_client import sqlcl_client
    if not sqlcl_client.test_connection():
        st.warning("⚠️ **Database Connection Issue**: Cannot connect to Oracle database. Make sure Docker and the oracle26ai container are running. You may need to restart this Streamlit app after starting the database.")
except Exception as e:
    st.error(f"❌ **Database Error**: {str(e)}")
    st.info("💡 **Tip**: Make sure Oracle database is running with `docker start oracle26ai`")

# Sidebar
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This demo showcases an **LLM-based orchestrator** that intelligently routes queries to:
    
    - 🗄️ **SQL Agent**: For database queries (tickets, customers, status)
    - 📚 **RAG Agent**: For knowledge base questions (features, documentation)
    
    **Powered by:**
    - LangGraph (orchestration)
    - OpenAI GPT-4o-mini (routing)
    - Oracle SQLcl MCP (database)
    - OpenAI Embeddings (RAG)
    """)
    
    st.markdown("---")
    
    st.header("🔧 Settings")
    show_debug = st.checkbox("Show Debug Info", value=False)
    show_state = st.checkbox("Show Full State", value=False)
    
    st.markdown("---")
    
    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Query Input")
    
    # Sample queries
    st.markdown("**Try these sample queries:**")
    sample_col1, sample_col2 = st.columns(2)
    
    with sample_col1:
        st.markdown("**📚 RAG Queries:**")
        if st.button("What is Oracle Database?"):
            st.session_state.current_query = "What is Oracle Database?"
        if st.button("How do I connect to Oracle?"):
            st.session_state.current_query = "How do I connect to Oracle?"
        if st.button("What are key features?"):
            st.session_state.current_query = "What are the key features of Oracle?"
    
    with sample_col2:
        st.markdown("**🗄️ SQL Queries:**")
        if st.button("Show all support tickets"):
            st.session_state.current_query = "Show me all support tickets"
        if st.button("Find ticket #1"):
            st.session_state.current_query = "Find ticket number 1"
        if st.button("Find tickets for John"):
            st.session_state.current_query = "Find tickets for John"
    
    st.markdown("---")
    
    # Query input
    user_query = st.text_input(
        "Enter your query:",
        value=st.session_state.get('current_query', ''),
        placeholder="e.g., 'Show me open tickets' or 'What is Oracle Database?'"
    )
    
    col_submit, col_clear = st.columns([1, 4])
    with col_submit:
        submit_button = st.button("🚀 Submit", type="primary", use_container_width=True)
    
    if submit_button and user_query:
        # Initialize state
        initial_state: OrchestratorState = {
            "user_query": user_query,
            "route_decision": "unknown",
            "rag_context": "",
            "rag_similarity_score": 0.0,
            "sql_query": "",
            "sql_results": [],
            "final_response": "",
            "error_message": ""
        }
        
        # Show processing
        with st.spinner("🤖 Processing your query..."):
            try:
                start_time = time.time()
                
                # Run orchestrator
                result = orchestrator_graph.invoke(initial_state)
                
                end_time = time.time()
                processing_time = end_time - start_time
                
                # Add to history
                st.session_state.history.insert(0, {
                    "query": user_query,
                    "result": result,
                    "time": processing_time,
                    "timestamp": time.strftime("%H:%M:%S")
                })
                
                # Clear current query
                if 'current_query' in st.session_state:
                    del st.session_state.current_query
                
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Display results
    if st.session_state.history:
        st.markdown("---")
        st.header("📊 Latest Result")
        
        latest = st.session_state.history[0]
        result = latest['result']
        
        # Route decision badge
        route = result['route_decision'].upper()
        badge_class = "route-sql" if route == "SQL" else "route-rag"
        st.markdown(
            f'<div class="route-badge {badge_class}">🎯 Routed to: {route} Agent</div>',
            unsafe_allow_html=True
        )
        
        # Metrics
        metric_cols = st.columns(3)
        with metric_cols[0]:
            st.metric("Processing Time", f"{latest['time']:.2f}s")
        with metric_cols[1]:
            if route == "RAG":
                st.metric("Similarity Score", f"{result['rag_similarity_score']:.4f}")
            else:
                st.metric("SQL Results", f"{len(result['sql_results'])} rows")
        with metric_cols[2]:
            st.metric("Timestamp", latest['timestamp'])
        
        # Response
        st.markdown("### 💬 Response")
        st.success(result['final_response'])
        
        # Debug info
        if show_debug:
            st.markdown("### 🔍 Debug Information")
            
            if route == "RAG":
                with st.expander("RAG Details"):
                    st.write("**Retrieved Context:**")
                    st.code(result['rag_context'], language="text")
                    st.write(f"**Similarity Score:** {result['rag_similarity_score']:.4f}")
            else:
                with st.expander("SQL Details"):
                    st.write("**Generated SQL Query:**")
                    st.code(result['sql_query'], language="sql")
                    st.write("**Query Results:**")
                    if result['sql_results']:
                        st.json(result['sql_results'])
                    else:
                        st.write("No results")
        
        # Full state
        if show_state:
            with st.expander("🔬 Full State Object"):
                st.json(result)
        
        # Errors
        if result['error_message']:
            st.warning(f"⚠️ Warning: {result['error_message']}")

with col2:
    st.header("📜 Query History")
    
    if not st.session_state.history:
        st.info("No queries yet. Try asking something!")
    else:
        for idx, item in enumerate(st.session_state.history):
            with st.expander(f"🕒 {item['timestamp']} - {item['result']['route_decision'].upper()}"):
                st.write(f"**Query:** {item['query']}")
                st.write(f"**Route:** {item['result']['route_decision'].upper()}")
                st.write(f"**Time:** {item['time']:.2f}s")
                
                if st.button(f"Rerun", key=f"rerun_{idx}"):
                    st.session_state.current_query = item['query']
                    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    Built with ❤️ using LangGraph, OpenAI, and Oracle | 
    <a href='https://smith.langchain.com' target='_blank'>View in LangSmith</a>
</div>
""", unsafe_allow_html=True)
