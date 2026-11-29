"""
Reciprocal Rank Fusion (RRF) and LLM-based Contextual Reranker.
"""

from typing import List, Dict, Tuple
from pydantic import BaseModel, Field
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate


def reciprocal_rank_fusion(
    ranked_lists: List[List[Document]], k: int = 60
) -> List[Document]:
    """
    Combine multiple ranked document lists using Reciprocal Rank Fusion (RRF).
    score(d) = sum(1 / (k + rank))
    """
    scores: Dict[Tuple, float] = {}
    doc_map: Dict[Tuple, Document] = {}

    for docs in ranked_lists:
        for rank, doc in enumerate(docs, start=1):
            key = (
                doc.page_content,
                tuple(sorted((doc.metadata or {}).items())),
            )
            doc_map[key] = doc
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank)

    sorted_keys = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
    return [doc_map[key] for key in sorted_keys]


class ChunkScore(BaseModel):
    index: int = Field(description="0-based index of the candidate chunk")
    score: int = Field(description="Relevance score from 1 (irrelevant) to 10 (exact answer)")


class RerankResult(BaseModel):
    ranked_chunks: List[ChunkScore] = Field(
        description="Candidate chunks scored by relevance to the question."
    )


async def rerank_documents(
    llm, question: str, docs: List[Document], top_n: int = 8
) -> List[Document]:
    """
    Use the LLM with structured output to score and rerank candidate chunks.
    Falls back to RRF ordering if reranking fails.
    """
    if len(docs) <= top_n:
        return docs

    candidates = docs[: min(len(docs), 20)]
    formatted_candidates = "\n\n".join(
        f"[{i}] {doc.page_content[:500]}" for i, doc in enumerate(candidates)
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are a precision document reranker for a RAG system.
Score each candidate chunk from 1 to 10 based on how directly and completely it helps answer the user's question.""",
            ),
            (
                "human",
                "Question: {question}\n\nCandidate Chunks:\n{candidates}",
            ),
        ]
    )

    try:
        chain = prompt | llm.with_structured_output(RerankResult)
        result: RerankResult = await chain.ainvoke(
            {"question": question, "candidates": formatted_candidates}
        )
        scored = sorted(result.ranked_chunks, key=lambda c: c.score, reverse=True)
        reranked = [
            candidates[item.index]
            for item in scored
            if 0 <= item.index < len(candidates) and item.score >= 3
        ]
        if reranked:
            return reranked[:top_n]
    except Exception as e:
        print(f"Reranker fallback triggered: {e}")

    return candidates[:top_n]
