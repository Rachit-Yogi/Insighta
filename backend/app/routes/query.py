import asyncio
from fastapi import APIRouter, Request, HTTPException
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from pydantic import BaseModel, Field

from app.models.schemas import QueryRequest
from app.chains.resolver import build_query_resolver_chain
from app.chains.hyde import build_query_expansion_chain
from app.chains.reranker import reciprocal_rank_fusion, rerank_documents
from app.chains.validator import validate_context_sufficiency, get_fallback_response
from app.services.chat_service import add_message, get_chat_history
from app.services.llm import getLLM
from app.services.retriever import load_vector_store, is_pinecone_enabled
from app.utils.helpers import format_timestamp
from app.utils.source_manager import SourceManager

router = APIRouter()


class QueryClassifier(BaseModel):
    query_type: str = Field(
        description="One of: summary, extraction, technical, comparison, insight, timeline, general"
    )


def get_retrieval_config(query_type: str) -> dict:
    configs = {
        "summary": {"search_type": "mmr", "k": 12, "rerank_top_n": 10, "use_hyde": False},
        "extraction": {"search_type": "mmr", "k": 20, "rerank_top_n": 15, "use_hyde": False},
        "technical": {"search_type": "similarity", "k": 8, "rerank_top_n": 6, "use_hyde": True},
        "comparison": {"search_type": "mmr", "k": 12, "rerank_top_n": 10, "use_hyde": True},
        "insight": {"search_type": "mmr", "k": 14, "rerank_top_n": 10, "use_hyde": True},
        "timeline": {"search_type": "mmr", "k": 16, "rerank_top_n": 12, "use_hyde": False},
        "general": {"search_type": "similarity", "k": 8, "rerank_top_n": 6, "use_hyde": True},
    }
    return configs.get(query_type, configs["general"])


def build_classifier_chain(llm):
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are a query classification system for an Advanced RAG application.

Classify the user query into exactly one category:
- summary: summarization, overview, highlights, key points
- extraction: all questions, every item, complete list, extract all
- technical: explanations, concepts, implementation, code, architecture
- comparison: compare, differences, vs, pros/cons
- insight: analysis, strategy, mistakes, recommendations, deep understanding
- timeline: chronological flow, steps, progression
- general: default Q&A

Return ONLY valid JSON with key "query_type".""",
            ),
            ("human", "{query}"),
        ]
    )
    parser = JsonOutputParser(pydantic_object=QueryClassifier)
    return prompt | llm | parser


def build_answer_prompt():
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are Insighta, an advanced AI Research Assistant.
Answer strictly based on the provided context.
If you don't know the answer or the context is insufficient, be honest and say "I don't know the answer based on the provided sources."

Provide inline citations for every claim:
- For YouTube sources, use [mm:ss] timestamps.
- For PDF sources, use [Page X] page numbers.""",
            ),
            MessagesPlaceholder(variable_name="history"),
            ("human", "Question: {question}\n\nContext:\n{context}"),
        ]
    )


def format_docs(docs):
    formatted = []
    for doc in docs:
        metadata = doc.metadata or {}
        source_type = str(
            metadata.get("source_type") or metadata.get("type") or ""
        ).lower()
        source = str(metadata.get("source", "")).lower()

        if source_type == "youtube" or "youtube" in source:
            ts = float(metadata.get("timestamp", 0) or 0)
            citation = f"[{format_timestamp(ts)}]"
        else:
            page = metadata.get("page_number", metadata.get("page", "Unknown"))
            citation = f"[Page {page}]"

        formatted.append(f"[{citation}]\n{doc.page_content}")

    return "\n\n".join(formatted)


def history_to_messages(raw_history):
    messages = []
    for item in raw_history:
        role = item.get("role")
        content = item.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        else:
            messages.append(AIMessage(content=content))
    return messages


def build_citations(docs):
    citations = []
    for doc in docs:
        metadata = doc.metadata or {}
        source_type = str(
            metadata.get("source_type") or metadata.get("type") or ""
        ).lower()
        source = metadata.get("source", "")

        if source_type == "youtube" or "youtube" in str(source).lower():
            ts = float(metadata.get("timestamp", 0) or 0)
            citations.append(
                {
                    "type": "youtube",
                    "timestamp": format_timestamp(ts),
                    "seconds": int(ts),
                    "url": source,
                }
            )
        elif (
            source_type == "pdf"
            or metadata.get("page")
            or metadata.get("page_number")
        ):
            citations.append(
                {
                    "type": "pdf",
                    "page": metadata.get("page_number", metadata.get("page", 1)),
                    "url": source,
                }
            )
    return citations


@router.post("/query")
async def query(request_data: QueryRequest, request: Request):
    vector_db = getattr(request.app.state, "vector_db", None)
    if vector_db is None:
        vector_db = load_vector_store()
        if vector_db is not None:
            request.app.state.vector_db = vector_db

    if vector_db is None:
        raise HTTPException(
            status_code=400,
            detail="⚠️ Please upload a PDF or YouTube source first.",
        )

    llm = getLLM()

    # 1. Load chat history & resolve follow-up query BEFORE retrieval
    raw_history = get_chat_history(request_data.session_id)
    history_messages = history_to_messages(raw_history)
    resolved_query = request_data.question

    if history_messages:
        history_text = "\n".join(
            f"{msg.type}: {msg.content}" for msg in history_messages[-6:]
        )
        resolver_chain = build_query_resolver_chain(llm)
        resolved_query = await resolver_chain.ainvoke(
            {"history": history_text, "query": request_data.question}
        )

    # 2. Classify query & run HyDE / multi-query expansion in parallel
    classifier_chain = build_classifier_chain(llm)
    expansion_chain = build_query_expansion_chain(llm)

    classification, expansion = await asyncio.gather(
        classifier_chain.ainvoke({"query": resolved_query}),
        expansion_chain.ainvoke({"query": resolved_query}),
        return_exceptions=True,
    )

    if isinstance(classification, Exception):
        query_type = "general"
    else:
        query_type = (classification.get("query_type") or "general").strip().lower()

    config = get_retrieval_config(query_type)

    search_queries = [resolved_query]
    if not isinstance(expansion, Exception):
        search_queries.extend(expansion.sub_queries[:3])
        if config["use_hyde"] and expansion.hypothetical_passage:
            search_queries.append(expansion.hypothetical_passage)

    # 3. Build retriever with Pinecone pre-filtering (or FAISS with boosted k)
    search_kwargs = {"k": config["k"]}
    use_pinecone = is_pinecone_enabled()

    if request_data.selected_sources:
        if use_pinecone:
            search_kwargs["filter"] = {
                "source_id": {"$in": request_data.selected_sources}
            }
        else:
            # Fetch extra candidates for FAISS post-filtering
            search_kwargs["k"] = min(config["k"] * 3, 50)

    search_type = "similarity" if use_pinecone else config["search_type"]
    retriever = vector_db.as_retriever(
        search_type=search_type,
        search_kwargs=search_kwargs,
    )

    # 4. Retrieve concurrently for all expanded queries + HyDE passage
    retrieval_results = await asyncio.gather(
        *(retriever.ainvoke(q) for q in search_queries),
        return_exceptions=True,
    )
    ranked_lists = [
        res for res in retrieval_results if not isinstance(res, Exception) and res
    ]

    # 5. Reciprocal Rank Fusion (RRF)
    fused_docs = reciprocal_rank_fusion(ranked_lists)

    # Post-filter for FAISS when selected_sources is set
    if request_data.selected_sources and not use_pinecone:
        fused_docs = SourceManager.filter_by_sources(
            fused_docs, request_data.selected_sources
        )

    # 6. LLM Contextual Reranking
    docs = await rerank_documents(
        llm, resolved_query, fused_docs, top_n=config["rerank_top_n"]
    )

    context = format_docs(docs)

    # 7. Corrective RAG (CRAG) Context Sufficiency Validation
    is_sufficient, verdict = validate_context_sufficiency(resolved_query, context)

    if not is_sufficient or not docs:
        response = get_fallback_response()
    else:
        answer_prompt = build_answer_prompt()
        answer_chain = answer_prompt | llm | StrOutputParser()
        response = await answer_chain.ainvoke(
            {
                "question": resolved_query,
                "context": context,
                "history": history_messages,
            }
        )

    add_message(request_data.session_id, "user", request_data.question)
    add_message(request_data.session_id, "assistant", response)

    return {
        "query_type": query_type,
        "resolved_query": resolved_query,
        "answer": response,
        "citations": build_citations(docs),
        "context_sufficient": is_sufficient,
        "selected_sources": request_data.selected_sources,
    }
