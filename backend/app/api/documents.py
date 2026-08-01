import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from app.api.auth import get_current_user_id
from app.core.app_state import AppState
from app.core.config import settings
from app.core.dependencies import get_app_state
from app.parsers.document_router import DocumentRouter, UnsupportedFileTypeError

router = APIRouter(prefix="/documents", tags=["documents"])

_document_router = DocumentRouter()

# Resolve uploads directory as an absolute path, anchored to the project
# root — same reasoning as our .env and chroma_data path handling.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_UPLOADS_DIR = _PROJECT_ROOT / settings.uploads_dir
_UPLOADS_DIR.mkdir(exist_ok=True)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".csv"}


@router.post("/upload")
async def upload_document(
    file: UploadFile,
    state: AppState = Depends(get_app_state),
    user_id: str = Depends(get_current_user_id),
):
    """
    Upload a document, run it through the full ingestion pipeline
    (parse -> chunk -> embed -> store), and refresh BM25 so the new
    content is immediately searchable.
    """
    file_extension = Path(file.filename).suffix.lower()

    if file_extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{file_extension}'. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
        )

    # Save the uploaded file to disk with a unique name, avoiding
    # collisions if two people upload files with the same original name.
    saved_filename = f"{uuid.uuid4()}{file_extension}"
    saved_path = _UPLOADS_DIR / saved_filename

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        document = _document_router.route(saved_path)
        # The parser derived filename/title/table names from the on-disk
        # UUID-based path (needed to avoid filename collisions during
        # storage) — restore the real, original filename everywhere it
        # was used, so it's what gets shown/cited to the user, not the
        # internal storage UUID.
        original_stem = Path(file.filename).stem
        document.filename = file.filename
        document.metadata.filename = file.filename
        if document.title == saved_path.stem:
            document.title = original_stem
        for table in document.tables:
            if table.name == saved_path.stem:
                table.name = original_stem

        chunks = state.chunker.chunk_document(document)

        chunks = state.chunker.chunk_document(document)
        vectors = state.embedder.embed_chunks(chunks)
        state.storage.add_chunks(chunks, vectors)
        state.bm25.refresh(state.storage)
    except UnsupportedFileTypeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {e}")

    return {
        "document_id": document.id,
        "filename": document.filename,
        "document_type": document.document_type.value,
        "chunks_created": len(chunks),
        "message": "Document uploaded and processed successfully.",
    }

@router.get("")
async def list_documents(
    state: AppState = Depends(get_app_state),
    user_id: str = Depends(get_current_user_id),
):
    """
    List all uploaded documents, one entry per unique document_id
    (not per chunk), showing filename and document type.
    """
    data = state.storage.get_all_chunks()

    seen: dict[str, dict] = {}
    for metadata in data["metadatas"]:
        doc_id = metadata["document_id"]
        if doc_id not in seen:
            seen[doc_id] = {
                "document_id": doc_id,
                "filename": metadata["filename"],
                "document_type": metadata["document_type"],
            }

    return {"documents": list(seen.values())}