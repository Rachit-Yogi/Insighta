from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class QueryRequest(BaseModel):
    question: str = Field(..., description="The question to ask")
    session_id: str = Field(..., description="Session ID")
    selected_sources: List[str] = Field(default=[], description="Selected source IDs")


class QueryResponse(BaseModel):
    query_type: str
    answer: str
    citations: List[Dict[str, Any]]
    context_sufficient: bool
    selected_sources: List[str]


class YoutubeRequest(BaseModel):
    url: str


class UploadResponse(BaseModel):
    message: str
    source_id: str
    source_name: str
    source_type: str


class SourceSelectionRequest(BaseModel):
    selected_source_ids: List[str]


class SourcesResponse(BaseModel):
    sources: Dict[str, Any]
    count: int


class HealthResponse(BaseModel):
    status: str
    message: str
