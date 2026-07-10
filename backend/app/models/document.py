from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    """Supported document formats. Add new formats here as parsers are added."""
    PDF = "pdf"
    EXCEL = "excel"
    WORD = "word"
    CSV = "csv"


class Section(BaseModel):
    """
    A logical chunk of a document's structure — e.g. a heading + its
    text in a PDF/Word doc, or a sheet name + its content in Excel.
    """
    heading: Optional[str] = None
    content: str
    page_number: Optional[int] = None
    sheet_name: Optional[str] = None


class Table(BaseModel):
    """
    A structured table extracted from a document (e.g. an Excel sheet,
    or a table found inside a PDF/Word doc).
    """
    name: Optional[str] = None          # e.g. sheet name, or "Table 1"
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)
    page_number: Optional[int] = None
    sheet_name: Optional[str] = None


class DocumentMetadata(BaseModel):
    """
    Deterministic metadata extracted via plain Python code (never the LLM),
    per the project's metadata extraction requirements.
    """
    filename: str
    document_type: DocumentType
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    page_count: Optional[int] = None
    sheet_names: list[str] = Field(default_factory=list)
    row_count: Optional[int] = None
    column_names: list[str] = Field(default_factory=list)


class Document(BaseModel):
    """
    The single, shared internal representation that every parser
    (PDFParser, ExcelParser, WordParser, CSVParser, ...) must return.
    Downstream components (chunking, embeddings, retrieval) work
    exclusively against this shape, regardless of original file format.
    """
    id: str
    filename: str
    document_type: DocumentType
    title: Optional[str] = None
    text: str
    sections: list[Section] = Field(default_factory=list)
    tables: list[Table] = Field(default_factory=list)
    metadata: DocumentMetadata

class Chunk(BaseModel):
    """
    A single retrievable unit of text, produced by splitting a Document's
    sections (or tables) into appropriately-sized pieces. This is what
    actually gets embedded and stored in ChromaDB, and what gets cited
    when answering a question.
    """
    id: str
    document_id: str          # links back to the parent Document
    filename: str
    document_type: DocumentType
    text: str
    heading: Optional[str] = None
    page_number: Optional[int] = None
    sheet_name: Optional[str] = None
    chunk_index: int          # position of this chunk within its document, for ordering