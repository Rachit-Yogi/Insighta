from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def build_query_resolver_chain(llm):

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
You are a context resolution engine.

Your task:
Rewrite follow-up user questions into fully independent standalone queries.

Rules:
- Preserve exact meaning.
- Use conversation history for missing references.
- Replace vague references like:
  - it
  - they
  - that
  - previous one
  - fake one
  - before
with the actual entities/topics.

- If query is already complete, return it unchanged.
- Do NOT answer the question.
- Output ONLY the rewritten standalone query.
""".strip()
        ),

        (
            "human",
            """
Conversation History:
{history}

User Query:
{query}
""".strip()
        )
    ])

    return prompt | llm | StrOutputParser()
