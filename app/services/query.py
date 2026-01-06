from langchain_neo4j import Neo4jVector
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from ..core.factory import get_llm, get_embeddings
from ..core.config import settings

class QueryService:
    def __init__(self):
        self.embeddings = get_embeddings()
        self.llm = get_llm()
        self.vector_store = Neo4jVector.from_existing_index(
            self.embeddings,
            url=settings.NEO4J_URI,
            username=settings.NEO4J_USERNAME,
            password=settings.NEO4J_PASSWORD,
            index_name=settings.VECTOR_INDEX_NAME
        )

    def ask(self, query: str):
        # Hybrid Retrieval: Vector + Graph-based context via custom Cypher if needed
        # Standard Vector RAG implementation
        retriever = self.vector_store.as_retriever(search_kwargs={'k': 3})
        
        template = """You are a helpful assistant. Use the following context (which includes extracted graph entities) to answer.
        Context: {context}
        Question: {question}
        Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        return chain.invoke(query)
