import os
import hashlib
import json
import logging
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.graphs.graph_document import Node, Relationship, GraphDocument
from langchain_neo4j import Neo4jVector
from ..core.factory import get_llm, get_embeddings, get_graph
from ..core.config import settings

# Configure logging for production visibility
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self):
        self.llm = get_llm(json_mode=True)
        self.embeddings = get_embeddings()
        self.graph = get_graph()
        self._initialize_schema()

    def _initialize_schema(self):
        """Pre-configure Neo4j constraints and indexes for deduplication."""
        try:
            self.graph.query("CREATE CONSTRAINT file_hash_unique IF NOT EXISTS FOR (f:File) REQUIRE f.hash IS UNIQUE")
            self.graph.query("CREATE INDEX document_hash_index IF NOT EXISTS FOR (d:Document) ON (d.hash)")
            logger.info("Database schema initialized.")
        except Exception as e:
            logger.error(f"Schema initialization failed: {e}")

    def _generate_file_hash(self, content: str) -> str:
        return hashlib.md5(content.encode()).hexdigest()

    def _extract_kg(self, text: str) -> GraphDocument:
        """Extracts Graph data with defensive parsing to handle LLM hallucinations."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Extract entities and relationships from the text. "
                       "Output ONLY JSON with keys 'nodes' [id, type] and 'relationships' [source, target, type]."),
            ("human", "{input}")
        ])
        chain = prompt | self.llm
        
        try:
            response = chain.invoke({"input": text})
            data = json.loads(response.content)
            
            # Robust extraction: filter out malformed entities
            nodes = []
            for n in data.get('nodes', []):
                node_id = n.get('id')
                node_type = n.get('type', 'Entity') # Default to 'Entity' if type is missing
                if node_id:
                    nodes.append(Node(id=str(node_id), type=node_type))
            
            rels = []
            for r in data.get('relationships', []):
                src = r.get('source')
                tgt = r.get('target')
                rel_type = r.get('type', 'RELATED_TO') # Default relationship
                if src and tgt:
                    rels.append(Relationship(
                        source=Node(id=str(src), type="Entity"),
                        target=Node(id=str(tgt), type="Entity"),
                        type=rel_type
                    ))
            
            return GraphDocument(nodes=nodes, relationships=rels, source=Document(page_content=text))
        
        except Exception as e:
            logger.error(f"KG Extraction failed for chunk: {e}")
            return GraphDocument(nodes=[], relationships=[], source=Document(page_content=text))

    def run(self):
        """Processes all .txt files in the input directory with deduplication logic."""
        input_path = settings.INPUT_DIR
        if not os.path.exists(input_path):
            logger.error(f"Directory {input_path} not found.")
            return

        files = [f for f in os.listdir(input_path) if f.endswith(".txt")]
        logger.info(f"Found {len(files)} files to process.")

        for filename in files:
            try:
                path = os.path.join(input_path, filename)
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                file_hash = self._generate_file_hash(content)
                
                # Deduplication check
                res = self.graph.query("MATCH (f:File {hash: $hash}) RETURN f", {"hash": file_hash})
                if res:
                    logger.info(f"Skipping {filename}: Hash already exists.")
                    continue

                logger.info(f"Processing: {filename}")
                
                # 1. Extract and Save Knowledge Graph
                graph_doc = self._extract_kg(content)
                if graph_doc.nodes:
                    self.graph.add_graph_documents([graph_doc])
                
                # 2. Add Vector Embeddings
                doc = Document(page_content=content, metadata={"source": filename, "hash": file_hash})
                Neo4jVector.from_documents(
                    [doc], self.embeddings,
                    url=settings.NEO4J_URI, 
                    username=settings.NEO4J_USERNAME,
                    password=settings.NEO4J_PASSWORD, 
                    index_name=settings.VECTOR_INDEX_NAME
                )
                
                # 3. Finalize transaction: Mark file as processed and link to chunks
                self.graph.query("""
                MERGE (f:File {hash: $hash})
                SET f.name = $name, f.processed_at = datetime()
                WITH f
                MATCH (d:Document) WHERE d.text = $text
                SET d.hash = $hash
                MERGE (f)-[:HAS_CHUNK]->(d)
                """, {"text": content, "hash": file_hash, "name": filename})
                
                logger.info(f"Successfully completed ingestion for {filename}")

            except Exception as e:
                logger.error(f"Failed to process {filename}: {str(e)}")
                # Continue to next file instead of crashing
                continue