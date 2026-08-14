from app.services.vector_service import search_documents

try:
    results = search_documents(tenant_id="tenant_cf3598e5e49b", query="What is the total contract value?", top_k=5)
    print("RESULTS FOUND:", len(results))
    for r in results:
        print("---")
        print(r['document'])
except Exception as e:
    print("Error:", e)
