"""
Context sufficiency validator to ensure retrieved context is adequate
before generating answers, preventing hallucinations.
"""

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import GOOGLE_API_KEY


def create_sufficiency_validator():
    """
    Create a chain that validates if the retrieved context is sufficient
    to answer the user's question.
    
    Returns:
        Callable chain for validation
    """
    
    validation_template = """You are a context sufficiency analyzer. Your job is to determine if the provided context contains enough information to properly answer the user's question.

Question: {question}

Retrieved Context:
{context}

Analyze whether the context adequately addresses the question. Consider:
1. Does the context directly answer the question?
2. Are there relevant details and examples?
3. Is information complete or is it vague/incomplete?
4. Would a user find this context sufficient to understand the answer?

Respond with ONLY one word:
- SUFFICIENT: if context fully answers the question
- INSUFFICIENT: if context is missing key information

Your response (one word only):"""

    prompt = PromptTemplate(
        template=validation_template,
        input_variables=["question", "context"]
    )
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-latest",
        google_api_key=GOOGLE_API_KEY,
        temperature=0,
    )
    
    chain = prompt | llm | StrOutputParser()
    
    return chain


def validate_context_sufficiency(question: str, context: str) -> tuple[bool, str]:
    """
    Validate if retrieved context is sufficient for the question.
    
    Args:
        question: User's question
        context: Retrieved context/documents
        
    Returns:
        Tuple of (is_sufficient: bool, verdict: str)
    """
    validator = create_sufficiency_validator()
    
    try:
        verdict = validator.invoke({
            "question": question,
            "context": context
        }).strip().upper()
        
        is_sufficient = "SUFFICIENT" in verdict
        
        return is_sufficient, verdict
        
    except Exception as e:
        print(f"Error in context validation: {e}")
        # Default to sufficient if validation fails
        return True, "VALIDATION_ERROR"


def get_fallback_response() -> str:
    """Get the fallback response when context is insufficient."""
    return "The retrieved context does not contain enough information to answer this question. Please try uploading more relevant documents or rephrasing your question."
