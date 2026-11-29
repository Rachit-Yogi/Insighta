from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GOOGLE_API_KEY: str = ""
    HUGGINGFACE_API_KEY: str = ""
    MISTRAL_API_KEY: str = ""
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "insighta"
    PINECONE_CLOUD: str = "aws"
    PINECONE_REGION: str = "us-east-1"

    class Config:
        env_file = ".env"


settings = Settings()

# Export for backward compat
GOOGLE_API_KEY = settings.GOOGLE_API_KEY
HUGGINGFACE_API_KEY = settings.HUGGINGFACE_API_KEY
MISTRAL_API_KEY = settings.MISTRAL_API_KEY
SUPABASE_URL = settings.SUPABASE_URL
SUPABASE_KEY = settings.SUPABASE_KEY
PINECONE_API_KEY = settings.PINECONE_API_KEY
PINECONE_INDEX_NAME = settings.PINECONE_INDEX_NAME
PINECONE_CLOUD = settings.PINECONE_CLOUD
PINECONE_REGION = settings.PINECONE_REGION
