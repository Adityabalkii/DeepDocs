from pathlib import Path

from app.models.document import Document
from app.parsers.base_parser import BaseParser
from app.parsers.csv_parser import CSVParser
from app.parsers.excel_parser import ExcelParser
from app.parsers.pdf_parser import PDFParser
from app.parsers.word_parser import WordParser


class UnsupportedFileTypeError(Exception):
    """Raised when no registered parser can handle the given file."""
    pass


class DocumentRouter:
    """
    Detects the format of an uploaded file and delegates parsing to the
    correct parser. New formats (e.g. PowerPoint, images) can be added
    later by simply registering a new BaseParser subclass here — no
    other code in the system needs to change (Open/Closed Principle).
    """

    def __init__(self):
        # Every parser this router knows about. Order doesn't matter,
        # since each parser explicitly checks whether it supports a file.
        self._parsers: list[BaseParser] = [
            CSVParser(),
            ExcelParser(),
            WordParser(),
            PDFParser(),
        ]

    def route(self, file_path: Path) -> Document:
        """
        Find a parser that supports the given file and use it to parse
        the file into a Document. Raises UnsupportedFileTypeError if no
        registered parser can handle it.
        """
        for parser in self._parsers:
            if parser.supports(file_path):
                return parser.parse(file_path)

        raise UnsupportedFileTypeError(
            f"No parser available for file: {file_path.name} "
            f"(extension: {file_path.suffix})"
        )