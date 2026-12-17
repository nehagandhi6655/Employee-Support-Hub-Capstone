import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.rag_service import answer_question


questions = [
    "Can I take casual leave during probation?",
    "How many casual leave days do employees receive?",
    "Does the company provide free international travel?",
]

for question in questions:
    print("\n" + "=" * 65)
    print("EMPLOYEE QUESTION:", question)

    try:
        result = answer_question(question)

        print("\nAI ANSWER:")
        print(result["answer"])

        print("\nSUPPORTED:", result["supported"])

        print("\nSOURCES:")
        for source in result["sources"]:
            print(
                f"Document: {source['document']} | "
                f"Section: {source['section']} | "
                f"Page: {source['page']}"
            )

    except Exception as error:
        print("TEST FAILED:", type(error).__name__)
        print("Details:", str(error)[:400])

print("\nGemini RAG testing completed.")
