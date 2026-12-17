import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.vector_store import search_documents

questions = [
    "How many casual leave days does an employee receive?",
    "Can employees take casual leave during probation?",
    "Can unused sick leave be carried over?",
    "How many days in advance should casual leave be requested?",
]

print("Testing employee policy questions...\n")

for question in questions:
    print("Question:", question)

    results = search_documents(question, top_k=2)

    if not results["documents"]:
        print("No relevant policy information found.")
        continue

    for document, metadata, distance in zip(
        results["documents"],
        results["metadatas"],
        results["distances"],
    ):
        print("Retrieved policy:", metadata["title"])
        print("Page:", metadata["page"])
        print("Distance:", round(distance, 4))
        print("Evidence:", document[:300])
        print("---")

    print()

print("Policy retrieval testing completed.")
