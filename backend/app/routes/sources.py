"""
Endpoint for managing and retrieving source information.
"""

from fastapi import APIRouter, Request
from typing import Dict, Any
from app.models.schemas import SourceSelectionRequest
from app.utils.source_manager import SourceManager

router = APIRouter()


@router.get("/sources")
async def get_sources(request: Request) -> Dict[str, Any]:
    """
    Get all uploaded sources.
    
    Returns:
        Dictionary containing list of sources with their metadata
    """
    sources = {}
    for sid, meta in SourceManager.get_all_sources().items():
        sources[sid] = {
            "source_id": sid,
            "name": meta.get("source_name", "Unknown"),
            "type": meta.get("source_type", "unknown"),
            **({"url": meta["video_url"]} if meta.get("video_url") else {}),
        }

    if hasattr(request.app.state, 'sources'):
        sources.update(request.app.state.sources)
    
    return {
        "sources": sources,
        "count": len(sources)
    }


@router.post("/sources/select")
async def set_selected_sources(request_data: SourceSelectionRequest, request: Request) -> Dict[str, Any]:
    """
    Set which sources should be used for retrieval.
    This is mainly for tracking - actual filtering happens in query route.
    
    Args:
        request_data: List of source IDs to select
        
    Returns:
        Confirmation of selected sources
    """
    if not hasattr(request.app.state, 'selected_sources'):
        request.app.state.selected_sources = []
    
    request.app.state.selected_sources = request_data.selected_source_ids
    
    return {
        "selected_sources": request_data.selected_source_ids,
        "count": len(request_data.selected_source_ids)
    }
