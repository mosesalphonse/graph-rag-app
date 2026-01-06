from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_neo4j import Neo4jGraph
from .config import settings

def get_llm(json_mode=False):
    kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
    return ChatGroq(
        model=settings.LLM_MODEL,
        temperature=0,
        groq_api_key=settings.GROQ_API_KEY,
        model_kwargs=kwargs
    )

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        google_api_key=settings.GOOGLE_API_KEY
    )

def get_graph():
    return Neo4jGraph(
        url=settings.NEO4J_URI,
        username=settings.NEO4J_USERNAME,
        password=settings.NEO4J_PASSWORD
    )
