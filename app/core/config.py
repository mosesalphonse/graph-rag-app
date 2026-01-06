import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GROQ_API_KEY: str = ""
    GOOGLE_API_KEY: str =""
    NEO4J_URI: str = ""
    NEO4J_USERNAME: str = "neo4j"
    NEO4J_PASSWORD: str = ""
    INPUT_DIR: str = "/input"
    VECTOR_INDEX_NAME: str = "vector_index"
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    LLM_MODEL: str = "llama-3.3-70b-versatile"

    class Config:
        env_file = ".env"

settings = Settings()
