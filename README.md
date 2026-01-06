# GraphRAG: Enterprise Knowledge Search POC

###
This repository contains a production-standard GraphRAG (Graph-Augmented Retrieval-Augmented Generation) application. 
It leverages the structured relationships of a Knowledge Graph (Neo4j) combined with the semantic search capabilities of Vector Embeddings (Google) 
to provide deep, context-aware answers using Open Source LLMs via Groq.


# Agenda

- **Data Ingestion :**  Automated extraction of entities and relationships from .txt files.
- **Hybrid Storage:** Unified storage of vector embeddings, document metadata, and graph nodes in Neo4j.
- **Intelligent Querying:** Context-aware retrieval combining vector similarity and graph traversal.
- **Production Deployment:** Containerized architecture ready for CPU-only Kubernetes clusters.

# High-Level Architecture

The system operates in two distinct phases:

 **Ingestion Pipeline:**  (Some other data ingestion flow can be done for knowledge graph with vector embeddings)
   - **Source:**  Raw text files in /input. ( May may expand it for all other type)
   - **Processing:**  Groq (Llama 3.3) extracts a Knowledge Graph (Nodes & Edges).
   - **Embedding:**  Google text-embedding-004 generates semantic vectors.
   - **Storage:** Neo4j stores the text, the vectors, and the graph relationships in a single atomic record

 **RAG Pipeline:**  
   - **Retrieval:** Performs a vector search to find relevant chunks.
   - **Augmentation:**  (Optional) Traverses the graph to find neighbors of identified entities.
   - **Generation:**  Groq synthesizes a final answer based on the combined context.

 
# Prerequisites

- **Python :**  3.11+
- **Neo4j:** A reachable instance (Neo4j Aura or local Docker).
- **Groq API Key:** For high-speed LLM inference.
- **Google AI API Key:** For generating embeddings.
- **Docker & Kubectl:** CFor deployment.

# Concepts Proven

- **Entity Resolution :**  Avoiding duplicate data through content-addressable hashing (MD5).
- **Schema on-the-fly:** Demonstrating how LLMs can dynamically populate a graph without pre-defined strict ontologies.
- **Hybrid Retrieval:** Proof that combining "Search" (Vector) with "Logic" (Graph) reduces hallucinations and improves factual accuracy for complex internal documents.


## 🚀 Local Setup

### 1. Environment Configuration
Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
INPUT_DIR=./input
```

### 2. Installation

```env
# Install dependencies
pip install -r requirements.txt
```

### 3. Execution
Place your .txt files in the ./input directory.

Ingest Data:

```env
python -m app.main ingest
```

Query System:

```env
python -m app.main query
```

## Docker Deployment

Build the image:

```env

docker build -t graph-rag-app:latest .
```

### Run Ingestion:

```env

docker run --env-file .env -v $(pwd)/input:/input graph-rag-app:latest ingest

```

### Kubernetes Deployment

1. Create Configuration
Create k8s/configmap.yaml:

```env
apiVersion: v1
kind: ConfigMap
metadata:
  name: rag-config
data:
  GROQ_API_KEY: "your_key"
  GOOGLE_API_KEY: "your_key"
  NEO4J_URI: "your_neo4j_uri"
  NEO4J_PASSWORD: "your_password"
  INPUT_DIR: "/input"

```
  
2. Deploy to Cluster
Create k8s/deployment.yaml:

```env

apiVersion: apps/v1
kind: Deployment
metadata:
  name: graph-rag
spec:
  replicas: 1
  selector:
    matchLabels:
      app: graph-rag
  template:
    metadata:
      labels:
        app: graph-rag
    spec:
      containers:
      - name: graph-rag
        image: graph-rag-app:latest
        envFrom:
        - configMapRef:
            name: rag-config
        volumeMounts:
        - name: data-input
          mountPath: /input
      volumes:
      - name: data-input
        hostPath:
          path: /mnt/data/rag_input # Path on your K8s nodes

```

```env

kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml

```

## Key Notes:

- **Deduplication:** Files are hashed before processing. If the hash exists in Neo4j, the file is skipped.

- **Error Isolation:** If the LLM fails to extract a graph from a specific file, the system logs the error and continues to the next file.

- **Memory Management:** Optimized for CPU-only environments by offloading heavy inference to Groq and Google.



  ### HAPPY LEARNING
