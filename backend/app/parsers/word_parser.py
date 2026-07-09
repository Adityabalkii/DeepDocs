import uuid
from pathlib import Path

from docx import Document as DocxDocument

from app.models.document import Document, DocumentMetadata, DocumentType, Section, Table
from app.parsers.base_parser import BaseParser


class WordParser(BaseParser):
    """
    Parser for .docx files. Detects heading styles (Heading 1, Heading 2, ...)
    to split the document into Sections, and separately extracts any tables
    embedded in the document.
    """

    document_type = DocumentType.WORD

    def supports(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".docx"

    def parse(self, file_path: Path) -> Document:
        docx_doc = DocxDocument(file_path)

        sections: list[Section] = []
        current_heading: str | None = None
        current_content: list[str] = []

        def flush_current_section():
            """Save the section we've been accumulating, if it has content."""
            if current_heading is not None or current_content:
                sections.append(
                    Section(
                        heading=current_heading,
                        content="\n".join(current_content).strip(),
                    )
                )

        for paragraph in docx_doc.paragraphs:
            style_name = paragraph.style.name if paragraph.style else ""
            text = paragraph.text.strip()

            if not text:
                continue

            if style_name.startswith("Heading"):
                # A new heading starts a new section — save the previous one first.
                flush_current_section()
                current_heading = text
                current_content = []
            else:
                current_content.append(text)

        # Don't forget the final section after the loop ends.
        flush_current_section()

        # Extract any tables embedded in the document, separately from sections.
        tables: list[Table] = []
        for i, docx_table in enumerate(docx_doc.tables):
            headers = [cell.text.strip() for cell in docx_table.rows[0].cells]
            rows = [
                [cell.text.strip() for cell in row.cells]
                for row in docx_table.rows[1:]
            ]
            tables.append(Table(name=f"Table {i + 1}", headers=headers, rows=rows))

        # Build the full plain-text view: each section labeled by its heading.
        text_parts = [
            f"--- {s.heading or 'Untitled Section'} ---\n{s.content}"
            for s in sections
        ]

        # Title: use the first heading found, or fall back to the filename.
        title = sections[0].heading if sections and sections[0].heading else file_path.stem

        metadata = DocumentMetadata(
            filename=file_path.name,
            document_type=DocumentType.WORD,
        )

        return Document(
            id=str(uuid.uuid4()),
            filename=file_path.name,
            document_type=DocumentType.WORD,
            title=title,
            text="\n\n".join(text_parts),
            sections=sections,
            tables=tables,
            metadata=metadata,
        )