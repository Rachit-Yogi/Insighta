from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings, HuggingFaceEndpoint, HuggingFaceEndpointEmbeddings, ChatHuggingFace, HuggingFacePipeline
from app.core.config import GOOGLE_API_KEY, HUGGINGFACE_API_KEY, MISTRAL_API_KEY
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage

def getLLM():
    return ChatGoogleGenerativeAI(
        model="gemini-flash-latest",
        google_api_key=GOOGLE_API_KEY,
        temperature=0.2,
    )
