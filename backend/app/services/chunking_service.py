import uuid

from app.models.document import Chunk, Document

# Target chunk size and overlap, measured in words (a simple, effective
# proxy for token count without needing a real tokenizer at this stage).
CHUNK_SIZE_WORDS = 200
CHUNK_OVERLAP_WORDS = 40


def _split_text_into_chunks(text: str) -> list[str]:
    """
    Split a block of text into overlapping word-based chunks.

    Overlap matters: without it, a sentence spanning the cut point between
    two chunks would be fragmented and lose meaning in both halves. Keeping
    the last CHUNK_OVERLAP_WORDS words of one chunk as the start of the
    next preserves context across the boundary.
    """
    words = text.split()

    if len(words) <= CHUNK_SIZE_WORDS:
        return [text] if text.strip() else []

    chunks = []
    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE_WORDS
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))

        if end >= len(words):
            break

        start = end - CHUNK_OVERLAP_WORDS  # step forward, but overlap the tail

    return chunks


class ChunkingService:
    """
    Converts a Document into a list of Chunks, ready for embedding.

    Chunking strategy:
    - For documents with sections (Word, PDF): chunk within each section,
      preserving heading/page_number on every resulting chunk.
    - For documents with tables but no sections (CSV, Excel): chunk per
      table, since a table is typically a coherent, related unit.
    """

    def chunk_document(self, document: Document) -> list[Chunk]:
        chunks: list[Chunk] = []
        chunk_index = 0

        # Case 1: document has sections (Word, PDF)
        for section in document.sections:
            text_pieces = _split_text_into_chunks(section.content)

            for piece in text_pieces:
                chunks.append(
                    Chunk(
                        id=str(uuid.uuid4()),
                        document_id=document.id,
                        filename=document.filename,
                        document_type=document.document_type,
                        text=piece,
                        heading=section.heading,
                        page_number=section.page_number,
                        sheet_name=section.sheet_name,
                        chunk_index=chunk_index,
                    )
                )
                chunk_index += 1

        # Case 2: document has tables but no sections (CSV, Excel)
        if not document.sections:
            for table in document.tables:
                # Render the table as readable text for this chunk.
                header_line = " | ".join(table.headers)
                row_lines = [" | ".join(row) for row in table.rows]
                table_text = "\n".join([header_line] + row_lines)

                text_pieces = _split_text_into_chunks(table_text)

                for piece in text_pieces:
                    chunks.append(
                        Chunk(
                            id=str(uuid.uuid4()),
                            document_id=document.id,
                            filename=document.filename,
                            document_type=document.document_type,
                            text=piece,
                            heading=table.name,
                            page_number=table.page_number,
                            sheet_name=table.sheet_name,
                            chunk_index=chunk_index,
                        )
                    )
                    chunk_index += 1

        return chunks