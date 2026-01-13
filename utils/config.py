import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-4o")
    
    # Local Embeddings
    EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")
    
    # ChromaDB
    CHROMADB_HOST = os.getenv("CHROMADB_HOST", "chromadb")
    CHROMADB_PORT = int(os.getenv("CHROMADB_PORT", 8000))
    COLLECTION_NAME = "rag_collection"
    
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 800))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 150))
    
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    DATA_DIR = "data"
    PDF_PATH = os.path.join(DATA_DIR, "provider_manual.pdf")

    # Postgres
    POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "rag_db")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

    # AWS Bedrock (Optional)
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    # Groq
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama3-70b-8192")

    # Ollama (Local)
    OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "llama3")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # LLM Provider Selection
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower() 

    @classmethod
    def validate(cls):
        if cls.LLM_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            logging.warning("OPENAI_API_KEY is not set. Some features may not work.")
        elif cls.LLM_PROVIDER == "groq" and not cls.GROQ_API_KEY:
            logging.warning("GROQ_API_KEY is not set. Some features may not work.")
        elif cls.LLM_PROVIDER == "ollama":
            # No API key needed for Ollama, but we might want to log that we expect it running
            pass
