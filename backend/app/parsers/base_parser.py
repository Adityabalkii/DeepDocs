from abc import ABC, abstractmethod
from pathlib import Path

from app.models.document import Document, DocumentType


class BaseParser(ABC):
    """
    Abstract interface that every document parser must implement.

    This guarantees PDFParser, ExcelParser, WordParser, CSVParser (and any
    future format added later) all expose the same methods and return the
    same shared Document model — allowing the rest of the system (chunking,
    embeddings, retrieval) to work with any parser interchangeably.
    """

    #: Concrete subclasses must set this to their corresponding DocumentType.
    document_type: DocumentType

    @abstractmethod
    def parse(self, file_path: Path) -> Document:
        """
        Parse the given file and return a fully populated Document object.

        Args:
            file_path: Path to the uploaded file on disk.

        Returns:
            A Document instance containing extracted text, sections,
            tables, and metadata.
        """
        raise NotImplementedError

    @abstractmethod
    def supports(self, file_path: Path) -> bool:
        """
        Return True if this parser is able to handle the given file
        (typically checked via file extension), False otherwise.

        This lets a future DocumentRouter ask each registered parser
        "can you handle this file?" without hardcoding format-to-parser
        mappings all over the codebase.
        """
        raise NotImplementedError