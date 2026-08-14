import chromadb

try:
    chroma_client = chromadb.PersistentClient(path="./chroma_db")
    collection = chroma_client.get_collection(name="rag_documents")
    res = collection.get(where={"tenant_id": "tenant_cf3598e5e49b"})
    print("Docs found:", len(res['documents']))
    for doc in res['documents']:
        print("---")
        print(doc)
except Exception as e:
    print("Error:", e)
