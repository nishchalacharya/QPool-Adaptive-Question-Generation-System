# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Groq API Key (get from: https://console.groq.com/keys)
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    
    # Groq Model (options: mixtral-8x7b-32768, llama2-70b-4096, gemma-7b-it)
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # LLM Settings
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    USE_LLM = bool(GROQ_API_KEY)  # Only use LLM if Groq key is available
    
    # Agent settings
    ENABLE_MISCONCEPTION_AGENT = True
    ENABLE_LOGIC_AGENT = True
    ENABLE_NUMERIC_AGENT = True
    ENABLE_SIMILARITY_AGENT = True
    
    # Distractor settings
    MAX_DISTRACTORS = 4
    MIN_SIMILARITY = 0.1
    MAX_SIMILARITY = 0.85
    
    # File paths
    MISCONCEPTIONS_DB_PATH = "distractor_db.json"
    
    # For backward compatibility
    LLM_MODEL = GROQ_MODEL  # Alias for compatibility
    OPENAI_API_KEY = ""  # Empty since we're not using OpenAI