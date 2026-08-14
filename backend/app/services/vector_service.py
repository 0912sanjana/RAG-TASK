import chromadb
from sentence_transformers import SentenceTransformer
from app.config import settings
import uuid
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Initialize ChromaDB client
try:
    if settings.CHROMA_HOST == "local":
        chroma_client = chromadb.PersistentClient(path="./chroma_db")
    else:
        chroma_client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
    collection = chroma_client.get_or_create_collection(name="rag_documents")
except Exception as e:
    logger.error(f"Failed to connect to ChromaDB: {e}")
    collection = None

# Initialize embedding model
try:
    embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
except Exception as e:
    logger.error(f"Failed to load embedding model: {e}")
    embedding_model = None

def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[str]:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def index_document(tenant_id: str, user_id: int, document_id: int, document_name: str, text: str):
    if collection is None or embedding_model is None:
        raise RuntimeError("Vector DB or Embedding Model not initialized")
    
    chunks = chunk_text(text)
    
    if not chunks:
        return
        
    embeddings = embedding_model.encode(chunks).tolist()
    
    ids = [f"{document_id}_{uuid.uuid4().hex[:8]}" for _ in chunks]
    metadatas = [
        {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "document_id": document_id,
            "document_name": document_name,
            "chunk_id": ids[i]
        } for i in range(len(chunks))
    ]
    
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )

def search_documents(tenant_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    if collection is None or embedding_model is None:
        raise RuntimeError("Vector DB or Embedding Model not initialized")
        
    query_embedding = embedding_model.encode([query]).tolist()[0]
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"tenant_id": tenant_id} # STRICT TENANT ISOLATION HERE
    )
    
    formatted_results = []
    if results and results.get("documents") and len(results["documents"][0]) > 0:
        for i in range(len(results["documents"][0])):
            formatted_results.append({
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if "distances" in results else None
            })
            
    return formatted_results
