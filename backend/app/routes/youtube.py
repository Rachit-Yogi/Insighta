from fastapi import APIRouter, Request
from app.models.schemas import YoutubeRequest
from app.services.youtube_loader import load_youtube_transcript, extract_video_id
from app.services.embeddings import split_text
from app.services.retriever import create_vector_store
from app.utils.source_manager import SourceManager


router = APIRouter()


@router.post("/youtube")
async def process_youtube(request_data: YoutubeRequest, request: Request):
    
    # Extract video ID and basic title
    video_id = extract_video_id(request_data.url)
    video_title = f"YouTube Video ({video_id})"  # Can be enhanced with actual title later
    
    # Register source with SourceManager
    source_metadata = SourceManager.register_youtube_source(
        video_url=request_data.url,
        video_title=video_title,
        video_id=video_id
    )
    source_id = source_metadata["source_id"]
    
    docs = load_youtube_transcript(request_data.url)
    
    # Enrich chunks with source tracking
    for doc in docs:
        doc.metadata = SourceManager.enrich_chunk_metadata(doc.metadata, source_id)
    
    chunks = split_text(docs)
    print(chunks)
    print("Total chunks created:", len(chunks))
    
    vector_db = create_vector_store(chunks)
    
    request.app.state.vector_db = vector_db
    
    # Track source in app state for frontend
    if not hasattr(request.app.state, 'sources'):
        request.app.state.sources = {}
    
    request.app.state.sources[source_id] = {
        "source_id": source_id,
        "name": video_title,
        "type": "youtube",
        "url": request_data.url
    }
    
    return {
        "message": "YouTube transcript loaded and processed successfully",
        "source_id": source_id,
        "source_name": video_title,
        "source_type": "youtube",
        "video_url": request_data.url,
        "video_id": video_id
    }
