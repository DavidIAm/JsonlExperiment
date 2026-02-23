import os
import chromadb

def reset_database():
    host = os.getenv("CHROMA_HOST", "localhost")
    port = int(os.getenv("CHROMA_PORT", 8000))

    print(f"Connecting to ChromaDB at {host}:{port}...")
    client = chromadb.HttpClient(host=host, port=port)

    collections = client.list_collections()
    collection_names = [c.name for c in collections]

    if "java_docs" in collection_names:
        print("Found 'java_docs' collection. Deleting...")
        client.delete_collection("java_docs")
        print("✅ Database cleared.")
    else:
        print("❓ No collection named 'java_docs' found. Nothing to delete.")

if __name__ == "__main__":
    reset_database()