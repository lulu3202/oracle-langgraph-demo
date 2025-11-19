import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import Optional

load_dotenv()

class Settings(BaseSettings):
    """Centralized configuration loaded from .env"""
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "")
    oracle_connection_string: str = os.getenv("ORACLE_CONNECTION_STRING", "system/trial123@localhost:1521/FREEPDB1")
    
    # Knowledge Base
    knowledge_base_path: str = os.getenv("KNOWLEDGE_BASE_PATH", "data/knowledge_base.md")
    
    # Embeddings
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    similarity_threshold: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.75"))
    
    # SQL
    sql_query_timeout: int = int(os.getenv("SQL_QUERY_TIMEOUT", "30"))
    
    # LangSmith
    langsmith_api_key: Optional[str] = os.getenv("LANGSMITH_API_KEY")
    langsmith_project_id: str = os.getenv("LANGSMITH_PROJECT_ID", "oracle-langgraph-demo")
    
    # OpenAI
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra fields in .env

# Singleton instance
settings = Settings()