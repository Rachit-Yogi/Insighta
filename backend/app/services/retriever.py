"""
Vector store abstraction supporting Pinecone Serverless (when PINECONE_API_KEY is set)
with automatic fallback to persistent local FAISS.
"""

import os
import time
from typing import List, Optional
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from app.core.config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    PINECONE_CLOUD,
    PINECONE_REGION,
)
from app.services.embeddings import generate_embeddings

FAISS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "faiss_index"
)
EMBEDDING_DIMENSION = 3072  # gemini-embedding-001 output dimension


def is_pinecone_enabled() -> bool:
    return bool(PINECONE_API_KEY and PINECONE_API_KEY.strip())


def _get_or_create_pinecone_store():
    from pinecone import Pinecone, ServerlessSpec
    from langchain_pinecone import PineconeVectorStore

    pc = Pinecone(api_key=PINECONE_API_KEY)
    existing_indexes = [idx.name for idx in pc.list_indexes()]

    if PINECONE_INDEX_NAME not in existing_indexes:
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=EMBEDDING_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud=PINECONE_CLOUD, region=PINECONE_REGION),
        )
        # Wait until index is ready
        while not pc.describe_index(PINECONE_INDEX_NAME).status["ready"]:
            time.sleep(1)

    index = pc.Index(PINECONE_INDEX_NAME)
    embeddings = generate_embeddings()
    return PineconeVectorStore(index=index, embedding=embeddings)


def add_documents_to_store(chunks: List[Document]):
    """
    Add pre-split document chunks to Pinecone (if configured) or merge into local FAISS.
    """
    if is_pinecone_enabled():
        vector_store = _get_or_create_pinecone_store()
        vector_store.add_documents(chunks)
        return vector_store

    embeddings = generate_embeddings()
    if os.path.exists(FAISS_PATH):
        vector_store = FAISS.load_local(
            FAISS_PATH, embeddings, allow_dangerous_deserialization=True
        )
        vector_store.add_documents(chunks)
    else:
        vector_store = FAISS.from_documents(chunks, embeddings)

    vector_store.save_local(FAISS_PATH)
    return vector_store


def create_vector_store(chunks: List[Document]):
    """Backward-compatible alias that appends/creates the vector store."""
    return add_documents_to_store(chunks)


def load_vector_store() -> Optional[object]:
    """Load Pinecone vector store (if enabled) or existing local FAISS store."""
    if is_pinecone_enabled():
        return _get_or_create_pinecone_store()

    if not os.path.exists(FAISS_PATH):
        return None

    embeddings = generate_embeddings()
    return FAISS.load_local(
        FAISS_PATH, embeddings, allow_dangerous_deserialization=True
    )
