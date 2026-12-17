import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_processor import extract_pdf_pages, process_pdf

pdf_path = Path(__file__).resolve().parents[2] / "data" / "sample_policies" / "sample_leave_policy.pdf"

print("Testing actual PDF extraction...")

pages = extract_pdf_pages(pdf_path)
chunks = process_pdf(pdf_path)

print("PDF extraction: PASSED")
print("Total pages:", len(pages))
print("Total text chunks:", len(chunks))

print("\nExtracted content preview:")
print(pages[0]["text"][:500])

print("\nChunk metadata:")
for chunk in chunks[:3]:
    print({
        "title": chunk["title"],
        "page": chunk["page"],
        "chunk": chunk["chunk"],
    })

assert len(pages) > 0
assert len(chunks) > 0
assert "SAMPLE LEAVE POLICY" in pages[0]["text"]

print("\nActual PDF processing test: PASSED")
