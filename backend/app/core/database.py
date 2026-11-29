from supabase import create_client, Client
from app.core.config import SUPABASE_URL, SUPABASE_KEY

supabase: Client = None


def get_supabase() -> Client:
    global supabase
    if supabase is None:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    return supabase
