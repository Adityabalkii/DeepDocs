import uuid
from pathlib import Path

import pandas as pd

from app.models.document import Document, DocumentMetadata, DocumentType, Table
from app.parsers.base_parser import BaseParser


class CSVParser(BaseParser):
    """
    Parser for .csv files. Uses pandas to reliably handle quoting,
    encoding, and missing values, then maps the result into our
    shared Document model.
    """

    document_type = DocumentType.CSV

    def supports(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".csv"

    def parse(self, file_path: Path) -> Document:
        df = pd.read_csv(file_path)

        # Build a simple human-readable text representation.
        # This is what gets embedded/searched later — a plain-text
        # rendering of the table, not just raw numbers.
        text = df.to_markdown(index=False)

        # Represent the CSV as a single structured Table, since a CSV
        # is fundamentally one table with no separate "sections".
        table = Table(
            name=file_path.stem,
            headers=[str(col) for col in df.columns],
            rows=df.astype(str).values.tolist(),
        )

        metadata = DocumentMetadata(
            filename=file_path.name,
            document_type=DocumentType.CSV,
            row_count=len(df),
            column_names=[str(col) for col in df.columns],
        )

        return Document(
            id=str(uuid.uuid4()),
            filename=file_path.name,
            document_type=DocumentType.CSV,
            title=file_path.stem,
            text=text,
            sections=[],
            tables=[table],
            metadata=metadata,
        )