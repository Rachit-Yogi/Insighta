import os
import shutil
from fastapi import APIRouter, UploadFile, Request
from app.services.pdf_loader import load_pdf
from app.services.retriever import create_vector_store
from app.services.embeddings import split_text
from app.utils.source_manager import SourceManager

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads")


@router.post("/upload")
async def upload_pdf(file: UploadFile, request: Request):

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, f"temp_{file.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Generate and register source
    source_metadata = SourceManager.register_pdf_source(file.filename)
    source_id = source_metadata["source_id"]

    try:
        docs = load_pdf(file_path)
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
    
    for i, doc in enumerate(docs):
        doc.metadata["page_number"] = i + 1
        doc.metadata["source"] = file.filename
        # Enrich with source tracking
        doc.metadata = SourceManager.enrich_chunk_metadata(doc.metadata, source_id)
    
    chunks = split_text(docs)

    vector_db = create_vector_store(chunks)

    # ✅ store in FastAPI app state (correct way)
    request.app.state.vector_db = vector_db

    # Track source in app state for frontend
    if not hasattr(request.app.state, 'sources'):
        request.app.state.sources = {}
    
    request.app.state.sources[source_id] = {
        "source_id": source_id,
        "name": file.filename,
        "type": "pdf"
    }

    return {
        "message": "PDF uploaded and processed successfully",
        "source_id": source_id,
        "source_name": file.filename,
        "source_type": "pdf"
    }
