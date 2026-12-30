
from pathlib import Path
from langchain_chroma import Chroma

from rag.embedding import get_embeddings
from rag.ingestion import load_documents, split_documents

DB_DIR = Path(__file__).resolve().parent.parent / "chroma_db"


def get_vector_store():
    vector_store = Chroma(
        persist_directory=str(DB_DIR),
        embedding_function=get_embeddings(),
        collection_name="security_policies"
    )

    # Automatically initialize an empty database
    if vector_store._collection.count() == 0:
        print("ChromaDB is empty. Creating vector database...")

        documents = load_documents()
        chunks = split_documents(documents)

        if not chunks:
            raise RuntimeError(
                "No policy documents found in the knowledge directory."
            )

        vector_store.add_documents(chunks)

        print(f"ChromaDB initialized with {len(chunks)} chunks.")

    return vector_store


def retrieve_context(question: str, k: int = 3):
    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        question,
        k=k
    )

    return results


if __name__ == "__main__":
    question = "Who can approve vendor payments?"

    results = retrieve_context(question)

    for result in results:
        print("\n--- Retrieved Policy ---")
        print(result.page_content)
