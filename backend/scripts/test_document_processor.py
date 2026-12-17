import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_processor import chunk_text, extract_pdf_pages

print("Testing PDF document processor...")

# Generate exactly 2,500 words.
sample_text = " ".join(
    [f"word{number}" for number in range(1, 2501)]
)

chunks = chunk_text(
    sample_text,
    chunk_size=1000,
    overlap=150,
)

print("Chunking: PASSED")
print("Total chunks:", len(chunks))
print("First chunk words:", len(chunks[0].split()))
print("Second chunk words:", len(chunks[1].split()))
print("Third chunk words:", len(chunks[2].split()))

assert len(chunks) == 3
assert len(chunks[0].split()) == 1000
assert len(chunks[1].split()) == 1000
assert len(chunks[2].split()) == 800

print("\nTesting missing PDF handling...")

try:
    extract_pdf_pages("nonexistent_test.pdf")
except FileNotFoundError:
    print("Missing PDF validation: PASSED")

print("\nDocument processor tests: PASSED")
