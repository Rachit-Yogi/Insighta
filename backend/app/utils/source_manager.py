"""
Source metadata management for multi-source RAG system.
Handles UUID generation, metadata enrichment, and source tracking.
"""

import uuid
from typing import Dict, Any, List
from datetime import datetime
from app.core.database import get_supabase


class SourceManager:
    """Manages source IDs and metadata for uploaded documents."""
    
    # In-memory source registry (can be extended to database)
    _sources: Dict[str, Dict[str, Any]] = {}
    
    @staticmethod
    def generate_source_id() -> str:
        """Generate a unique source ID using UUID."""
        return str(uuid.uuid4())[:8]  # Use first 8 chars for readability
    
    @staticmethod
    def register_pdf_source(filename: str, source_id: str = None) -> Dict[str, Any]:
        """
        Register a PDF source with metadata.
        
        Args:
            filename: Name of the PDF file
            source_id: Optional pre-generated source ID
            
        Returns:
            Dictionary with source metadata
        """
        if source_id is None:
            source_id = SourceManager.generate_source_id()
        
        source_metadata = {
            "source_id": source_id,
            "source_name": filename,
            "source_type": "pdf",
            "original_filename": filename,
            "uploaded_at": datetime.now().isoformat(),
            "status": "active"
        }
        
        SourceManager._sources[source_id] = source_metadata

        # Persist to Supabase if available
        try:
            db = get_supabase()
            db.table("sources").insert({
                "source_id": source_id,
                "source_name": filename,
                "source_type": "pdf",
                "original_filename": filename,
                "status": "active"
            }).execute()
        except Exception:
            pass  # Fallback to in-memory only

        return source_metadata
    
    @staticmethod
    def register_youtube_source(video_url: str, video_title: str = None, 
                               video_id: str = None, source_id: str = None) -> Dict[str, Any]:
        """
        Register a YouTube source with metadata.
        
        Args:
            video_url: Full URL of the YouTube video
            video_title: Title of the video
            video_id: YouTube video ID
            source_id: Optional pre-generated source ID
            
        Returns:
            Dictionary with source metadata
        """
        if source_id is None:
            source_id = SourceManager.generate_source_id()
        
        source_name = video_title or f"YouTube Video ({video_id})"
        
        source_metadata = {
            "source_id": source_id,
            "source_name": source_name,
            "source_type": "youtube",
            "video_url": video_url,
            "video_id": video_id,
            "uploaded_at": datetime.now().isoformat(),
            "status": "active"
        }
        
        SourceManager._sources[source_id] = source_metadata

        # Persist to Supabase if available
        try:
            db = get_supabase()
            db.table("sources").insert({
                "source_id": source_id,
                "source_name": source_name,
                "source_type": "youtube",
                "video_url": video_url,
                "video_id": video_id,
                "status": "active"
            }).execute()
        except Exception:
            pass  # Fallback to in-memory only

        return source_metadata
    
    @staticmethod
    def get_source(source_id: str) -> Dict[str, Any]:
        """Get source metadata by ID."""
        return SourceManager._sources.get(source_id, {})
    
    @staticmethod
    def get_all_sources() -> Dict[str, Dict[str, Any]]:
        """Get all registered sources."""
        return SourceManager._sources.copy()
    
    @staticmethod
    def get_active_sources() -> Dict[str, Dict[str, Any]]:
        """Get all active sources."""
        return {
            sid: meta for sid, meta in SourceManager._sources.items()
            if meta.get("status") == "active"
        }
    
    @staticmethod
    def enrich_chunk_metadata(chunk_metadata: Dict[str, Any], 
                             source_id: str) -> Dict[str, Any]:
        """
        Enrich chunk metadata with source information.
        
        Args:
            chunk_metadata: Original chunk metadata from document loader
            source_id: Source ID to attach
            
        Returns:
            Enhanced metadata dictionary
        """
        source = SourceManager.get_source(source_id)
        
        enriched = {
            **chunk_metadata,
            "source_id": source_id,
            "source_name": source.get("source_name", "Unknown"),
            "source_type": source.get("source_type", "unknown")
        }
        
        # Preserve original source field for backward compatibility
        if "source" not in enriched:
            enriched["source"] = source.get("source_name", "Unknown")
        
        return enriched
    
    @staticmethod
    def filter_by_sources(documents: List, 
                         source_ids: List[str]) -> List:
        """
        Filter documents by selected source IDs.
        
        Args:
            documents: List of documents with metadata
            source_ids: List of allowed source IDs (empty = all sources)
            
        Returns:
            Filtered documents list
        """
        if not source_ids:  # Empty list means include all sources
            return documents
        
        filtered = [
            doc for doc in documents
            if doc.metadata.get("source_id") in source_ids
        ]
        
        return filtered
    
    @staticmethod
    def get_source_citations(source_id: str, page_num: int = None, 
                            timestamp: float = None) -> str:
        """
        Generate a formatted citation string for a source.
        
        Args:
            source_id: Source ID
            page_num: Page number (for PDFs)
            timestamp: Timestamp in seconds (for YouTube)
            
        Returns:
            Formatted citation string
        """
        source = SourceManager.get_source(source_id)
        source_name = source.get("source_name", "Unknown Source")
        source_type = source.get("source_type", "unknown")
        
        if source_type == "pdf" and page_num is not None:
            return f"[{source_name} • Page {page_num}]"
        elif source_type == "youtube" and timestamp is not None:
            minutes = int(timestamp // 60)
            seconds = int(timestamp % 60)
            return f"[{source_name} • {minutes}:{seconds:02d}]"
        else:
            return f"[{source_name}]"
    
    @staticmethod
    def clear_all_sources():
        """Clear all registered sources (for testing/reset)."""
        SourceManager._sources.clear()
