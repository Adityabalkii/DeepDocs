import uuid
from pathlib import Path

import fitz  # PyMuPDF

from app.models.document import Document, DocumentMetadata, DocumentType, Section
from app.parsers.base_parser import BaseParser

# Any text span with a font size >= this threshold is treated as a heading.
# This is a pragmatic heuristic, not a guarantee — real PDFs vary widely.
HEADING_FONT_SIZE_THRESHOLD = 14.0


class PDFParser(BaseParser):
    """
    Parser for .pdf files. Uses PyMuPDF to extract text page by page.
    Headings are inferred heuristically from font size, since PDFs
    (unlike .docx) have no built-in structural "this is a heading" tag.
    """

    document_type = DocumentType.PDF

    def supports(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".pdf"

    def parse(self, file_path: Path) -> Document:
        pdf = fitz.open(file_path)

        sections: list[Section] = []
        current_heading: str | None = None
        current_content: list[str] = []
        current_page: int = 1

        def flush_current_section(page_number: int):
            if current_heading is not None or current_content:
                sections.append(
                    Section(
                        heading=current_heading,
                        content="\n".join(current_content).strip(),
                        page_number=page_number,
                    )
                )

        for page_index in range(len(pdf)):
            page = pdf[page_index]
            page_number = page_index + 1

            # "dict" gives structured access to each text span's font size,
            # unlike plain get_text("text") which only returns raw strings.
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if "lines" not in block:
                    continue  # skip non-text blocks (e.g. images)

                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue

                        font_size = span["size"]

                        if font_size >= HEADING_FONT_SIZE_THRESHOLD:
                            flush_current_section(current_page)
                            current_heading = text
                            current_content = []
                            current_page = page_number
                        else:
                            current_content.append(text)
                            current_page = page_number

        flush_current_section(current_page)

        text_parts = [
            f"--- {s.heading or 'Untitled Section'} (page {s.page_number}) ---\n{s.content}"
            for s in sections
        ]

        title = sections[0].heading if sections and sections[0].heading else file_path.stem

        metadata = DocumentMetadata(
            filename=file_path.name,
            document_type=DocumentType.PDF,
            page_count=len(pdf),
        )

        pdf.close()

        return Document(
            id=str(uuid.uuid4()),
            filename=file_path.name,
            document_type=DocumentType.PDF,
            title=title,
            text="\n\n".join(text_parts),
            sections=sections,
            tables=[],  # Table extraction from PDFs is a more advanced topic —
                        # deferred intentionally; see note below.
            metadata=metadata,
        )