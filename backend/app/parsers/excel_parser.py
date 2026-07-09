import uuid
from pathlib import Path

import pandas as pd

from app.models.document import Document, DocumentMetadata, DocumentType, Table
from app.parsers.base_parser import BaseParser


class ExcelParser(BaseParser):
    """
    Parser for .xlsx files. Reads every sheet in the workbook, representing
    each sheet as its own Table, and builds a combined plain-text view
    across all sheets for the Document's `text` field.
    """

    document_type = DocumentType.EXCEL

    def supports(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".xlsx"

    def parse(self, file_path: Path) -> Document:
        # sheet_name=None tells pandas to read ALL sheets, returning a
        # dict of {sheet_name: DataFrame} instead of a single DataFrame.
        sheets: dict[str, pd.DataFrame] = pd.read_excel(
            file_path, sheet_name=None, engine="openpyxl"
        )

        tables: list[Table] = []
        text_parts: list[str] = []
        total_rows = 0
        all_columns: list[str] = []

        for sheet_name, df in sheets.items():
            tables.append(
                Table(
                    name=sheet_name,
                    sheet_name=sheet_name,
                    headers=[str(col) for col in df.columns],
                    rows=df.astype(str).values.tolist(),
                )
            )

            # Build a readable text block per sheet, clearly labeled,
            # so downstream chunking/embedding knows which sheet each
            # piece of text came from.
            text_parts.append(f"--- Sheet: {sheet_name} ---\n{df.to_markdown(index=False)}")

            total_rows += len(df)
            all_columns.extend(str(col) for col in df.columns)

        metadata = DocumentMetadata(
            filename=file_path.name,
            document_type=DocumentType.EXCEL,
            sheet_names=list(sheets.keys()),
            row_count=total_rows,
            column_names=list(dict.fromkeys(all_columns)),  # de-duplicated, order-preserved
        )

        return Document(
            id=str(uuid.uuid4()),
            filename=file_path.name,
            document_type=DocumentType.EXCEL,
            title=file_path.stem,
            text="\n\n".join(text_parts),
            sections=[],
            tables=tables,
            metadata=metadata,
        )