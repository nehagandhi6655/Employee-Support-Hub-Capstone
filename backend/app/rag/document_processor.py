import re
from pathlib import Path

from pypdf import PdfReader


def extract_pdf_pages(file_path: str | Path) -> list[dict]:
    """Extract text from each page of a PDF."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    reader = PdfReader(str(path))
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text.strip(),
            })

    return pages


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[str]:
    """Split text into overlapping word-based chunks."""
    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be between 0 and chunk size.")

    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))

        if end == len(words):
            break

        start = end - overlap

    return chunks


def process_pdf(file_path: str | Path) -> list[dict]:
    """Extract PDF text and create separate chunks for numbered sections."""
    pages = extract_pdf_pages(file_path)
    processed_chunks = []

    heading_pattern = re.compile(
        r"(?m)^\s*(\d{1,2})\.\s+([^\n]+)"
    )

    for page_data in pages:
        text = page_data["text"]
        if "Training document only" in text:
            continue

        matches = list(heading_pattern.finditer(text))

        if not matches:
            sections = [{
                "number": 0,
                "title": "General content",
                "text": text,
            }]
        else:
            sections = []

            for index, match in enumerate(matches):
                start = match.start()
                end = (
                    matches[index + 1].start()
                    if index + 1 < len(matches)
                    else len(text)
                )

                section_text = text[start:end].strip()

                sections.append({
                    "number": int(match.group(1)),
                    "title": match.group(2).strip(),
                    "text": section_text,
                })

        for section in sections:
            chunks = chunk_text(
                section["text"],
                chunk_size=120,
                overlap=25,
            )

            for chunk_number, chunk in enumerate(chunks, start=1):
                processed_chunks.append({
                    "text": chunk,
                    "page": page_data["page"],
                    "section": section["number"],
                    "section_title": section["title"],
                    "chunk": chunk_number,
                    "title": Path(file_path).stem,
                })

    return processed_chunks


