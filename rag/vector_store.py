from pathlib import Path
from langchain_chroma import Chroma

from rag.embedding import get_embeddings
from rag.ingestion import load_documents, split_documents

DB_DIR = Path(__file__).resolve().parent.parent / "chroma_db"

def build_vector_store():
    documents = load_documents()
    chunks = split_documents(documents)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding= get_embeddings(),
        persist_directory=str(DB_DIR),
        collection_name="security_policies"
    )

    return vector_store

if __name__ == "__main__":
    store = build_vector_store()
    print("Vector store created successfully!")

    results = store.similarity_search(
        "Who can approve vendor payments?",
        k=3
    )

    for result in results:
        print("\n--- Retrieved Chunk ---")
        print(result.page_content)