from fastapi import APIRouter, HTTPException, Request

from app.models.schemas import YoutubeRequest
from app.services.youtube_loader import (
    TranscriptAccessBlocked,
    extract_video_id,
    load_youtube_transcript,
)
from app.services.embeddings import split_text
from app.services.retriever import create_vector_store
from app.utils.source_manager import SourceManager


router = APIRouter()


@router.post("/youtube")
async def process_youtube(request_data: YoutubeRequest, request: Request):
    video_id = extract_video_id(request_data.url)
    if not video_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube URL. Please provide a valid video link.",
        )

    video_title = f"YouTube Video ({video_id})"

    try:
        docs = load_youtube_transcript(request_data.url)
    except TranscriptAccessBlocked as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    source_metadata = SourceManager.register_youtube_source(
        video_url=request_data.url,
        video_title=video_title,
        video_id=video_id,
    )
    source_id = source_metadata["source_id"]

    for doc in docs:
        doc.metadata = SourceManager.enrich_chunk_metadata(doc.metadata, source_id)

    chunks = split_text(docs)
    vector_db = create_vector_store(chunks)
    request.app.state.vector_db = vector_db

    if not hasattr(request.app.state, "sources"):
        request.app.state.sources = {}

    request.app.state.sources[source_id] = {
        "source_id": source_id,
        "name": video_title,
        "type": "youtube",
        "url": request_data.url,
    }

    return {
        "message": "YouTube transcript loaded and processed successfully",
        "source_id": source_id,
        "source_name": video_title,
        "source_type": "youtube",
        "video_url": request_data.url,
        "video_id": video_id,
    }
