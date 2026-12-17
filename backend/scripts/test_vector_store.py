import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.vector_store import add_documents, search_documents, get_vector_store

print("Testing ChromaDB vector store...")

add_documents(
    ids=["test-policy-001", "test-policy-002"],
    texts=[
        "Employees are entitled to annual leave according to company policy.",
        "Employees must contact the IT support team to reset their passwords.",
    ],
    metadatas=[
        {"title": "Leave Policy", "page": 1, "source": "test"},
        {"title": "IT Support Policy", "page": 1, "source": "test"},
    ],
)

collection = get_vector_store()

print("ChromaDB: CONNECTED")
print("Stored passages:", collection.count())

results = search_documents("How can I reset my password?", top_k=2)

print("\nSearch results:")
for document, metadata, distance in zip(
    results["documents"],
    results["metadatas"],
    results["distances"],
):
    print("Document:", metadata["title"])
    print("Content:", document)
    print("Distance:", round(distance, 4))
    print("---")

collection.delete(ids=["test-policy-001", "test-policy-002"])
print("Test records cleaned up.")
print("Vector store test: PASSED")
