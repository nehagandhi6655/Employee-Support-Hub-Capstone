import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.rag.document_processor import process_pdf

pdf_path = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "sample_policies"
    / "sample_leave_policy.pdf"
)

chunks = process_pdf(pdf_path)

print("Testing section-based PDF processing...")
print("Total chunks:", len(chunks))
print("\nDetected policy sections:")

for item in chunks:
    print(
        f"Section {item['section']}: "
        f"{item['section_title']} | "
        f"Page {item['page']}"
    )

detected_sections = sorted({
    item["section"] for item in chunks
})

print("\nUnique sections:", detected_sections)
print("Total unique sections:", len(detected_sections))

assert len(detected_sections) == 10, "Expected 10 policy sections."

print("\nSection-based processing: PASSED")
