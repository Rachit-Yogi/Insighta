"""
HyDE (Hypothetical Document Embeddings) & Multi-Query Expansion chain.
Generates diverse search queries plus a hypothetical answer passage
to improve dense vector recall on complex, technical, and insight queries.
"""

from typing import List
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate


class QueryExpansionResult(BaseModel):
    sub_queries: List[str] = Field(
        description="2 to 3 diverse reformulations or sub-queries covering different angles of the question."
    )
    hypothetical_passage: str = Field(
        description="A concise, factual-sounding hypothetical excerpt (2-4 sentences) that would directly answer the question, used for HyDE dense retrieval."
    )


def build_query_expansion_chain(llm):
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are an advanced RAG query-expansion and HyDE (Hypothetical Document Embeddings) engine.
Given a standalone user question, produce:
1. 2-3 distinct search sub-queries that capture synonyms, related technical terms, or sub-questions.
2. A concise hypothetical passage (2-4 sentences) written in the style of an authoritative document/transcript that would answer the question.""",
            ),
            ("human", "Question: {query}"),
        ]
    )
    structured_llm = llm.with_structured_output(QueryExpansionResult)
    return prompt | structured_llm
